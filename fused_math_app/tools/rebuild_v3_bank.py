# -*- coding: utf-8 -*-
"""
rebuild_v3_bank.py — Column math SSOT v3.0.0 题库重构、多书融合与三步难度校准管线（零第三方依赖）

工作流：
  阶段 1（离线缓存与审阅产出，不修改 SSOT）：
    - --pilot --dry-run : 统计双科试点规模、批次数与目标考点数
    - --pilot --run     : 断点续跑四步流水线（map_k / classify / fuse / calibrate），
                          结果缓存于 study_derivatives/v3_redesign/_cache/，
                          并汇总为 v3_pilot_patch.json 与 PILOT_REVIEW_REPORT.md

  阶段 2（校验后原子写回 SSOT）：
    - --pilot --apply   : 全量无损校验（合法 kp_id、合法手法词表、零孤儿 canonical_id/idRedirects、
                          LaTeX 配对无破损、非试点章节零变动）后原子写回双科 SSOT JSON，
                          并同步更新 schema.json 与调用 build_app_data.py 重建前端数据包
"""
from __future__ import annotations

import argparse
import collections
from concurrent.futures import ThreadPoolExecutor, as_completed
from datetime import datetime, timezone
import json
import os
from pathlib import Path
import re
import subprocess
import sys
import time
from typing import Any
import urllib.error
import urllib.request

TOOLS_DIR = Path(__file__).resolve().parent
APP_DIR = TOOLS_DIR.parent
REPO_ROOT = APP_DIR.parent

if str(APP_DIR) not in sys.path:
    sys.path.insert(0, str(APP_DIR))
if str(TOOLS_DIR) not in sys.path:
    sys.path.insert(0, str(TOOLS_DIR))

from curate_problem_tiers import (  # noqa: E402
    _atomic_write_json,
    _atomic_write_text,
    _utc_now_iso,
    load_ai_config,
)
from tutor_service import (  # noqa: E402
    _build_completions_url,
    _format_http_error,
    _repair_json_string_escapes,
)

KB_DIR = REPO_ROOT / "fused_knowledge_base"
SPEC_DIR = KB_DIR / "spec_v3"
OUT_DIR = REPO_ROOT / "study_derivatives" / "v3_redesign"
CACHE_DIR = OUT_DIR / "_cache"
CONFIG_PATH = APP_DIR / "user_data" / "ai_config.json"
NEW_EX_PATH = OUT_DIR / "pilot_new_exercises.json"

VALID_LEVELS = ("L1", "L2", "L3", "L4", "L5")
VALID_LEVEL_SET = set(VALID_LEVELS)
LEVEL_RANK = {lv: i for i, lv in enumerate(VALID_LEVELS, start=1)}
VALID_COMP = {"低", "中", "高"}
VALID_ROLES = {"mother", "variant"}

PILOT_CROSS_CHAPTER_IDS = {
    "math_analysis": [],
    "advanced_algebra": [
        "AA-P-0444",
        "AA-P-0445",
        "WANG-P-TOT-09to16-Q4",
        "WANG-P-TOT-34to40-Q5",
    ],
}

SUBJECT_FILES = {
    "math_analysis": KB_DIR / "math_analysis" / "fused_math_analysis.json",
    "advanced_algebra": KB_DIR / "advanced_algebra" / "fused_advanced_algebra.json",
}

SUBJECT_LABELS = {
    "math_analysis": "数学分析",
    "advanced_algebra": "高等代数",
}


def load_specs() -> tuple[dict, dict]:
    tax = json.loads((SPEC_DIR / "taxonomy_v3.json").read_text(encoding="utf-8"))
    anc = json.loads((SPEC_DIR / "difficulty_anchors_v3.json").read_text(encoding="utf-8"))
    return tax, anc


def build_kp_index(tax: dict, subject: str) -> tuple[dict[str, dict], list[dict], set[str]]:
    subj = tax["subjects"][subject]
    kp_map: dict[str, dict] = {}
    kp_list: list[dict] = []
    for mod in subj["modules"]:
        for st in mod["stages"]:
            for k in st["kps"]:
                item = dict(k)
                item["module_title"] = mod["title"]
                item["stage_title"] = st["title"]
                kp_map[k["kp_id"]] = item
                kp_list.append(item)
    return kp_map, kp_list, set(subj["method_tags"])


def format_kp_prompt_list(kp_list: list[dict]) -> str:
    lines = []
    for k in kp_list:
        lines.append(f"- {k['kp_id']} ({k['code']} {k['title']}): {k['scope']}")
    return "\n".join(lines)


def format_anchor_prompt_list(anc: dict, subject: str) -> str:
    lines = []
    for a in anc["anchors"][subject]:
        r = a["rubric"]
        q = a["primary"].replace("\n", " ")[:140]
        lines.append(
            f"- [{a['difficulty_level']}] {a['id']} ({a['primary_kp']}, "
            f"思{r['thinking_leap']}/构{r['construction_depth']}/综{r['synthesis_breadth']}, 算={r['computation_load']}): "
            f"{q} —— 理由：{r['rationale']}"
        )
    return "\n".join(lines)


def extract_json_payload(raw_text: str) -> Any:
    text = (raw_text or "").strip()
    # Strip markdown code fences if present
    m = re.search(r"```(?:json)?\s*([\s\S]*?)```", text)
    if m:
        text = m.group(1).strip()
    # Find outermost { ... } or [ ... ]
    first_obj = text.find("{")
    first_arr = text.find("[")
    if first_obj == -1 and first_arr == -1:
        raise ValueError("No JSON object/array found in response")
    if first_arr != -1 and (first_obj == -1 or first_arr < first_obj):
        start, end = first_arr, text.rfind("]")
    else:
        start, end = first_obj, text.rfind("}")
    if end <= start:
        raise ValueError("Truncated JSON response")
    candidate = text[start : end + 1]
    try:
        return json.loads(candidate)
    except json.JSONDecodeError:
        repaired = _repair_json_string_escapes(candidate)
        return json.loads(repaired)


def call_llm_json(
    cfg: dict,
    system_prompt: str,
    user_prompt: str,
    temperature: float = 0.15,
    max_tokens: int = 8192,
    retries: int = 3,
) -> Any:
    url = _build_completions_url(cfg["base_url"])
    headers = {
        "Content-Type": "application/json",
        "Authorization": f"Bearer {cfg['api_key']}",
    }
    payload = {
        "model": cfg["model"],
        "temperature": temperature,
        "max_tokens": max_tokens,
        "messages": [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_prompt},
        ],
    }
    body = json.dumps(payload, ensure_ascii=False).encode("utf-8")
    last_err = None
    for attempt in range(1, retries + 1):
        req = urllib.request.Request(url, data=body, headers=headers, method="POST")
        try:
            with urllib.request.urlopen(req, timeout=180) as resp:
                resp_data = json.loads(resp.read().decode("utf-8"))
            content = resp_data["choices"][0]["message"]["content"]
            return extract_json_payload(content)
        except urllib.error.HTTPError as exc:
            last_err = RuntimeError(_format_http_error(exc))
            time.sleep(2.5 * attempt)
        except Exception as exc:
            last_err = exc
            time.sleep(2.0 * attempt)
    raise RuntimeError(f"LLM call failed after {retries} attempts: {last_err}")


def load_pilot_scope(subject: str) -> tuple[dict, list[dict], list[dict], list[dict]]:
    """Return (raw_kb, pilot_knowledge, pilot_problems_incl_new, all_subject_knowledge)."""
    raw = json.loads(SUBJECT_FILES[subject].read_text(encoding="utf-8"))
    target_ch = 2 if subject == "math_analysis" else 4
    cross_ids = set(PILOT_CROSS_CHAPTER_IDS[subject])

    all_k = []
    pilot_k = []
    pilot_p = []
    for ch in raw["chapters"]:
        for sec in ch["sections"]:
            for e in sec["entries"]:
                if e["category"] == "knowledge":
                    all_k.append(e)
                    if ch["number"] == target_ch:
                        pilot_k.append(e)
                elif e["category"] == "problem":
                    if ch["number"] == target_ch or e["id"] in cross_ids:
                        pilot_p.append(e)

    # Merge in curated new textbook exercises if not already in SSOT
    existing_ids = {e["id"] for c in raw["chapters"] for s in c["sections"] for e in s["entries"]}
    if NEW_EX_PATH.exists():
        new_pack = json.loads(NEW_EX_PATH.read_text(encoding="utf-8"))
        for ne in new_pack.get(subject, []):
            if ne["id"] not in existing_ids:
                pilot_p.append(ne)

    return raw, pilot_k, pilot_p, all_k


def chunks(seq: list, size: int) -> list[list]:
    return [seq[i : i + size] for i in range(0, len(seq), size)]


# ---------------------------------------------------------------------------
# Stage A: Map knowledge entries to Level-3 kp_id
# ---------------------------------------------------------------------------
def run_stage_map_k(subject: str, cfg: dict, tax: dict, pilot_k: list[dict], workers: int) -> dict[str, str]:
    kp_map, kp_list, _ = build_kp_index(tax, subject)
    cache_path = CACHE_DIR / f"{subject}_stageA_map_k.json"
    if cache_path.exists():
        cached = json.loads(cache_path.read_text(encoding="utf-8"))
        if all(k["id"] in cached and cached[k["id"]] in kp_map for k in pilot_k):
            print(f"[{subject}] Stage A (map_k) loaded from cache ({len(cached)} items)")
            return cached

    sys_prompt = (
        f"你是考研{SUBJECT_LABELS[subject]}知识库总编审。请将给定知识条目（定义/定理/命题/引理/反例）"
        "精确映射到三级细粒度考点表中的唯一 `primary_kp`。\n"
        "只输出合法 JSON 对象，键为条目 id，值为对应的 `kp_id` 字符串（必须严格来自给定词表）。"
    )
    kp_text = format_kp_prompt_list(kp_list)
    items_desc = "\n".join(
        f"- {k['id']} [{k['type']}] §{k['sectionId']} {k['title']}: {(k.get('primary') or '').replace(chr(10), ' ')[:150]}"
        for k in pilot_k
    )
    user_prompt = f"【合法三级考点表】\n{kp_text}\n\n【待映射知识条目（共 {len(pilot_k)} 条）】\n{items_desc}\n\n输出 JSON：{{\"ID\": \"kp_id\", ...}}"
    res = call_llm_json(cfg, sys_prompt, user_prompt, temperature=0.1, max_tokens=4096)
    out = {}
    default_kp = kp_list[0]["kp_id"]
    for k in pilot_k:
        val = res.get(k["id"])
        out[k["id"]] = val if val in kp_map else default_kp
    _atomic_write_json(cache_path, out)
    print(f"[{subject}] Stage A (map_k) completed: {len(out)} knowledge entries mapped")
    return out


# ---------------------------------------------------------------------------
# Stage B: Classify, Semantic Title, Related Knowledge & 4D Rubric Scoring
# ---------------------------------------------------------------------------
def run_stage_classify(
    subject: str,
    cfg: dict,
    tax: dict,
    anc: dict,
    pilot_p: list[dict],
    pilot_k: list[dict],
    all_k: list[dict],
    workers: int,
) -> dict[str, dict]:
    kp_map, kp_list, mset = build_kp_index(tax, subject)
    valid_k_ids = {k["id"] for k in all_k}
    kp_text = format_kp_prompt_list(kp_list)
    anchor_text = format_anchor_prompt_list(anc, subject)
    method_text = "、".join(sorted(mset))
    k_catalog = "\n".join(
        f"- {k['id']} ({k['type']}): {k['title']}" for k in pilot_k
    )

    sys_prompt = (
        f"你是考研{SUBJECT_LABELS[subject]}多书融合题库总编审，执行 SSOT v3.0.0 题目深度重构标注。\n"
        "严格遵循以下规范：\n"
        "1. `primary_kp`: 必须严格选自给定三级考点表，按本题**最核心的破题知识点**归类（打破原书章节限制）。\n"
        "2. `secondary_kps`: 0~2 个副考点 `kp_id`（严禁重复 `primary_kp`）。\n"
        "3. `method_tags`: 1~3 个正交解题手法，必须严格选自给定手法词表。\n"
        "4. `related_knowledge_ids`: 1~4 个本题核心依赖的知识条目 ID（优先从给定本模块知识目录选取，必须真实存在）。\n"
        "5. `semantic_title`: **无剧透数学对象语义标题**（8~24字）。要求：① 彻底去除书名、章节号、例题/习题编号（严禁出现“谢/程/李/王/华师大/例题/习题/题3”等字样）；② 只描述数学对象与设问结构，**不要提前剧透具体破题技巧**（例如写“单调数列由算术平均收敛推原数列收敛”，不要写“用夹逼放缩证明…”）。\n"
        "6. `hint`: 一句话破题直觉提示（标准 `$...$` LaTeX，不剧透完整证明；若原题已有优质 hint 可保留或润色）。\n"
        "7. `difficulty_level` (`L1`/`L2`/`L3`/`L4`/`L5`) 与四维打分：\n"
        "   - 必须严格对齐下方 20 道 L1–L5 标杆锚点题的水位！\n"
        "   - L1 概念奠基（教材基础一步直推）/ L2 常规巩固（单一考点标准套路；**算量大但思维常规仍归 L2**）/ "
        "L3 考研核心（主流 985 主力真题，2+知识点或经典高频构造）/ L4 名校拔高（清北复交中科大拔高，强构造/反直觉）/ "
        "L5 压轴巅峰（严控 5–8%，竞赛级/定理级极高思维跨度）。\n"
        "   - `thinking_leap` (1-5), `construction_depth` (1-5), `synthesis_breadth` (1-5), `computation_load` ('低'|'中'|'高'), `rationale` (一句话定级理由)。\n"
        "只输出合法 JSON 数组，每项对应输入中的一道题，不得漏题。"
    )

    batches = chunks(pilot_p, 18)
    results: dict[str, dict] = {}

    def process_batch(b_idx: int, batch: list[dict]) -> dict[str, dict]:
        cpath = CACHE_DIR / f"{subject}_stageB_b{b_idx:03d}.json"
        if cpath.exists():
            cached = json.loads(cpath.read_text(encoding="utf-8"))
            if all(p["id"] in cached for p in batch):
                return cached

        prob_lines = []
        for p in batch:
            q = (p.get("primary") or "").replace("\n", " ")[:360]
            sol = (p.get("secondary") or "").replace("\n", " ")[:220]
            old_hint = (p.get("hint") or "").strip()
            prob_lines.append(
                f"ID: {p['id']} | 来源: {p.get('sourceLabel')} | 原标题: {p.get('title')}\n"
                f"  题干: {q}\n"
                f"  解答摘要: {sol}\n"
                f"  已有提示: {old_hint or '无'}"
            )

        user_prompt = (
            f"【合法三级考点表】\n{kp_text}\n\n"
            f"【合法正交解题手法词表】\n{method_text}\n\n"
            f"【本模块知识条目目录（供 related_knowledge_ids 选取）】\n{k_catalog}\n\n"
            f"【{SUBJECT_LABELS[subject]} L1–L5 标杆锚点题库（请严格对齐水位）】\n{anchor_text}\n\n"
            f"【待标注题目（第 {b_idx+1}/{len(batches)} 批，共 {len(batch)} 题）】\n" + "\n".join(prob_lines) + "\n\n"
            "请返回 JSON 数组，每元素格式：\n"
            '{"id":"...","primary_kp":"...","secondary_kps":[...],"method_tags":[...],'
            '"related_knowledge_ids":[...],"semantic_title":"...","hint":"...",'
            '"difficulty_level":"L1|L2|L3|L4|L5","difficulty_rubric":{"thinking_leap":1,"construction_depth":1,'
            '"synthesis_breadth":1,"computation_load":"低","rationale":"..."}}'
        )
        arr = call_llm_json(cfg, sys_prompt, user_prompt, temperature=0.15, max_tokens=8192)
        if not isinstance(arr, list):
            raise ValueError(f"Expected JSON list for batch {b_idx}")

        batch_out = {}
        by_resp = {x["id"]: x for x in arr if isinstance(x, dict) and x.get("id")}
        fallback_kp = kp_list[0]["kp_id"]
        fallback_k = pilot_k[0]["id"] if pilot_k else ""
        for p in batch:
            pid = p["id"]
            item = by_resp.get(pid)
            if not item:
                raise ValueError(f"Batch {b_idx} missing id {pid}")
            pkp = item.get("primary_kp") if item.get("primary_kp") in kp_map else fallback_kp
            skps = [s for s in (item.get("secondary_kps") or []) if s in kp_map and s != pkp][:2]
            mtags = [t for t in (item.get("method_tags") or []) if t in mset][:3]
            if not mtags:
                mtags = [next(iter(mset))]
            rkids = [kid for kid in (item.get("related_knowledge_ids") or []) if kid in valid_k_ids][:4]
            if not rkids and p.get("related_knowledge_ids"):
                rkids = [kid for kid in p["related_knowledge_ids"] if kid in valid_k_ids][:4]
            if not rkids and fallback_k:
                rkids = [fallback_k]
            stitle = str(item.get("semantic_title") or "").strip()
            if not stitle:
                stitle = p.get("title", pid)
            hint = str(item.get("hint") or p.get("hint") or "").strip()
            lvl = item.get("difficulty_level")
            if lvl not in VALID_LEVEL_SET:
                lvl = "L3"
            rub = item.get("difficulty_rubric") or {}
            tl = max(1, min(5, int(rub.get("thinking_leap", LEVEL_RANK[lvl]))))
            cd = max(1, min(5, int(rub.get("construction_depth", LEVEL_RANK[lvl]))))
            sb = max(1, min(5, int(rub.get("synthesis_breadth", max(1, LEVEL_RANK[lvl] - 1)))))
            cl = rub.get("computation_load") if rub.get("computation_load") in VALID_COMP else "低"
            rat = str(rub.get("rationale") or "").strip()
            batch_out[pid] = {
                "id": pid,
                "primary_kp": pkp,
                "secondary_kps": skps,
                "method_tags": mtags,
                "related_knowledge_ids": rkids,
                "semantic_title": stitle,
                "hint": hint,
                "difficulty_level": lvl,
                "difficulty_rubric": {
                    "thinking_leap": tl,
                    "construction_depth": cd,
                    "synthesis_breadth": sb,
                    "weighted_score": round(0.45 * tl + 0.35 * cd + 0.20 * sb, 2),
                    "computation_load": cl,
                    "rationale": rat,
                },
            }
        _atomic_write_json(cpath, batch_out)
        print(f"  [{subject}] Stage B batch {b_idx+1}/{len(batches)} OK ({len(batch_out)} probs)")
        return batch_out

    with ThreadPoolExecutor(max_workers=workers) as ex:
        futs = {ex.submit(process_batch, idx, b): idx for idx, b in enumerate(batches)}
        for fut in as_completed(futs):
            results.update(fut.result())

    print(f"[{subject}] Stage B (classify) completed: {len(results)} problems annotated")
    return results


# ---------------------------------------------------------------------------
# Stage C: Two-Level Multi-Book Fusion (Exact Merge + Variant Families) per KP
# ---------------------------------------------------------------------------
def run_stage_fuse(
    subject: str,
    cfg: dict,
    tax: dict,
    pilot_p: list[dict],
    classified: dict[str, dict],
    workers: int,
) -> dict[str, dict]:
    kp_map, _, _ = build_kp_index(tax, subject)
    prob_by_id = {p["id"]: p for p in pilot_p}
    by_kp: dict[str, list[dict]] = collections.defaultdict(list)
    for pid, meta in classified.items():
        by_kp[meta["primary_kp"]].append(prob_by_id[pid])

    sys_prompt = (
        f"你是考研{SUBJECT_LABELS[subject]}多书融合总编审，负责对**同一细粒度考点**下的多书题目执行**两级融合去重**：\n"
        "【规则一：exact_merges（跨书完全同题合并）】\n"
        "- 仅当两道及以上题目在**数学命题内容上实质完全相同**（或仅换字母、几乎一字不差的跨书撞题）时才合并！\n"
        "- 每组选出表述最清晰完整、解答最详尽的 1 道为 `keep_id`，其余列入 `absorb_ids`。\n"
        "- 若被吸收题提供了与 `keep_id` 明显不同的优质解法，请在 `alt_solution_note` 中用 1~3 句简明概括（或留空，系统会自动汇总各书出处）。\n"
        "【规则二：variant_links（同法平行变式成族）】\n"
        "- 若某道题与另一道题题面不同、但考察**高度同构的同一套路/机械平行练习**，可将其设为 `role='variant'`，通过 `canonical_id` 挂到代表母题下。\n"
        "- **极其重要的铁律**：`L1 / L2 / L3 / L4 / L5` **每一档难度都必须保留代表母题（`mother`）**！严禁把不同难度档的题强行挂到同一母题下，也严禁把基础题全部折叠成强化题的变式；一般每考点保留 55%–75% 为独立母题，25%–45% 为平行变式。\n"
        "- 注意：`canonical_id` 必须指向本考点内未被吸收且自身不是 variant 的 `mother` 题 ID（严禁链式指向或自指）。\n"
        "只输出合法 JSON 对象："
        '{"exact_merges":[{"keep_id":"...","absorb_ids":["..."],"alt_solution_note":"..."}],'
        '"variant_links":[{"variant_id":"...","canonical_id":"...","reason":"..."}]}'
    )

    fuse_results: dict[str, dict] = {}

    def process_kp(kp_id: str, probs: list[dict]) -> tuple[str, dict]:
        safe_kp = kp_id.replace(".", "_")
        cpath = CACHE_DIR / f"{subject}_stageC_{safe_kp}.json"
        if cpath.exists():
            return kp_id, json.loads(cpath.read_text(encoding="utf-8"))

        if len(probs) <= 2:
            empty = {"exact_merges": [], "variant_links": []}
            _atomic_write_json(cpath, empty)
            return kp_id, empty

        # Sort by level then source to make cross-book collisions visually obvious
        probs_sorted = sorted(
            probs,
            key=lambda p: (LEVEL_RANK[classified[p["id"]]["difficulty_level"]], p.get("sourceLabel", ""), p["id"]),
        )
        lines = []
        for p in probs_sorted:
            m = classified[p["id"]]
            q = (p.get("primary") or "").replace("\n", " ")[:260]
            lines.append(
                f"- {p['id']} [{m['difficulty_level']}] ({p.get('sourceLabel')}) "
                f"{m['semantic_title']} | 题干: {q}"
            )

        kp_info = kp_map[kp_id]
        user_prompt = (
            f"【当前细粒度考点】{kp_info['code']} {kp_info['title']}（共 {len(probs)} 题）\n"
            + "\n".join(lines)
            + "\n\n请审慎识别跨书完全同题（exact_merges）与同难度档平行变式（variant_links），输出 JSON 对象。"
        )
        res = call_llm_json(cfg, sys_prompt, user_prompt, temperature=0.1, max_tokens=4096)

        # Strictly sanitize output
        valid_ids = {p["id"] for p in probs}
        absorbed = set()
        clean_merges = []
        for mg in (res.get("exact_merges") or []):
            keep = mg.get("keep_id")
            abs_list = [a for a in (mg.get("absorb_ids") or []) if a in valid_ids and a != keep and a not in absorbed]
            if keep in valid_ids and keep not in absorbed and abs_list:
                absorbed.update(abs_list)
                clean_merges.append({
                    "keep_id": keep,
                    "absorb_ids": abs_list,
                    "alt_solution_note": str(mg.get("alt_solution_note") or "").strip(),
                })

        alive_ids = valid_ids - absorbed
        raw_links = {}
        for vl in (res.get("variant_links") or []):
            vid = vl.get("variant_id")
            cid = vl.get("canonical_id")
            if vid in alive_ids and cid in alive_ids and vid != cid:
                raw_links[vid] = {"variant_id": vid, "canonical_id": cid, "reason": str(vl.get("reason") or "").strip()}
        # Break any chains (variant pointing to another variant)
        clean_links = []
        for vid, info in raw_links.items():
            cid = info["canonical_id"]
            if cid not in raw_links:
                clean_links.append(info)

        out = {"exact_merges": clean_merges, "variant_links": clean_links}
        _atomic_write_json(cpath, out)
        print(f"  [{subject}] Stage C {kp_info['code']} ({len(probs)} probs): "
              f"merges={len(clean_merges)} (-{len(absorbed)}), variants={len(clean_links)}")
        return kp_id, out

    with ThreadPoolExecutor(max_workers=workers) as ex:
        futs = [ex.submit(process_kp, kp_id, probs) for kp_id, probs in by_kp.items()]
        for fut in as_completed(futs):
            kpid, val = fut.result()
            fuse_results[kpid] = val

    print(f"[{subject}] Stage C (fuse) completed across {len(fuse_results)} KPs")
    return fuse_results


# ---------------------------------------------------------------------------
# Stage D: Per-KP Full-Context Relative Calibration & Cross-Book Interleaved Ordering
# ---------------------------------------------------------------------------
def run_stage_calibrate(
    subject: str,
    cfg: dict,
    tax: dict,
    anc: dict,
    pilot_p: list[dict],
    classified: dict[str, dict],
    fused: dict[str, dict],
    workers: int,
) -> dict[str, list[dict]]:
    kp_map, _, _ = build_kp_index(tax, subject)
    prob_by_id = {p["id"]: p for p in pilot_p}
    anchor_map = {a["id"]: a for a in anc["anchors"][subject]}
    anchor_text = format_anchor_prompt_list(anc, subject)

    absorbed_all = set()
    variant_map: dict[str, str] = {}
    for kp_id, fdata in fused.items():
        for mg in fdata.get("exact_merges", []):
            absorbed_all.update(mg["absorb_ids"])
        for vl in fdata.get("variant_links", []):
            variant_map[vl["variant_id"]] = vl["canonical_id"]

    by_kp_alive: dict[str, list[dict]] = collections.defaultdict(list)
    for pid, meta in classified.items():
        if pid not in absorbed_all:
            by_kp_alive[meta["primary_kp"]].append(prob_by_id[pid])

    sys_prompt = (
        f"你是考研{SUBJECT_LABELS[subject]}难度校准总编审，正在执行**三步难度校准的最后一步：单考点全量同屏横向相对排序校准**。\n"
        "你将看到同一细粒度考点下的全部题目（已跨越不同书目）。请完成两件事：\n"
        "1. **纠正跨批次难度漂移**：对照 20 道 L1–L5 标杆锚点题，把本考点内所有题横向比较，修正过高或过低的初定档位；\n"
        "   - 严守 L1（基础一步直推）/ L2（常规巩固，高算量不拔高）/ L3（985主力）/ L4（顶尖校拔高）/ L5（竞赛压轴，全库严控 5–8%）。\n"
        "   - 若某题在标杆锚点名单中，必须保持其锁定档位不变。\n"
        "2. **生成跨书混排递增序列（`ordered_ids`）**：彻底打破原书分桶，按 **L1 → L2 → L3 → L4 → L5 严格单调递增**、同档位内按“由浅入深、思维自然递进”给出本考点所有题目的最终排序。\n"
        "只输出合法 JSON 数组，按最终从易到难排序，每项格式：\n"
        '[{"id":"...","difficulty_level":"L1|L2|L3|L4|L5","thinking_leap":1,"construction_depth":1,"synthesis_breadth":1,"computation_load":"低","rationale":"..."}]'
    )

    calib_results: dict[str, list[dict]] = {}

    def process_kp(kp_id: str, probs: list[dict]) -> tuple[str, list[dict]]:
        safe_kp = kp_id.replace(".", "_")
        cpath = CACHE_DIR / f"{subject}_stageD_{safe_kp}.json"
        if cpath.exists():
            cached = json.loads(cpath.read_text(encoding="utf-8"))
            if len(cached) == len(probs) and {x["id"] for x in cached} == {p["id"] for p in probs}:
                return kp_id, cached

        if len(probs) <= 2:
            out = []
            for p in sorted(probs, key=lambda x: LEVEL_RANK[classified[x["id"]]["difficulty_level"]]):
                m = classified[p["id"]]
                r = m["difficulty_rubric"]
                out.append({
                    "id": p["id"],
                    "difficulty_level": m["difficulty_level"],
                    "thinking_leap": r["thinking_leap"],
                    "construction_depth": r["construction_depth"],
                    "synthesis_breadth": r["synthesis_breadth"],
                    "computation_load": r["computation_load"],
                    "rationale": r["rationale"],
                })
            _atomic_write_json(cpath, out)
            return kp_id, out

        probs_sorted = sorted(
            probs,
            key=lambda p: (
                LEVEL_RANK[classified[p["id"]]["difficulty_level"]],
                classified[p["id"]]["difficulty_rubric"]["weighted_score"],
                p["id"],
            ),
        )
        lines = []
        for p in probs_sorted:
            m = classified[p["id"]]
            r = m["difficulty_rubric"]
            role_tag = "变式" if p["id"] in variant_map else "母题"
            lock_tag = f" [标杆锁定={anchor_map[p['id']]['difficulty_level']}]" if p["id"] in anchor_map else ""
            q = (p.get("primary") or "").replace("\n", " ")[:220]
            lines.append(
                f"- {p['id']} [{m['difficulty_level']}|{role_tag}{lock_tag}] ({p.get('sourceLabel')}) "
                f"思{r['thinking_leap']}/构{r['construction_depth']}/综{r['synthesis_breadth']}/算{r['computation_load']} "
                f"| {m['semantic_title']} | 题干: {q}"
            )

        kp_info = kp_map[kp_id]
        user_prompt = (
            f"【{SUBJECT_LABELS[subject]} L1–L5 标杆锚点】\n{anchor_text}\n\n"
            f"【待横向校准考点】{kp_info['code']} {kp_info['title']}（共 {len(probs)} 题，严禁漏题或重题）\n"
            + "\n".join(lines)
            + "\n\n请按最终由易到难（L1→L5严格递增）返回完整 JSON 数组。"
        )
        arr = call_llm_json(cfg, sys_prompt, user_prompt, temperature=0.1, max_tokens=8192)
        if not isinstance(arr, list):
            raise ValueError(f"Expected JSON list for Stage D {kp_id}")

        by_id_resp = {}
        ordered = []
        valid_ids = {p["id"] for p in probs}
        for row in arr:
            if not isinstance(row, dict):
                continue
            rid = row.get("id")
            if rid in valid_ids and rid not in by_id_resp:
                lvl = row.get("difficulty_level")
                if lvl not in VALID_LEVEL_SET:
                    lvl = classified[rid]["difficulty_level"]
                if rid in anchor_map:
                    lvl = anchor_map[rid]["difficulty_level"]
                old_r = classified[rid]["difficulty_rubric"]
                tl = max(1, min(5, int(row.get("thinking_leap", old_r["thinking_leap"]))))
                cd = max(1, min(5, int(row.get("construction_depth", old_r["construction_depth"]))))
                sb = max(1, min(5, int(row.get("synthesis_breadth", old_r["synthesis_breadth"]))))
                cl = row.get("computation_load") if row.get("computation_load") in VALID_COMP else old_r["computation_load"]
                rat = str(row.get("rationale") or old_r["rationale"]).strip()
                item = {
                    "id": rid,
                    "difficulty_level": lvl,
                    "thinking_leap": tl,
                    "construction_depth": cd,
                    "synthesis_breadth": sb,
                    "computation_load": cl,
                    "rationale": rat,
                }
                by_id_resp[rid] = item
                ordered.append(item)

        # Append any omitted IDs safely using Stage B values
        for p in probs_sorted:
            if p["id"] not in by_id_resp:
                m = classified[p["id"]]
                r = m["difficulty_rubric"]
                ordered.append({
                    "id": p["id"],
                    "difficulty_level": m["difficulty_level"],
                    "thinking_leap": r["thinking_leap"],
                    "construction_depth": r["construction_depth"],
                    "synthesis_breadth": r["synthesis_breadth"],
                    "computation_load": r["computation_load"],
                    "rationale": r["rationale"],
                })

        # Enforce strict L1 <= L2 <= L3 <= L4 <= L5 monotonicity while preserving within-level LLM order
        idx_map = {x["id"]: i for i, x in enumerate(ordered)}
        ordered.sort(key=lambda x: (LEVEL_RANK[x["difficulty_level"]], idx_map[x["id"]]))

        _atomic_write_json(cpath, ordered)
        dist = collections.Counter(x["difficulty_level"] for x in ordered)
        print(f"  [{subject}] Stage D {kp_info['code']} ({len(ordered)} probs): "
              + " ".join(f"{lv}={dist[lv]}" for lv in VALID_LEVELS))
        return kp_id, ordered

    with ThreadPoolExecutor(max_workers=workers) as ex:
        futs = [ex.submit(process_kp, kp_id, probs) for kp_id, probs in by_kp_alive.items()]
        for fut in as_completed(futs):
            kpid, val = fut.result()
            calib_results[kpid] = val

    print(f"[{subject}] Stage D (calibrate) completed across {len(calib_results)} KPs")
    return calib_results


def build_pilot_patch(
    subject: str,
    tax: dict,
    pilot_k: list[dict],
    pilot_p: list[dict],
    k_map: dict[str, str],
    classified: dict[str, dict],
    fused: dict[str, dict],
    calibrated: dict[str, list[dict]],
) -> dict:
    """Assemble clean subject patch dict for review & atomic apply."""
    prob_by_id = {p["id"]: p for p in pilot_p}
    # Merge bookkeeping
    absorbs_by_keep: dict[str, list[dict]] = collections.defaultdict(list)
    absorbed_to_keep: dict[str, str] = {}
    for kp_id, fdata in fused.items():
        for mg in fdata.get("exact_merges", []):
            keep = mg["keep_id"]
            for aid in mg["absorb_ids"]:
                absorbed_to_keep[aid] = keep
                absorbs_by_keep[keep].append({
                    "id": aid,
                    "alt_solution_note": mg.get("alt_solution_note", ""),
                })

    variant_to_mother: dict[str, str] = {}
    for kp_id, fdata in fused.items():
        for vl in fdata.get("variant_links", []):
            vid = vl["variant_id"]
            cid = vl["canonical_id"]
            if vid not in absorbed_to_keep and cid not in absorbed_to_keep:
                variant_to_mother[vid] = cid

    calib_by_id: dict[str, tuple[int, dict]] = {}
    for kp_id, rows in calibrated.items():
        for rank_idx, row in enumerate(rows, start=1):
            calib_by_id[row["id"]] = (rank_idx, row)

    # Ensure every difficulty level within a KP has at least 1 mother if any problem exists in that level
    by_kp_lvl: dict[tuple[str, str], list[str]] = collections.defaultdict(list)
    for pid, (_, crow) in calib_by_id.items():
        pkp = classified[pid]["primary_kp"]
        by_kp_lvl[(pkp, crow["difficulty_level"])].append(pid)
    for (pkp, lvl), pids in by_kp_lvl.items():
        if all(pid in variant_to_mother for pid in pids):
            # Promote the first problem of this level to mother
            variant_to_mother.pop(pids[0], None)

    # Ensure variant does not jump across more than 1 difficulty band from its mother
    for vid in list(variant_to_mother.keys()):
        cid = variant_to_mother[vid]
        if vid in calib_by_id and cid in calib_by_id:
            lv_v = LEVEL_RANK[calib_by_id[vid][1]["difficulty_level"]]
            lv_c = LEVEL_RANK[calib_by_id[cid][1]["difficulty_level"]]
            if abs(lv_v - lv_c) > 1:
                variant_to_mother.pop(vid, None)

    problem_updates: dict[str, dict] = {}
    for pid, p in prob_by_id.items():
        if pid in absorbed_to_keep:
            continue
        meta = classified[pid]
        kp_order, crow = calib_by_id[pid]
        role = "variant" if pid in variant_to_mother else "mother"
        canonical_id = variant_to_mother.get(pid) if role == "variant" else None

        # Aggregate merged_sources
        sources = [{
            "id": p["id"],
            "sourceGroups": list(p.get("sourceGroups") or []),
            "sourceLabel": p.get("sourceLabel", ""),
            "origin": p.get("origin", ""),
            "title": p.get("title", ""),
        }]
        extra_sols = []
        merged_groups = list(p.get("sourceGroups") or [])
        for ab in absorbs_by_keep.get(pid, []):
            ap = prob_by_id[ab["id"]]
            sources.append({
                "id": ap["id"],
                "sourceGroups": list(ap.get("sourceGroups") or []),
                "sourceLabel": ap.get("sourceLabel", ""),
                "origin": ap.get("origin", ""),
                "title": ap.get("title", ""),
            })
            for sg in (ap.get("sourceGroups") or []):
                if sg not in merged_groups:
                    merged_groups.append(sg)
            note = ab.get("alt_solution_note", "").strip()
            ap_sec = (ap.get("secondary") or "").strip()
            if note:
                extra_sols.append(f"\n\n---\n**多书融合视角（{ap.get('sourceLabel', '')} · {ap.get('title', '')}）.** {note}")
            elif ap_sec and len(ap_sec) > 80 and ap.get("sourceLabel") != p.get("sourceLabel"):
                extra_sols.append(f"\n\n---\n**另一出处参考解答（{ap.get('sourceLabel', '')} · {ap.get('title', '')}）.**\n{ap_sec}")

        new_secondary = (p.get("secondary") or "").strip()
        if extra_sols:
            new_secondary = new_secondary + "".join(extra_sols)

        prov = p.get("solution_provenance") or "book_extracted"
        if len(sources) > 1:
            prov = "multi_book_merged"

        # Map L1-L5 back to legacy difficulty label for backward compat with older modules
        legacy_diff = "基础" if crow["difficulty_level"] in ("L1", "L2") else ("强化" if crow["difficulty_level"] == "L3" else "压轴")
        legacy_tier = "core" if role == "mother" and crow["difficulty_level"] in ("L1", "L2", "L3") else ("challenge" if role == "mother" else "archive")

        rub = {
            "thinking_leap": crow["thinking_leap"],
            "construction_depth": crow["construction_depth"],
            "synthesis_breadth": crow["synthesis_breadth"],
            "weighted_score": round(0.45 * crow["thinking_leap"] + 0.35 * crow["construction_depth"] + 0.20 * crow["synthesis_breadth"], 2),
            "computation_load": crow["computation_load"],
            "rationale": crow["rationale"],
        }

        upd = {
            "id": pid,
            "is_new_exercise": pid.startswith("ECNU-P-") or pid.startswith("WANG-P-4.E-"),
            "primary_kp": meta["primary_kp"],
            "secondary_kps": meta["secondary_kps"],
            "method_tags": meta["method_tags"],
            "related_knowledge_ids": meta["related_knowledge_ids"],
            "semantic_title": meta["semantic_title"],
            "hint": meta["hint"],
            "difficulty_level": crow["difficulty_level"],
            "difficulty_rubric": rub,
            "role": role,
            "canonical_id": canonical_id,
            "kp_order": kp_order,
            "merged_sources": sources,
            "sourceGroups": merged_groups,
            "solution_provenance": prov,
            "secondary": new_secondary,
            "difficulty": legacy_diff,
            "tier": legacy_tier,
            "duplicate_of": canonical_id,
        }
        if upd["is_new_exercise"]:
            upd["base_entry"] = p
        problem_updates[pid] = upd

    return {
        "subject": subject,
        "generated_at": _utc_now_iso(),
        "knowledge_kp_map": k_map,
        "absorbed_redirects": absorbed_to_keep,
        "problem_updates": problem_updates,
    }


def write_review_report(tax: dict, patches: dict[str, dict]) -> Path:
    lines = [
        "# 阶段二试点审阅报告（SSOT v3.0.0：数分数列极限 + 高代矩阵）",
        "",
        f"生成时间：`{_utc_now_iso()}`",
        "",
    ]
    for subj in ("math_analysis", "advanced_algebra"):
        if subj not in patches:
            continue
        pt = patches[subj]
        kp_map, _, _ = build_kp_index(tax, subj)
        pu = pt["problem_updates"]
        reds = pt["absorbed_redirects"]
        lvl_cnt = collections.Counter(v["difficulty_level"] for v in pu.values())
        role_cnt = collections.Counter(v["role"] for v in pu.values())
        new_cnt = sum(1 for v in pu.values() if v["is_new_exercise"])
        merged_cnt = sum(1 for v in pu.values() if len(v["merged_sources"]) > 1)
        total_alive = len(pu)

        lines.append(f"## {SUBJECT_LABELS[subj]}试点汇总")
        lines.append("")
        lines.append(f"- **知识条目映射到三级考点**：{len(pt['knowledge_kp_map'])} 条")
        lines.append(f"- **最终入库题数**：{total_alive} 题（其中新补录原书题留存 {new_cnt} 题；跨书完全同题合并吸收 {len(reds)} 题 → {merged_cnt} 道多书融合题）")
        lines.append(f"- **题族角色分布**：代表母题 (`mother`) = **{role_cnt['mother']}** 题，同法平行变式 (`variant`) = **{role_cnt['variant']}** 题")
        lines.append("- **L1–L5 难度分布**：")
        for lv in VALID_LEVELS:
            c = lvl_cnt[lv]
            pct = 100.0 * c / max(1, total_alive)
            mc = sum(1 for v in pu.values() if v["difficulty_level"] == lv and v["role"] == "mother")
            lines.append(f"  - **{lv}**：{c} 题（{pct:.1f}%，其中母题 {mc} 题）")
        lines.append("")

        # Per-KP summary
        by_kp = collections.defaultdict(list)
        for v in pu.values():
            by_kp[v["primary_kp"]].append(v)
        lines.append("### 细粒度考点分布与跨书混排预览")
        lines.append("")
        lines.append("| 考点 | 题数(母/变) | L1 | L2 | L3 | L4 | L5 |")
        lines.append("| :--- | :---: | :---: | :---: | :---: | :---: | :---: |")
        for kpid in sorted(by_kp.keys(), key=lambda x: kp_map[x]["code"]):
            arr = by_kp[kpid]
            kinfo = kp_map[kpid]
            m_n = sum(1 for x in arr if x["role"] == "mother")
            v_n = len(arr) - m_n
            lc = collections.Counter(x["difficulty_level"] for x in arr)
            lines.append(f"| `{kinfo['code']}` {kinfo['title']} | {len(arr)} ({m_n}/{v_n}) | {lc['L1']} | {lc['L2']} | {lc['L3']} | {lc['L4']} | {lc['L5']} |")
        lines.append("")

        # Multi-book exact merges list
        if reds:
            lines.append("### 跨书完全同题合并清单")
            lines.append("")
            for pid, v in pu.items():
                if len(v["merged_sources"]) > 1:
                    srcs = " + ".join(f"`{s['id']}`({s['sourceLabel']})" for s in v["merged_sources"])
                    lines.append(f"- **{v['semantic_title']}** (`{v['difficulty_level']}` · `{kp_map[v['primary_kp']]['code']}`) ← {srcs}")
            lines.append("")

        # Sample interleaved sequence from biggest KP
        biggest_kp = max(by_kp.keys(), key=lambda x: len(by_kp[x]))
        kinfo = kp_map[biggest_kp]
        sample_seq = sorted(by_kp[biggest_kp], key=lambda x: x["kp_order"])[:15]
        lines.append(f"### 跨书混排样板：`{kinfo['code']}` {kinfo['title']}（前 15 题由浅入深）")
        lines.append("")
        lines.append("| 序号 | 档位 | 角色 | 无剧透语义标题 | 隐藏出处（展开可见） | 手法 |")
        lines.append("| :---: | :---: | :---: | :--- | :--- | :--- |")
        for x in sample_seq:
            src_s = " / ".join(s["sourceLabel"] for s in x["merged_sources"])
            lines.append(
                f"| #{x['kp_order']} | **{x['difficulty_level']}** | {x['role']} | {x['semantic_title']} | {src_s} (`{x['id']}`) | {', '.join(x['method_tags'])} |"
            )
        lines.append("")

    report_path = OUT_DIR / "PILOT_REVIEW_REPORT.md"
    _atomic_write_text(report_path, "\n".join(lines) + "\n")
    print(f"Wrote review report: {report_path}")
    return report_path


def apply_pilot_patches(tax: dict, patches: dict[str, dict]) -> None:
    """Validate strictly and atomically write pilot patches back into SSOT JSONs."""
    for subj, pt in patches.items():
        kp_map, _, mset = build_kp_index(tax, subj)
        json_path = SUBJECT_FILES[subj]
        raw = json.loads(json_path.read_text(encoding="utf-8"))

        # Check all non-absorbed IDs, validate references
        pu = pt["problem_updates"]
        reds = pt["absorbed_redirects"]
        k_kp_map = pt["knowledge_kp_map"]

        existing_ids = {e["id"] for c in raw["chapters"] for s in c["sections"] for e in s["entries"]}
        all_k_ids = {e["id"] for c in raw["chapters"] for s in c["sections"] for e in s["entries"] if e["category"] == "knowledge"}
        alive_pilot_ids = set(pu.keys())

        for pid, upd in pu.items():
            assert upd["primary_kp"] in kp_map, f"Bad primary_kp for {pid}"
            assert upd["difficulty_level"] in VALID_LEVEL_SET, f"Bad level for {pid}"
            assert upd["role"] in VALID_ROLES, f"Bad role for {pid}"
            if upd["role"] == "variant":
                assert upd["canonical_id"] in alive_pilot_ids and upd["canonical_id"] != pid, f"Bad canonical_id for {pid}"
                assert pu[upd["canonical_id"]]["role"] == "mother", f"Chain variant for {pid}"
            for mt in upd["method_tags"]:
                assert mt in mset, f"Bad method_tag {mt} for {pid}"
            for kid in upd["related_knowledge_ids"]:
                assert kid in all_k_ids, f"Bad related_knowledge_id {kid} for {pid}"

        # 1. Remove absorbed existing problems & update existing entries in place
        target_ch_num = 2 if subj == "math_analysis" else 4
        target_sec_map = {}
        for ch in raw["chapters"]:
            for sec in ch["sections"]:
                if ch["number"] == target_ch_num:
                    target_sec_map[sec["id"]] = sec
                new_entries = []
                for e in sec["entries"]:
                    eid = e["id"]
                    if eid in reds:
                        # Absorbed into canonical entry; skip
                        continue
                    if e["category"] == "knowledge" and eid in k_kp_map:
                        e["primary_kp"] = k_kp_map[eid]
                    elif e["category"] == "problem" and eid in pu:
                        upd = pu[eid]
                        for fld in (
                            "primary_kp", "secondary_kps", "method_tags", "related_knowledge_ids",
                            "semantic_title", "hint", "difficulty_level", "difficulty_rubric",
                            "role", "canonical_id", "kp_order", "merged_sources", "sourceGroups",
                            "solution_provenance", "secondary", "difficulty", "tier", "duplicate_of",
                        ):
                            e[fld] = upd[fld]
                        if len(upd["merged_sources"]) > 1:
                            labels = []
                            for ms in upd["merged_sources"]:
                                if ms["sourceLabel"] and ms["sourceLabel"] not in labels:
                                    labels.append(ms["sourceLabel"])
                            e["sourceLabel"] = " · ".join(labels)
                    new_entries.append(e)
                sec["entries"] = new_entries

        # 2. Insert new curated textbook exercises into their corresponding chapter/section
        inserted = 0
        for pid, upd in pu.items():
            if not upd["is_new_exercise"] or pid in existing_ids:
                continue
            ne = dict(upd["base_entry"])
            for fld in (
                "primary_kp", "secondary_kps", "method_tags", "related_knowledge_ids",
                "semantic_title", "hint", "difficulty_level", "difficulty_rubric",
                "role", "canonical_id", "kp_order", "merged_sources", "sourceGroups",
                "solution_provenance", "secondary", "difficulty", "tier", "duplicate_of",
            ):
                ne[fld] = upd[fld]
            sec_obj = target_sec_map.get(ne["sectionId"]) or next(iter(target_sec_map.values()))
            ne["order"] = max((x.get("order", 0) for x in sec_obj["entries"]), default=0) + 1
            sec_obj["entries"].append(ne)
            inserted += 1

        # 3. Update idRedirects (chain-free)
        id_redirects = dict(raw.get("idRedirects") or {})
        for old_id, target_id in reds.items():
            id_redirects[old_id] = target_id
        # Resolve any transitive redirects
        for k in list(id_redirects.keys()):
            seen = {k}
            cur = id_redirects[k]
            while cur in id_redirects and cur not in seen:
                seen.add(cur)
                cur = id_redirects[cur]
            id_redirects[k] = cur
        raw["idRedirects"] = id_redirects

        # 4. Recompute chapter/section counts & stats
        tot_k, tot_p = 0, 0
        for ch in raw["chapters"]:
            ck, cp = 0, 0
            for sec in ch["sections"]:
                sk = sum(1 for e in sec["entries"] if e["category"] == "knowledge")
                sp = sum(1 for e in sec["entries"] if e["category"] == "problem")
                sec["counts"] = {"knowledge": sk, "problem": sp, "total": sk + sp}
                ck += sk
                cp += sp
            ch["counts"] = {"knowledge": ck, "problem": cp, "total": ck + cp}
            tot_k += ck
            tot_p += cp
        raw["stats"] = dict(raw.get("stats") or {})
        raw["stats"]["knowledge"] = tot_k
        raw["stats"]["problem"] = tot_p
        raw["stats"]["total"] = tot_k + tot_p
        raw["stats"]["v3_pilot_applied_at"] = _utc_now_iso()

        _atomic_write_json(json_path, raw)
        print(f"[APPLY] {subj}: inserted={inserted}, absorbed={len(reds)}, total_entries={tot_k + tot_p} (K={tot_k}, P={tot_p})")


def main():
    parser = argparse.ArgumentParser(description="Column math SSOT v3.0.0 融合与三步难度校准管线")
    parser.add_argument("--pilot", action="store_true", help="运行双科试点（数分 Ch02 + 高代 Ch04）")
    parser.add_argument("--subject", choices=["ma", "aa", "all"], default="all")
    parser.add_argument("--dry-run", action="store_true")
    parser.add_argument("--run", action="store_true")
    parser.add_argument("--assemble", action="store_true", help="直接从 _cache/ 合并组装 v3_pilot_patch.json 与审阅报告")
    parser.add_argument("--apply", action="store_true")
    parser.add_argument("--workers", type=int, default=4)
    args = parser.parse_args()

    if not args.pilot:
        print("Phase 2 supports --pilot; Phase 3 full-bank mode will expand chapter selection.")
        sys.exit(1)

    CACHE_DIR.mkdir(parents=True, exist_ok=True)
    tax, anc = load_specs()
    subjects = ["math_analysis", "advanced_algebra"] if args.subject == "all" else (
        ["math_analysis"] if args.subject == "ma" else ["advanced_algebra"]
    )

    if args.dry_run:
        for subj in subjects:
            _, pk, pp, _ = load_pilot_scope(subj)
            print(f"[DRY-RUN] {subj}: pilot_k={len(pk)}, pilot_p={len(pp)} (batches={len(chunks(pp, 18))})")
        return

    patch_path = OUT_DIR / "v3_pilot_patch.json"

    if args.run:
        cfg = load_ai_config(CONFIG_PATH)
        patches = json.loads(patch_path.read_text(encoding="utf-8")) if patch_path.exists() else {}
        for subj in subjects:
            print(f"\n================ Running v3 Pilot Pipeline: {subj} ================")
            _, pk, pp, all_k = load_pilot_scope(subj)
            k_map = run_stage_map_k(subj, cfg, tax, pk, args.workers)
            classified = run_stage_classify(subj, cfg, tax, anc, pp, pk, all_k, args.workers)
            fused = run_stage_fuse(subj, cfg, tax, pp, classified, args.workers)
            calibrated = run_stage_calibrate(subj, cfg, tax, anc, pp, classified, fused, args.workers)
            patches[subj] = build_pilot_patch(subj, tax, pk, pp, k_map, classified, fused, calibrated)
        _atomic_write_json(patch_path, patches)
        write_review_report(tax, patches)
        print(f"\nPilot patch saved to {patch_path}")
        return

    if args.assemble:
        patches = {}
        for subj in subjects:
            _, pk, pp, _ = load_pilot_scope(subj)
            k_map = json.loads((CACHE_DIR / f"{subj}_stageA_map_k.json").read_text(encoding="utf-8"))
            classified = {}
            for pf in sorted(CACHE_DIR.glob(f"{subj}_stageB_p*.json")):
                classified.update(json.loads(pf.read_text(encoding="utf-8")))
            missing_b = [p["id"] for p in pp if p["id"] not in classified]
            if missing_b:
                raise RuntimeError(f"[{subj}] Stage B missing {len(missing_b)} IDs: {missing_b[:10]}")
            fused = json.loads((CACHE_DIR / f"{subj}_stageC_all.json").read_text(encoding="utf-8"))
            calibrated = json.loads((CACHE_DIR / f"{subj}_stageD_all.json").read_text(encoding="utf-8"))
            patches[subj] = build_pilot_patch(subj, tax, pk, pp, k_map, classified, fused, calibrated)
        _atomic_write_json(patch_path, patches)
        write_review_report(tax, patches)
        print(f"Assembled pilot patch: {patch_path}")
        return

    if args.apply:
        if not patch_path.exists():
            raise FileNotFoundError(f"Patch not found: {patch_path}. Run --pilot --run first.")
        patches = json.loads(patch_path.read_text(encoding="utf-8"))
        selected = {s: patches[s] for s in subjects if s in patches}
        apply_pilot_patches(tax, selected)
        print("Pilot patches atomically applied to SSOT!")
        return

    parser.print_help()


if __name__ == "__main__":
    main()
