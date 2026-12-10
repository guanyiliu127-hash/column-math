# -*- coding: utf-8 -*-
"""
curate_problem_tiers.py — Column math 离线题库去重与三层分级工具（零第三方依赖）

工作流：
  阶段 1（离线打标与审阅产出）：
    - --dry-run : 仅统计 112 个小节题量与动态 core 配额分配，不调 API、不改文件
    - --run     : 按小节（>40 题自动拆分为 ≤35 题批次并注入前批已选 core 摘要）调用兼容 OpenAI 接口打标，
                  支持 --resume 断点续跑，产出单节缓存、可编辑映射表 tier_map.json 与审阅报告 TIER_REVIEW_REPORT.md

  阶段 2（审阅确认后原子写回 SSOT）：
    - --apply   : 校验 tier_map.json，无损原子写回 fused_knowledge_base 双科 JSON（严格校验总条目 3,863），
                  同步确保 schema.json 包含可选字段定义，并自动调用 build_app_data.py 重新构建前端数据包
"""

from __future__ import annotations

import argparse
from datetime import datetime, timezone
import json
import math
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

from tutor_service import (  # noqa: E402
    _build_completions_url,
    _format_http_error,
    _has_accidental_control_chars,
    _is_local_endpoint,
    _repair_json_string_escapes,
)

DEFAULT_KB_DIR = REPO_ROOT / "fused_knowledge_base"
DEFAULT_OUT_DIR = REPO_ROOT / "study_derivatives" / "tier_curation"
DEFAULT_CONFIG_PATH = APP_DIR / "user_data" / "ai_config.json"
DEFAULT_APP_OUT_DIR = APP_DIR
BUILD_APP_DATA_SCRIPT = APP_DIR / "build_app_data.py"

VALID_TIERS = ("core", "challenge", "archive")
VALID_TIER_SET = set(VALID_TIERS)

SECTION_SPLIT_THRESHOLD = 40
MAX_BATCH_SIZE = 35
PRIMARY_TRUNCATE_LIMIT = 260
LLM_TEMPERATURE = 0.15
MAX_RETRIES = 3

EXPECTED_CANONICAL_COUNTS = {
    "math_analysis": 2746,
    "advanced_algebra": 1117,
    "total": 3863,
}

SUBJECT_SPECS: dict[str, dict[str, Any]] = {
    "ma": {
        "code": "ma",
        "subject": "math_analysis",
        "label": "数学分析",
        "rel_json": Path("math_analysis") / "fused_math_analysis.json",
        "target_core": 500,
        "ratio": 0.235,
        "min_floor": 3,
        "max_cap": 14,
    },
    "aa": {
        "code": "aa",
        "subject": "advanced_algebra",
        "label": "高等代数",
        "rel_json": Path("advanced_algebra") / "fused_advanced_algebra.json",
        "target_core": 300,
        "ratio": 0.39,
        "min_floor": 4,
        "max_cap": 16,
    },
}

SUBJECT_NAME_TO_CODE = {spec["subject"]: code for code, spec in SUBJECT_SPECS.items()}

# 剔除常见 Emoji / 装饰符（保留全部数学符号与中日韩标点）
_EMOJI_RE = re.compile(
    "["
    "\U0001F300-\U0001F6FF"
    "\U0001F700-\U0001F77F"
    "\U0001F780-\U0001F7FF"
    "\U0001F800-\U0001F8FF"
    "\U0001F900-\U0001F9FF"
    "\U0001FA00-\U0001FAFF"
    "\U00002702-\U000027B0"
    "\U0000FE0F"
    "]+",
    flags=re.UNICODE,
)

CURATION_SYSTEM_PROMPT = """你是考研数学（数学分析与高等代数）多教材融合题库的总编审，负责对同一小节内的题目进行跨书去重与三层分级（`core` / `challenge` / `archive`）。

【分级标准】
1. `core`（精刷母题）：
   - 覆盖本节所有核心证明方法、典型构造技巧与考研高频母题；
   - 同一套路跨书重复（华东师大 / 王萼芳 / 李扬 / 谢惠民 / 程艺）只保留最经典、表述最清晰的 1 道为 `core`；
   - 本批 `core` 数量应紧贴用户提示词给出的本批 `core` 目标配额（偏差不超过 ±1 题）。
2. `challenge`（进阶拔高）：
   - 谢惠民参考题、程艺高难专题、王萼芳总习题或强构造性难题等有明显区分度的拔高题（约占题量的 15%–20%）。
3. `archive`（同构/备查）：
   - 纯机械套公式计算练习；
   - 或与某道已选 `core` 母题（含前序批次已选 `core` 或本批所选 `core`）思路高度重合的平行变式题、跨书同构题。

【输出格式硬性要求】
- 只输出一个合法的 JSON 数组 `[...]`，不得输出任何解释文字、前言后记或 Emoji。
- 输入中的每个题目 `id` 必须且只能出现 1 次，严禁遗漏或编造 `id`。
- 数组每项必须严格包含以下 5 个字段：
  {
    "id": "输入原题ID",
    "tier": "core | challenge | archive",
    "duplicate_of": "若 tier 为 archive 且属于某道 core 题的跨书重复或同构变式，填该 core 题 ID；否则填 null",
    "reason": "不超过20字的克制学术理由，严禁使用Emoji",
    "hint": "仅对 core 与 challenge 输出1句不超过45字的破题直觉（标准 $...$ 行内 LaTeX，点明关键定理或辅助构造，不剧透完整证明）；archive 必须填 \"\""
  }
- 所有 JSON 字符串中的 LaTeX 反斜杠请双写转义（例如 `\\\\varepsilon`、`\\\\frac`、`\\\\sum`、`\\\\to`）。"""


def _utc_now_iso() -> str:
    return datetime.now(timezone.utc).replace(microsecond=0).isoformat().replace("+00:00", "Z")


def _atomic_write_text(target_path: Path, content: str) -> None:
    target_path.parent.mkdir(parents=True, exist_ok=True)
    tmp_path = target_path.with_name(f"{target_path.name}.{os.getpid()}.tmp")
    tmp_path.write_text(content, encoding="utf-8")
    os.replace(tmp_path, target_path)


def _atomic_write_json(target_path: Path, payload: Any) -> None:
    text = json.dumps(payload, ensure_ascii=False, indent=2) + "\n"
    _atomic_write_text(target_path, text)


def _redact_secret(message: str, secret: str) -> str:
    msg = str(message or "")
    key = str(secret or "").strip()
    if key and len(key) >= 4 and key in msg:
        msg = msg.replace(key, "[REDACTED]")
    return msg


def _clean_single_line(text: Any) -> str:
    s = str(text or "")
    s = _EMOJI_RE.sub("", s)
    # 规范化裸 \(...\) 与 \[...\] 为 $...$
    s = re.sub(r"\\\(([\s\S]*?)\\\)", r"$\1$", s)
    s = re.sub(r"\\\[([\s\S]*?)\\\]", r"$\1$", s)
    s = re.sub(r"\s+", " ", s).strip()
    return s


def _truncate_primary(primary: Any, limit: int = PRIMARY_TRUNCATE_LIMIT) -> str:
    s = re.sub(r"\s+", " ", str(primary or "")).strip()
    if len(s) <= limit:
        return s
    cut = s[: max(1, limit - 1)].rstrip()
    # 避免恰好截断在孤立反斜杠上破坏转义可读性
    while cut.endswith("\\"):
        cut = cut[:-1]
    return cut + "…"


def load_ai_config(config_path: Path) -> dict[str, str]:
    """从本机 ai_config.json 安全读取接口配置，绝不外泄密钥。"""
    if not config_path.is_file():
        raise FileNotFoundError(
            f"未找到接口配置文件：{config_path}。请先在应用中配置或创建包含 base_url / api_key / model 的 JSON 文件。"
        )
    try:
        raw = json.loads(config_path.read_text(encoding="utf-8"))
    except Exception as exc:
        raise ValueError(f"解析配置文件失败（{config_path}）：{exc}") from exc
    if not isinstance(raw, dict):
        raise ValueError(f"配置文件根节点必须为 JSON 对象：{config_path}")

    base_url = str(raw.get("base_url") or "").strip().rstrip("/")
    api_key = str(raw.get("api_key") or "").strip()
    model = str(raw.get("model") or "").strip()

    url = _build_completions_url(base_url)
    if not model:
        raise ValueError(f"配置文件中缺少有效的 model 字段：{config_path}")
    if not api_key and not _is_local_endpoint(base_url):
        raise ValueError(f"配置文件中 api_key 为空（非本地接口必须提供密钥）：{config_path}")

    return {
        "base_url": base_url,
        "completions_url": url,
        "api_key": api_key,
        "model": model,
    }


def allocate_section_quotas(
    problem_counts: list[int],
    *,
    target_core: int,
    ratio: float,
    min_floor: int,
    max_cap: int,
) -> list[int]:
    """
    按小节题目数量比例动态分配每节 core 目标配额：
      - 单节下界：min(count, min_floor)
      - 单节上界：min(count, max_cap)
      - 全科总和精准锚定至 target_core（若小样本测试集总题数小于 target_core，则按 ratio 比例缩放）
    """
    n = len(problem_counts)
    total_problems = sum(problem_counts)
    if n == 0 or total_problems == 0:
        return [0] * n

    lo = [min(c, min_floor) if c > 0 else 0 for c in problem_counts]
    hi = [min(c, max_cap) if c > 0 else 0 for c in problem_counts]

    raw_desired = target_core if total_problems >= target_core else round(total_problems * ratio)
    desired = min(sum(hi), max(sum(lo), raw_desired))

    if desired <= sum(lo):
        return lo
    if desired >= sum(hi):
        return hi

    low_alpha, high_alpha = 0.0, 10.0
    for _ in range(64):
        mid = (low_alpha + high_alpha) / 2.0
        cur_sum = sum(min(hi[i], max(lo[i], mid * problem_counts[i])) for i in range(n))
        if cur_sum < desired:
            low_alpha = mid
        else:
            high_alpha = mid

    alpha = (low_alpha + high_alpha) / 2.0
    exact = [min(hi[i], max(lo[i], alpha * problem_counts[i])) for i in range(n)]
    quotas = [int(math.floor(x + 1e-12)) for x in exact]
    remainder = desired - sum(quotas)

    order = sorted(
        range(n),
        key=lambda i: (round(exact[i] - quotas[i], 12), problem_counts[i], -i),
        reverse=True,
    )
    for idx in order:
        if remainder <= 0:
            break
        if quotas[idx] < hi[idx]:
            quotas[idx] += 1
            remainder -= 1

    return quotas


def split_problem_batches(
    problems: list[dict[str, Any]],
    threshold: int = SECTION_SPLIT_THRESHOLD,
    max_batch_size: int = MAX_BATCH_SIZE,
) -> list[list[dict[str, Any]]]:
    """若单节题目超过 40 道，自动均分为每批 <= 35 道，避免尾批过碎或超长上下文漏判。"""
    total = len(problems)
    if total == 0:
        return []
    if total <= threshold:
        return [problems]

    num_batches = math.ceil(total / max_batch_size)
    base_size, extra = divmod(total, num_batches)
    batches: list[list[dict[str, Any]]] = []
    cursor = 0
    for b_idx in range(num_batches):
        step = base_size + (1 if b_idx < extra else 0)
        batches.append(problems[cursor : cursor + step])
        cursor += step
    return batches


def extract_json_array(raw_text: str) -> list[dict[str, Any]]:
    """
    复用 tutor_service._repair_json_string_escapes 容错提取模型返回的 JSON 数组：
      - 支持剥离 <think>...</think> 与 ```json ... ``` 代码块；
      - 自动修复未转义的 LaTeX 反斜杠（如 \\varepsilon、\\frac、\\to、\\right、\\neq、\\sum）；
      - 兼容顶层数组 `[...]` 或常见对象包裹 `{"items": [...]}`。
    """
    text = str(raw_text or "").strip()
    if not text:
        raise ValueError("模型返回内容为空")

    text = re.sub(r"<think>[\s\S]*?</think>", "", text, flags=re.IGNORECASE).strip()
    fenced = re.search(r"```(?:json)?\s*([\s\S]*?)```", text, flags=re.IGNORECASE)
    if fenced:
        text = fenced.group(1).strip()

    arr_start = text.find("[")
    arr_end = text.rfind("]")
    obj_start = text.find("{")
    obj_end = text.rfind("}")

    candidates: list[str] = []
    if arr_start != -1 and arr_end != -1 and arr_end > arr_start:
        if obj_start == -1 or arr_start < obj_start:
            candidates.append(text[arr_start : arr_end + 1])
            if obj_start != -1 and obj_end != -1 and obj_end > obj_start:
                candidates.append(text[obj_start : obj_end + 1])
        else:
            if obj_end > obj_start:
                candidates.append(text[obj_start : obj_end + 1])
            candidates.append(text[arr_start : arr_end + 1])
    elif obj_start != -1 and obj_end != -1 and obj_end > obj_start:
        candidates.append(text[obj_start : obj_end + 1])

    if not candidates:
        raise ValueError("模型输出中未找到 JSON 数组或对象边界")

    last_err: Exception | None = None
    for cand in candidates:
        parsed: Any = None
        # 预修复 _repair_json_string_escapes 易被当成控制字符的短 LaTeX 命令（如 \ne, \ni, \rm）
        pre_cand = re.sub(r"(?<!\\)\\(ne|ni|rm)(?![a-zA-Z])", r"\\\\\1", cand)
        # 再经 _repair_json_string_escapes 修复全部单斜杠 LaTeX 命令（\frac/\to/\right/\neq/\varepsilon 等）
        repaired = _repair_json_string_escapes(pre_cand)
        for attempt_str in (repaired, cand):
            try:
                candidate_obj = json.loads(attempt_str, strict=False)
                if not _has_accidental_control_chars(candidate_obj):
                    parsed = candidate_obj
                    break
            except json.JSONDecodeError as exc:
                last_err = exc

        if parsed is None:
            continue

        if isinstance(parsed, list):
            return [item for item in parsed if isinstance(item, dict)]

        if isinstance(parsed, dict):
            for key in ("items", "results", "data", "problems", "entries"):
                val = parsed.get(key)
                if isinstance(val, list):
                    return [item for item in val if isinstance(item, dict)]

    raise ValueError(f"无法将模型输出解析为分级 JSON 数组：{last_err or '结构不匹配'}")


def load_subject_sections(kb_dir: Path, subject_code: str) -> tuple[dict[str, Any], list[dict[str, Any]]]:
    """加载单科知识库并计算该科全部小节的动态 core 配额。"""
    spec = SUBJECT_SPECS[subject_code]
    json_path = kb_dir / spec["rel_json"]
    if not json_path.is_file():
        raise FileNotFoundError(f"未找到知识库文件：{json_path}")

    raw = json.loads(json_path.read_text(encoding="utf-8"))
    sections_plan: list[dict[str, Any]] = []

    for ch in raw.get("chapters") or []:
        ch_num = int(ch["number"])
        ch_slug = str(ch.get("slug") or "")
        ch_title = str(ch.get("title") or "")
        for sec in ch.get("sections") or []:
            entries = list(sec.get("entries") or [])
            knowledge_entries = [e for e in entries if e.get("category") == "knowledge"]
            problem_entries = [e for e in entries if e.get("category") == "problem"]
            sections_plan.append(
                {
                    "subject_code": subject_code,
                    "subject": spec["subject"],
                    "subject_label": spec["label"],
                    "chapter_number": ch_num,
                    "chapter_slug": ch_slug,
                    "chapter_title": ch_title,
                    "section_id": str(sec["id"]),
                    "section_title": str(sec.get("title") or ""),
                    "knowledge_entries": knowledge_entries,
                    "problem_entries": problem_entries,
                    "knowledge_count": len(knowledge_entries),
                    "problem_count": len(problem_entries),
                }
            )

    quotas = allocate_section_quotas(
        [s["problem_count"] for s in sections_plan],
        target_core=spec["target_core"],
        ratio=spec["ratio"],
        min_floor=spec["min_floor"],
        max_cap=spec["max_cap"],
    )
    for sec_info, quota in zip(sections_plan, quotas):
        sec_info["core_quota"] = quota
        sec_info["batches"] = split_problem_batches(sec_info["problem_entries"])

    return raw, sections_plan


def _cache_file_path(cache_dir: Path, subject_code: str, section_id: str) -> Path:
    safe_sec = re.sub(r"[^A-Za-z0-9._-]+", "_", section_id)
    return cache_dir / f"{subject_code}_{safe_sec}.json"


def _load_valid_section_cache(
    cache_path: Path,
    expected_problem_ids: list[str],
) -> dict[str, Any] | None:
    if not cache_path.is_file():
        return None
    try:
        data = json.loads(cache_path.read_text(encoding="utf-8"))
    except Exception:
        return None
    if not isinstance(data, dict):
        return None
    items = data.get("items")
    if not isinstance(items, list):
        return None

    cached_ids: list[str] = []
    for it in items:
        if not isinstance(it, dict):
            return None
        pid = str(it.get("id") or "").strip()
        tier = str(it.get("tier") or "").strip()
        if not pid or tier not in VALID_TIER_SET:
            return None
        cached_ids.append(pid)

    if set(cached_ids) != set(expected_problem_ids) or len(cached_ids) != len(expected_problem_ids):
        return None
    return data


def _build_batch_user_prompt(
    sec_info: dict[str, Any],
    batch: list[dict[str, Any]],
    batch_idx: int,
    total_batches: int,
    batch_core_quota: int,
    prior_cores: list[dict[str, str]],
) -> str:
    knowledge_titles = [
        f"- [{e.get('type', '知识点')}] { _clean_single_line(e.get('title', '')) }"
        for e in sec_info["knowledge_entries"]
        if _clean_single_line(e.get("title", ""))
    ]
    knowledge_block = (
        "\n".join(knowledge_titles[:30])
        if knowledge_titles
        else "（本节为综合练习/附录小节，请结合章节与小节标题判定核心题型）"
    )

    batch_len = len(batch)
    rem_after_core = max(0, batch_len - batch_core_quota)
    chal_lo = min(rem_after_core, math.floor(batch_len * 0.15))
    chal_hi = max(chal_lo, min(rem_after_core, math.ceil(batch_len * 0.20)))

    if total_batches == 1:
        quota_block = (
            f"本节共 {sec_info['problem_count']} 道题（单批处理）：\n"
            f"- `core` 目标配额：**{batch_core_quota} 题**（允许 ±1 题微调，严禁大幅超标或缩水）\n"
            f"- `challenge` 建议配额：{chal_lo}–{chal_hi} 题（约 15%–20%，无明显拔高题可少选）\n"
            f"- 其余题目归为 `archive`（若与某道 `core` 同套路/跨书重复，请填写 `duplicate_of` 为该 `core` 的 `id`）。"
        )
    else:
        quota_block = (
            f"本节总计 {sec_info['problem_count']} 道题（全节 `core` 总配额 {sec_info['core_quota']} 题），"
            f"当前为第 **{batch_idx + 1}/{total_batches}** 批（本批共 {batch_len} 题）：\n"
            f"- 本批 `core` 目标配额：**{batch_core_quota} 题**\n"
            f"- 本批 `challenge` 建议配额：{chal_lo}–{chal_hi} 题\n"
            f"- 其余题目归为 `archive`。"
        )

    prior_block = ""
    if prior_cores:
        lines = [
            f"- `{c['id']}`｜[{c['sourceLabel']}] {c['title']}（已选理由：{c['reason']}｜摘要：{c['excerpt']}）"
            for c in prior_cores
        ]
        prior_block = (
            "\n【前序批次已选 `core` 母题摘要（跨批去重锚点）】\n"
            + "\n".join(lines)
            + "\n注意：若本批题目与上方已选 `core` 母题属于同一方法套路或跨书同构题，请勿重复选为 `core`，"
            "应标为 `\"tier\": \"archive\"` 并将 `\"duplicate_of\"` 填为上方对应 `core` 的 `id`。\n"
        )

    problem_items = [
        {
            "id": str(p["id"]),
            "sourceLabel": _clean_single_line(p.get("sourceLabel") or p.get("origin") or ""),
            "title": _clean_single_line(p.get("title") or ""),
            "primary": _truncate_primary(p.get("primary") or "", PRIMARY_TRUNCATE_LIMIT),
        }
        for p in batch
    ]
    problems_json = json.dumps(problem_items, ensure_ascii=False, indent=2)

    return (
        f"【所属学科与章节】\n"
        f"学科：{sec_info['subject_label']}（{sec_info['subject']}）\n"
        f"章节：第 {sec_info['chapter_number']} 章｜{sec_info['chapter_title']}\n"
        f"小节：{sec_info['section_id']}｜{sec_info['section_title']}\n\n"
        f"【本节核心知识点标题】\n{knowledge_block}\n\n"
        f"【配额与去重约束】\n{quota_block}\n"
        f"{prior_block}\n"
        f"【待分级题目列表（共 {batch_len} 题）】\n"
        f"{problems_json}\n\n"
        f"请直接输出包含上述 {batch_len} 道题分级结果的严格 JSON 数组："
    )


def _call_chat_completion_with_retry(
    cfg: dict[str, str],
    system_prompt: str,
    user_prompt: str,
    *,
    base_delay: float,
    max_retries: int = MAX_RETRIES,
    timeout: float = 120.0,
) -> list[dict[str, Any]]:
    """调用 OpenAI 兼容接口并解析 JSON 数组，带指数退避重试（最多 3 次）。"""
    url = cfg["completions_url"]
    api_key = cfg["api_key"]
    model = cfg["model"]

    headers = {
        "Content-Type": "application/json",
        "Accept": "application/json",
        "User-Agent": "ColumnMath-TierCurator/1.0",
    }
    if api_key:
        headers["Authorization"] = f"Bearer {api_key}"

    payload = {
        "model": model,
        "temperature": LLM_TEMPERATURE,
        "stream": False,
        "messages": [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_prompt},
        ],
    }
    body_bytes = json.dumps(payload, ensure_ascii=False).encode("utf-8")

    last_exc: Exception | None = None
    total_attempts = 1 + max(0, max_retries)

    for attempt in range(total_attempts):
        try:
            req = urllib.request.Request(url, data=body_bytes, headers=headers, method="POST")
            with urllib.request.urlopen(req, timeout=timeout) as resp:
                raw_resp = resp.read().decode("utf-8", errors="replace")
            resp_obj = json.loads(raw_resp)
            choices = resp_obj.get("choices") or []
            if not choices or not isinstance(choices[0], dict):
                raise ValueError("上游响应缺少有效的 choices 字段")
            msg = choices[0].get("message") or {}
            content = str(msg.get("content") or "")
            items = extract_json_array(content)
            if not items:
                raise ValueError("解析得到的分级数组为空")
            return items
        except urllib.error.HTTPError as exc:
            err_msg = _redact_secret(_format_http_error(exc), api_key)
            last_exc = RuntimeError(err_msg)
            # 401/403 鉴权错误无需无意义重试
            if getattr(exc, "code", 0) in (401, 403):
                raise last_exc from None
        except urllib.error.URLError as exc:
            err_msg = _redact_secret(f"网络请求异常：{exc.reason}", api_key)
            last_exc = RuntimeError(err_msg)
        except Exception as exc:
            err_msg = _redact_secret(str(exc), api_key)
            last_exc = RuntimeError(err_msg)

        if attempt < total_attempts - 1:
            backoff = max(0.2, base_delay if base_delay > 0 else 0.2) * (2 ** attempt)
            print(
                f"    [重试 {attempt + 1}/{max_retries}] {last_exc}，等待 {backoff:.2f}s 后重试...",
                file=sys.stderr,
            )
            time.sleep(backoff)

    raise RuntimeError(f"连续重试 {max_retries} 次后仍失败：{last_exc}")


def _normalize_batch_results(
    raw_items: list[dict[str, Any]],
    batch_problems: list[dict[str, Any]],
    valid_kb_problem_ids: set[str],
) -> tuple[list[dict[str, Any]], list[str]]:
    """
    校验并规范化单批模型输出：
      - 过滤未知 ID 与重复 ID；
      - 约束 reason <= 20 字（超长温和截断）、无 Emoji；
      - 约束 archive 的 hint 强制为 ""，core/challenge 的 hint <= 45 字（超长温和截断）；
      - 若模型未返回任何合法本批 ID，则抛出异常触发重试；
      - 对少量漏返 ID 记录告警并兜底标为 archive。
    """
    batch_id_order = [str(p["id"]) for p in batch_problems]
    batch_id_set = set(batch_id_order)

    by_id: dict[str, dict[str, Any]] = {}
    for raw in raw_items:
        if not isinstance(raw, dict):
            continue
        pid = str(raw.get("id") or "").strip()
        if not pid or pid not in batch_id_set or pid in by_id:
            continue
        tier = str(raw.get("tier") or "").strip().lower()
        if tier not in VALID_TIER_SET:
            continue

        dup_raw = raw.get("duplicate_of")
        dup_id: str | None = None
        if tier == "archive" and dup_raw is not None:
            cand_dup = str(dup_raw).strip()
            if (
                cand_dup
                and cand_dup.lower() not in ("null", "none", "n/a")
                and cand_dup != pid
                and cand_dup in valid_kb_problem_ids
            ):
                dup_id = cand_dup

        reason = _clean_single_line(raw.get("reason") or "")
        if len(reason) > 24:
            reason = reason[:23].rstrip("，、； ") + "…"
        if not reason:
            reason = {
                "core": "覆盖本节核心方法母题",
                "challenge": "进阶综合拔高题",
                "archive": "平行练习或同构变式",
            }[tier]

        if tier == "archive":
            hint = ""
        else:
            hint = _clean_single_line(raw.get("hint") or "")
            if len(hint) > 52:
                # 避免截断未闭合的 $ 公式：仅在偶数个 $ 时截断
                candidate_cut = hint[:51].rstrip("，、； ")
                if candidate_cut.count("$") % 2 == 0:
                    hint = candidate_cut + "…"

        by_id[pid] = {
            "id": pid,
            "tier": tier,
            "duplicate_of": dup_id,
            "reason": reason,
            "hint": hint,
        }

    if batch_problems and not by_id:
        raise ValueError("模型返回的 JSON 中未匹配到任何当前批次题目 ID")

    normalized: list[dict[str, Any]] = []
    missing_ids: list[str] = []
    for pid in batch_id_order:
        if pid in by_id:
            normalized.append(by_id[pid])
        else:
            missing_ids.append(pid)
            normalized.append(
                {
                    "id": pid,
                    "tier": "archive",
                    "duplicate_of": None,
                    "reason": "模型漏返默认归档",
                    "hint": "",
                    "missing_fallback": True,
                }
            )

    # 二次校验：本节内若 duplicate_of 指向了非 core 题且该目标就在本批已知非 core，则清理无效指向
    local_non_core = {it["id"] for it in normalized if it["tier"] != "core"}
    for it in normalized:
        if it["duplicate_of"] and it["duplicate_of"] in local_non_core:
            it["duplicate_of"] = None

    return normalized, missing_ids


def curate_single_section(
    sec_info: dict[str, Any],
    cfg: dict[str, str],
    valid_kb_problem_ids: set[str],
    *,
    delay: float,
) -> tuple[dict[str, Any], int]:
    """对单个小节执行分级（支持多批拆分与跨批 core 摘要传递），返回 (cache_record, api_calls_made)。"""
    problems = sec_info["problem_entries"]
    batches = sec_info["batches"]

    if not problems:
        record = {
            "subject": sec_info["subject"],
            "subject_code": sec_info["subject_code"],
            "chapter_number": sec_info["chapter_number"],
            "chapter_slug": sec_info["chapter_slug"],
            "chapter_title": sec_info["chapter_title"],
            "section_id": sec_info["section_id"],
            "section_title": sec_info["section_title"],
            "problem_count": 0,
            "core_quota": 0,
            "batch_count": 0,
            "updated_at": _utc_now_iso(),
            "missing_ids": [],
            "items": [],
        }
        return record, 0

    prob_by_id = {str(p["id"]): p for p in problems}
    prior_cores: list[dict[str, str]] = []
    all_items: list[dict[str, Any]] = []
    all_missing: list[str] = []
    api_calls = 0
    total_batches = len(batches)

    for b_idx, batch in enumerate(batches):
        rem_problems = sum(len(batches[k]) for k in range(b_idx, total_batches))
        rem_quota = max(0, sec_info["core_quota"] - len(prior_cores))
        batch_core_quota = (
            min(len(batch), round(rem_quota * len(batch) / rem_problems))
            if rem_problems > 0
            else 0
        )

        user_prompt = _build_batch_user_prompt(
            sec_info,
            batch,
            b_idx,
            total_batches,
            batch_core_quota,
            prior_cores,
        )

        if api_calls > 0 and delay > 0:
            time.sleep(delay)

        raw_items = _call_chat_completion_with_retry(
            cfg,
            CURATION_SYSTEM_PROMPT,
            user_prompt,
            base_delay=delay,
        )
        api_calls += 1

        norm_items, missing_ids = _normalize_batch_results(
            raw_items,
            batch,
            valid_kb_problem_ids,
        )
        all_items.extend(norm_items)
        all_missing.extend(missing_ids)

        for it in norm_items:
            if it["tier"] == "core":
                src_p = prob_by_id[it["id"]]
                prior_cores.append(
                    {
                        "id": it["id"],
                        "sourceLabel": _clean_single_line(src_p.get("sourceLabel") or ""),
                        "title": _clean_single_line(src_p.get("title") or ""),
                        "reason": it["reason"],
                        "excerpt": _truncate_primary(src_p.get("primary") or "", 90),
                    }
                )

    # 全节收口校验：若 duplicate_of 指向同节内最终非 core 的题目，置为 None
    sec_non_core = {it["id"] for it in all_items if it["tier"] != "core"}
    for it in all_items:
        if it.get("duplicate_of") in sec_non_core:
            it["duplicate_of"] = None

    record = {
        "subject": sec_info["subject"],
        "subject_code": sec_info["subject_code"],
        "chapter_number": sec_info["chapter_number"],
        "chapter_slug": sec_info["chapter_slug"],
        "chapter_title": sec_info["chapter_title"],
        "section_id": sec_info["section_id"],
        "section_title": sec_info["section_title"],
        "problem_count": len(problems),
        "core_quota": sec_info["core_quota"],
        "batch_count": total_batches,
        "updated_at": _utc_now_iso(),
        "missing_ids": all_missing,
        "items": all_items,
    }
    return record, api_calls


def run_dry_run(
    all_plans: dict[str, list[dict[str, Any]]],
    selected_codes: list[str],
    chapter_filter: int | None,
) -> int:
    """打印各科、各章与各小节题量及动态配额统计（不发起任何网络请求）。"""
    print("=" * 84)
    print("Column math 题库三层分级 — DRY-RUN 动态配额与分批核验")
    print("=" * 84)

    grand_sections = 0
    grand_problems = 0
    grand_knowledge = 0
    grand_core_quota = 0
    grand_batches = 0

    for code in selected_codes:
        spec = SUBJECT_SPECS[code]
        full_secs = all_plans[code]
        full_p = sum(s["problem_count"] for s in full_secs)
        full_k = sum(s["knowledge_count"] for s in full_secs)
        full_q = sum(s["core_quota"] for s in full_secs)

        shown_secs = [
            s for s in full_secs
            if chapter_filter is None or s["chapter_number"] == chapter_filter
        ]
        shown_p = sum(s["problem_count"] for s in shown_secs)
        shown_k = sum(s["knowledge_count"] for s in shown_secs)
        shown_q = sum(s["core_quota"] for s in shown_secs)
        shown_split = [s for s in shown_secs if len(s["batches"]) > 1]
        shown_batches = sum(len(s["batches"]) for s in shown_secs)

        grand_sections += len(shown_secs)
        grand_problems += shown_p
        grand_knowledge += shown_k
        grand_core_quota += shown_q
        grand_batches += shown_batches

        ratio_pct = (full_q / full_p * 100.0) if full_p else 0.0
        print(
            f"\n[{spec['label']} ({code})] 全科共 {len(full_secs)} 节 | "
            f"总条目 {full_p + full_k} (知识 {full_k} + 题目 {full_p}) | "
            f"全科 core 目标配额 = {full_q} 题 ({ratio_pct:.1f}%, 保底 min(n,{spec['min_floor']}), 上限 {spec['max_cap']})"
        )
        if chapter_filter is not None:
            print(
                f"  -> 筛选第 {chapter_filter} 章：{len(shown_secs)} 节，题目 {shown_p} 道，"
                f"本章 core 配额合计 = {shown_q} 题，预计 API 批次数 = {shown_batches}"
            )
        else:
            print(
                f"  -> 超 {SECTION_SPLIT_THRESHOLD} 题自动分批小节：{len(shown_split)} 节 | "
                f"预计总 API 请求批次数（不含 0 题节）：{shown_batches}"
            )

        print(f"  {'章':>3s}  {'小节ID':<7s} {'题数':>4s} {'core配额':>8s} {'批次数':>6s}  小节标题")
        print("  " + "-" * 78)
        for s in shown_secs:
            b_cnt = len(s["batches"])
            b_str = f"{b_cnt}" if b_cnt <= 1 else f"{b_cnt} ({'+'.join(str(len(b)) for b in s['batches'])})"
            print(
                f"  {s['chapter_number']:>3d}  {s['section_id']:<7s} "
                f"{s['problem_count']:>4d} {s['core_quota']:>8d} {b_str:>10s}  {s['section_title']}"
            )

    print("\n" + "=" * 84)
    print(
        f"汇总：{grand_sections} 个小节 | 知识 {grand_knowledge} 条 + 题目 {grand_problems} 道 = "
        f"{grand_knowledge + grand_problems} 条 | core 目标配额总计 = {grand_core_quota} 题 | 预计 API 批次 = {grand_batches}"
    )
    print("=" * 84)
    return 0


def _load_existing_tier_map_entries(tier_map_path: Path) -> dict[str, dict[str, Any]]:
    if not tier_map_path.is_file():
        return {}
    try:
        raw = json.loads(tier_map_path.read_text(encoding="utf-8"))
    except Exception:
        return {}
    if not isinstance(raw, dict):
        return {}
    entries = raw.get("entries") if isinstance(raw.get("entries"), dict) else raw
    out: dict[str, dict[str, Any]] = {}
    for pid, info in entries.items():
        if isinstance(info, dict) and str(info.get("tier") or "") in VALID_TIER_SET:
            out[str(pid)] = dict(info)
    return out


def build_curation_artifacts(
    all_plans: dict[str, list[dict[str, Any]]],
    out_dir: Path,
    freshly_updated_sections: set[tuple[str, str]],
) -> tuple[Path, Path, dict[str, Any]]:
    """
    汇总 `_cache/` 下全部已完成小节，生成：
      1. `tier_map.json`（保留用户对未重跑小节的手工微调）
      2. `TIER_REVIEW_REPORT.md`（分布统计表 + 每章 core 完整题单 + 跨书同构清单 + 漏返告警）
    """
    cache_dir = out_dir / "_cache"
    tier_map_path = out_dir / "tier_map.json"
    report_path = out_dir / "TIER_REVIEW_REPORT.md"

    existing_manual_entries = _load_existing_tier_map_entries(tier_map_path)

    # 建立全库题目索引以提供标题与来源上下文
    problem_meta_by_id: dict[str, dict[str, Any]] = {}
    total_kb_problems = 0
    total_kb_sections = 0

    for code in ("ma", "aa"):
        for sec in all_plans[code]:
            total_kb_sections += 1
            for p in sec["problem_entries"]:
                pid = str(p["id"])
                total_kb_problems += 1
                problem_meta_by_id[pid] = {
                    "id": pid,
                    "subject": sec["subject"],
                    "subject_code": code,
                    "subject_label": sec["subject_label"],
                    "chapter_number": sec["chapter_number"],
                    "chapter_slug": sec["chapter_slug"],
                    "chapter_title": sec["chapter_title"],
                    "section_id": sec["section_id"],
                    "section_title": sec["section_title"],
                    "title": _clean_single_line(p.get("title") or ""),
                    "sourceLabel": _clean_single_line(p.get("sourceLabel") or p.get("origin") or ""),
                }

    merged_entries: dict[str, dict[str, Any]] = {}
    missing_fallback_records: list[dict[str, Any]] = []
    covered_sections_by_subj: dict[str, int] = {"ma": 0, "aa": 0}

    for code in ("ma", "aa"):
        for sec in all_plans[code]:
            sec_key = (code, sec["section_id"])
            expected_ids = [str(p["id"]) for p in sec["problem_entries"]]
            if not expected_ids:
                covered_sections_by_subj[code] += 1
                continue

            cache_path = _cache_file_path(cache_dir, code, sec["section_id"])
            cache_data = _load_valid_section_cache(cache_path, expected_ids)
            if cache_data is None:
                continue

            covered_sections_by_subj[code] += 1
            sec_missing_set = set(str(x) for x in (cache_data.get("missing_ids") or []))
            is_fresh = sec_key in freshly_updated_sections

            for item in cache_data["items"]:
                pid = str(item["id"])
                pmeta = problem_meta_by_id[pid]

                # 若本节本次由 --resume 跳过，且 tier_map.json 中已有用户审阅/修改记录，则保留用户修改
                if not is_fresh and pid in existing_manual_entries:
                    prev = existing_manual_entries[pid]
                    tier = str(prev.get("tier") or item["tier"]).strip()
                    if tier not in VALID_TIER_SET:
                        tier = item["tier"]
                    dup_val = prev.get("duplicate_of")
                    dup_of = str(dup_val).strip() if dup_val else None
                    if tier != "archive" or not dup_of:
                        dup_of = None
                    reason = _clean_single_line(prev.get("reason") or item.get("reason") or "")
                    hint = "" if tier == "archive" else _clean_single_line(prev.get("hint") or "")
                    is_missing_fb = bool(prev.get("missing_fallback", False))
                else:
                    tier = item["tier"]
                    dup_val = item.get("duplicate_of")
                    dup_of = str(dup_val).strip() if (tier == "archive" and dup_val) else None
                    reason = _clean_single_line(item.get("reason") or "")
                    hint = "" if tier == "archive" else _clean_single_line(item.get("hint") or "")
                    is_missing_fb = bool(item.get("missing_fallback") or pid in sec_missing_set)

                entry_record: dict[str, Any] = {
                    "subject": pmeta["subject"],
                    "chapter": pmeta["chapter_number"],
                    "section": pmeta["section_id"],
                    "sourceLabel": pmeta["sourceLabel"],
                    "title": pmeta["title"],
                    "tier": tier,
                    "duplicate_of": dup_of,
                    "reason": reason,
                    "hint": hint,
                }
                if is_missing_fb:
                    entry_record["missing_fallback"] = True
                    missing_fallback_records.append({**pmeta, **entry_record})

                merged_entries[pid] = entry_record

    # 全局校验 duplicate_of：若指向的已打标条目不是 core，则自动置空以免悬挂错误引用
    for pid, rec in merged_entries.items():
        dup_id = rec.get("duplicate_of")
        if dup_id:
            if dup_id not in problem_meta_by_id:
                rec["duplicate_of"] = None
            elif dup_id in merged_entries and merged_entries[dup_id]["tier"] != "core":
                rec["duplicate_of"] = None

    # 统计汇总
    by_tier_global = {"core": 0, "challenge": 0, "archive": 0}
    by_subject_stats: dict[str, dict[str, int]] = {}
    for code, spec in SUBJECT_SPECS.items():
        sname = spec["subject"]
        by_subject_stats[sname] = {
            "kb_sections": len(all_plans[code]),
            "covered_sections": covered_sections_by_subj[code],
            "kb_problems": sum(s["problem_count"] for s in all_plans[code]),
            "core_quota": sum(s["core_quota"] for s in all_plans[code]),
            "curated_problems": 0,
            "core": 0,
            "challenge": 0,
            "archive": 0,
            "duplicates": 0,
        }

    for pid, rec in merged_entries.items():
        t = rec["tier"]
        sname = rec["subject"]
        by_tier_global[t] += 1
        by_subject_stats[sname]["curated_problems"] += 1
        by_subject_stats[sname][t] += 1
        if rec.get("duplicate_of"):
            by_subject_stats[sname]["duplicates"] += 1

    now_iso = _utc_now_iso()
    tier_map_payload = {
        "schema_version": "1.0.0",
        "generated_at": now_iso,
        "summary": {
            "total_kb_sections": total_kb_sections,
            "covered_sections": sum(covered_sections_by_subj.values()),
            "total_kb_problems": total_kb_problems,
            "total_curated": len(merged_entries),
            "by_tier": by_tier_global,
            "by_subject": by_subject_stats,
            "missing_fallback_count": len(missing_fallback_records),
            "missing_fallback_ids": [r["id"] for r in missing_fallback_records],
        },
        "entries": merged_entries,
    }
    _atomic_write_json(tier_map_path, tier_map_payload)

    report_md = _render_review_report_markdown(
        all_plans=all_plans,
        merged_entries=merged_entries,
        problem_meta_by_id=problem_meta_by_id,
        summary=tier_map_payload["summary"],
        missing_fallback_records=missing_fallback_records,
        generated_at=now_iso,
    )
    _atomic_write_text(report_path, report_md)

    return tier_map_path, report_path, tier_map_payload["summary"]


def _esc_md_cell(text: Any) -> str:
    return str(text or "").replace("|", "\\|").replace("\n", " ").strip()


def _render_review_report_markdown(
    *,
    all_plans: dict[str, list[dict[str, Any]]],
    merged_entries: dict[str, dict[str, Any]],
    problem_meta_by_id: dict[str, dict[str, Any]],
    summary: dict[str, Any],
    missing_fallback_records: list[dict[str, Any]],
    generated_at: str,
) -> str:
    lines: list[str] = []
    total_curated = summary["total_curated"]
    total_kb = summary["total_kb_problems"]
    is_complete = total_curated == total_kb

    lines.append("# Column math 题库去重与三层分级审阅报告")
    lines.append("")
    lines.append(
        f"- **生成时间**：`{generated_at}`\n"
        f"- **覆盖进度**：已分级 `{total_curated} / {total_kb}` 题"
        f"（小节 `{summary['covered_sections']} / {summary['total_kb_sections']}`，"
        f"{'全库已完成' if is_complete else '当前为分章/增量试点快照'}）\n"
        f"- **审阅与人工微调方式**：可直接编辑同目录下的 `tier_map.json`（修改任意题目的 `tier`、`duplicate_of` 或 `hint`），"
        f"确认无误后执行 `python fused_math_app/tools/curate_problem_tiers.py --apply` 原子写回 SSOT。"
    )
    lines.append("")

    # 1. 双科与各章分布统计表
    lines.append("## 一、双科与各章分级分布统计")
    lines.append("")
    lines.append("### 1.1 双科总体分布")
    lines.append("")
    lines.append(
        "| 科目 | 小节覆盖 | 已分级/总题数 | 目标 `core` 配额 | 实际 `core` | `challenge` | `archive` | 跨书/同构标记 |"
    )
    lines.append("| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |")

    tot_quota = 0
    tot_dups = 0
    for code in ("ma", "aa"):
        spec = SUBJECT_SPECS[code]
        st = summary["by_subject"][spec["subject"]]
        cur = st["curated_problems"]
        tot_quota += st["core_quota"]
        tot_dups += st["duplicates"]
        c_pct = f"{st['core'] / cur * 100:.1f}%" if cur else "0.0%"
        ch_pct = f"{st['challenge'] / cur * 100:.1f}%" if cur else "0.0%"
        ar_pct = f"{st['archive'] / cur * 100:.1f}%" if cur else "0.0%"
        lines.append(
            f"| **{spec['label']}** | {st['covered_sections']}/{st['kb_sections']} | "
            f"{cur}/{st['kb_problems']} | {st['core_quota']} | "
            f"**{st['core']}** ({c_pct}) | {st['challenge']} ({ch_pct}) | {st['archive']} ({ar_pct}) | {st['duplicates']} |"
        )

    bt = summary["by_tier"]
    g_c_pct = f"{bt['core'] / total_curated * 100:.1f}%" if total_curated else "0.0%"
    g_ch_pct = f"{bt['challenge'] / total_curated * 100:.1f}%" if total_curated else "0.0%"
    g_ar_pct = f"{bt['archive'] / total_curated * 100:.1f}%" if total_curated else "0.0%"
    lines.append(
        f"| **全库合计** | {summary['covered_sections']}/{summary['total_kb_sections']} | "
        f"{total_curated}/{total_kb} | {tot_quota} | "
        f"**{bt['core']}** ({g_c_pct}) | {bt['challenge']} ({g_ch_pct}) | {bt['archive']} ({g_ar_pct}) | {tot_dups} |"
    )
    lines.append("")

    # 各章统计表
    for code in ("ma", "aa"):
        spec = SUBJECT_SPECS[code]
        lines.append(f"### 1.{2 if code == 'ma' else 3} {spec['label']}各章分布")
        lines.append("")
        lines.append("| 章号 | 章节标题 | 小节数 | 已分级/总题数 | 目标 `core` | 实际 `core` | `challenge` | `archive` |")
        lines.append("| :---: | :--- | :---: | :---: | :---: | :---: | :---: | :---: |")

        chapters_order: list[int] = []
        ch_buckets: dict[int, list[dict[str, Any]]] = {}
        for sec in all_plans[code]:
            cnum = sec["chapter_number"]
            if cnum not in ch_buckets:
                chapters_order.append(cnum)
                ch_buckets[cnum] = []
            ch_buckets[cnum].append(sec)

        for cnum in chapters_order:
            secs = ch_buckets[cnum]
            ctitle = secs[0]["chapter_title"]
            ch_total_p = sum(s["problem_count"] for s in secs)
            ch_quota = sum(s["core_quota"] for s in secs)
            ch_cur = 0
            ch_c = 0
            ch_ch = 0
            ch_ar = 0
            for s in secs:
                for p in s["problem_entries"]:
                    rec = merged_entries.get(str(p["id"]))
                    if rec:
                        ch_cur += 1
                        if rec["tier"] == "core":
                            ch_c += 1
                        elif rec["tier"] == "challenge":
                            ch_ch += 1
                        else:
                            ch_ar += 1
            lines.append(
                f"| {cnum} | {_esc_md_cell(ctitle)} | {len(secs)} | {ch_cur}/{ch_total_p} | "
                f"{ch_quota} | **{ch_c}** | {ch_ch} | {ch_ar} |"
            )
        lines.append("")

    # 2. 每章入选 core 的完整题单
    lines.append("## 二、每章入选 `core` 精刷母题完整题单")
    lines.append("")
    if bt["core"] == 0:
        lines.append("（当前缓存中暂无已入选 `core` 的题目。）")
        lines.append("")
    else:
        for code in ("ma", "aa"):
            spec = SUBJECT_SPECS[code]
            subj_has_core = any(
                merged_entries.get(str(p["id"]), {}).get("tier") == "core"
                for sec in all_plans[code]
                for p in sec["problem_entries"]
            )
            if not subj_has_core:
                continue

            lines.append(f"### {spec['label']}（`core` 题单）")
            lines.append("")

            chapters_order = []
            ch_buckets = {}
            for sec in all_plans[code]:
                cnum = sec["chapter_number"]
                if cnum not in ch_buckets:
                    chapters_order.append(cnum)
                    ch_buckets[cnum] = []
                ch_buckets[cnum].append(sec)

            for cnum in chapters_order:
                secs = ch_buckets[cnum]
                ch_cores: list[tuple[dict[str, Any], dict[str, Any], dict[str, Any]]] = []
                for s in secs:
                    for p in s["problem_entries"]:
                        pid = str(p["id"])
                        rec = merged_entries.get(pid)
                        if rec and rec["tier"] == "core":
                            ch_cores.append((s, problem_meta_by_id[pid], rec))
                if not ch_cores:
                    continue

                lines.append(f"#### 第 {cnum} 章 · {secs[0]['chapter_title']}（入选 {len(ch_cores)} 题）")
                lines.append("")
                for s, pmeta, rec in ch_cores:
                    src_badge = f"[{pmeta['sourceLabel']}] " if pmeta["sourceLabel"] else ""
                    hint_txt = rec["hint"] or "（无提示）"
                    lines.append(
                        f"- **`{pmeta['id']}`**（§{s['section_id']}）{src_badge}**{pmeta['title']}**\n"
                        f"  - 理由：{rec['reason']}\n"
                        f"  - 破题提示：{hint_txt}"
                    )
                lines.append("")

    # 3. 跨书同构重复题对照清单
    lines.append("## 三、跨书同构与平行重复题对照清单（`archive ID -> duplicate_of core ID`）")
    lines.append("")
    dup_pairs: list[tuple[dict[str, Any], dict[str, Any], dict[str, Any] | None]] = []
    for code in ("ma", "aa"):
        for sec in all_plans[code]:
            for p in sec["problem_entries"]:
                pid = str(p["id"])
                rec = merged_entries.get(pid)
                if rec and rec.get("duplicate_of"):
                    target_id = str(rec["duplicate_of"])
                    dup_pairs.append((problem_meta_by_id[pid], rec, problem_meta_by_id.get(target_id)))

    if not dup_pairs:
        lines.append("（当前已分级范围内未标记 `duplicate_of` 同构映射。）")
        lines.append("")
    else:
        cross_book_cnt = sum(
            1
            for src_m, _, tgt_m in dup_pairs
            if tgt_m and src_m["sourceLabel"] and tgt_m["sourceLabel"] and src_m["sourceLabel"] != tgt_m["sourceLabel"]
        )
        lines.append(
            f"共识别出 **{len(dup_pairs)}** 组同构/重复归档题目（其中跨来源教材同构 **{cross_book_cnt}** 组）："
        )
        lines.append("")
        for src_m, rec, tgt_m in dup_pairs:
            tgt_id = rec["duplicate_of"]
            if tgt_m:
                tgt_desc = f"`{tgt_id}`（{tgt_m['sourceLabel']} · {tgt_m['title']}）"
            else:
                tgt_desc = f"`{tgt_id}`"
            lines.append(
                f"- `{src_m['id']}`（{src_m['subject_label']} §{src_m['section_id']}｜{src_m['sourceLabel']} · {src_m['title']}）"
                f" -> {tgt_desc}｜理由：{rec['reason']}"
            )
        lines.append("")

    # 4. 缺失未返回 ID 告警
    lines.append("## 四、缺失未返回 ID 兜底告警")
    lines.append("")
    if not missing_fallback_records:
        lines.append("本次打标无缺失未返回 ID（全部已覆盖题目均由模型显式返回有效分级）。")
        lines.append("")
    else:
        lines.append(
            f"> [!WARNING]\n"
            f"> 共有 **{len(missing_fallback_records)}** 道题目未被模型显式返回分级，系统已自动将其兜底标为 `archive`，"
            f"建议在 `tier_map.json` 中人工复核："
        )
        lines.append("")
        for item in missing_fallback_records:
            lines.append(
                f"- `{item['id']}`（{item['subject_label']} 第 {item['chapter_number']} 章 §{item['section_id']}｜"
                f"{item['sourceLabel']} · {item['title']}） -> 已默认兜底为 `archive`"
            )
        lines.append("")

    return "\n".join(lines)


def run_curation(
    all_plans: dict[str, list[dict[str, Any]]],
    *,
    selected_codes: list[str],
    chapter_filter: int | None,
    resume: bool,
    delay: float,
    out_dir: Path,
    config_path: Path,
) -> int:
    """执行阶段 1：按小节调用大模型离线打标、写缓存并汇总 tier_map.json 与 TIER_REVIEW_REPORT.md。"""
    cfg = load_ai_config(config_path)
    cache_dir = out_dir / "_cache"
    cache_dir.mkdir(parents=True, exist_ok=True)

    valid_kb_problem_ids = {
        str(p["id"])
        for secs in all_plans.values()
        for sec in secs
        for p in sec["problem_entries"]
    }

    target_sections = [
        sec
        for code in selected_codes
        for sec in all_plans[code]
        if chapter_filter is None or sec["chapter_number"] == chapter_filter
    ]
    if not target_sections:
        raise ValueError("未匹配到任何待处理小节，请检查 --subject 与 --chapter 参数。")

    print(
        f"开始离线分级：待检小节 {len(target_sections)} 个 | 模型={cfg['model']} | "
        f"temperature={LLM_TEMPERATURE} | resume={resume} | delay={delay}s"
    )

    skipped_count = 0
    processed_count = 0
    total_api_calls = 0
    freshly_updated: set[tuple[str, str]] = set()

    for idx, sec in enumerate(target_sections, start=1):
        code = sec["subject_code"]
        sec_id = sec["section_id"]
        cache_path = _cache_file_path(cache_dir, code, sec_id)
        expected_ids = [str(p["id"]) for p in sec["problem_entries"]]
        prefix = f"[{idx}/{len(target_sections)}] [{code.upper()} 第{sec['chapter_number']}章 §{sec_id}]"

        if resume:
            cached = _load_valid_section_cache(cache_path, expected_ids)
            if cached is not None:
                c_core = sum(1 for it in cached["items"] if it.get("tier") == "core")
                print(f"{prefix} 命中有效缓存（{len(expected_ids)} 题, core={c_core}），自动跳过。")
                skipped_count += 1
                continue

        if total_api_calls > 0 and delay > 0 and sec["problem_count"] > 0:
            time.sleep(delay)

        print(
            f"{prefix} 正在分级：{sec['section_title']} "
            f"（共 {sec['problem_count']} 题，目标 core={sec['core_quota']}，分 {len(sec['batches'])} 批）..."
        )
        record, calls = curate_single_section(
            sec,
            cfg,
            valid_kb_problem_ids,
            delay=delay,
        )
        _atomic_write_json(cache_path, record)
        freshly_updated.add((code, sec_id))
        total_api_calls += calls
        processed_count += 1

        c_core = sum(1 for it in record["items"] if it["tier"] == "core")
        c_chal = sum(1 for it in record["items"] if it["tier"] == "challenge")
        c_arch = sum(1 for it in record["items"] if it["tier"] == "archive")
        miss_note = f" | 漏返兜底={len(record['missing_ids'])}" if record["missing_ids"] else ""
        print(
            f"    -> 完成：core={c_core} (配额 {sec['core_quota']}), "
            f"challenge={c_chal}, archive={c_arch}{miss_note}"
        )

    tier_map_path, report_path, summary = build_curation_artifacts(
        all_plans=all_plans,
        out_dir=out_dir,
        freshly_updated_sections=freshly_updated,
    )

    bt = summary["by_tier"]
    print("\n" + "=" * 84)
    print(
        f"阶段 1 完成：新处理 {processed_count} 节，缓存跳过 {skipped_count} 节，API 请求 {total_api_calls} 次\n"
        f"当前累计已分级：{summary['total_curated']}/{summary['total_kb_problems']} 题 "
        f"(core={bt['core']}, challenge={bt['challenge']}, archive={bt['archive']}, "
        f"漏返兜底={summary['missing_fallback_count']})\n"
        f"映射表：{tier_map_path}\n"
        f"审阅报告：{report_path}"
    )
    print("=" * 84)
    return 0


def ensure_schema_has_tier_properties(schema_path: Path) -> bool:
    """确保 schema.json 的 entries.items.properties 包含可选的 tier / duplicate_of / hint 定义。"""
    if not schema_path.is_file():
        return False

    schema = json.loads(schema_path.read_text(encoding="utf-8"))
    props = (
        schema.get("properties", {})
        .get("chapters", {})
        .get("items", {})
        .get("properties", {})
        .get("sections", {})
        .get("items", {})
        .get("properties", {})
        .get("entries", {})
        .get("items", {})
        .get("properties")
    )
    if not isinstance(props, dict):
        raise ValueError(f"schema.json 结构不符合预期，未找到 entries.items.properties：{schema_path}")

    desired_defs: dict[str, Any] = {
        "tier": {
            "type": "string",
            "enum": ["core", "challenge", "archive"],
            "description": "题目三层分级：core（精刷母题）、challenge（进阶拔高）、archive（同构/备查）",
        },
        "duplicate_of": {
            "type": ["string", "null"],
            "description": "若为跨书重复或同构变式题，指向对应的 core 母题 ID",
        },
        "hint": {
            "type": "string",
            "description": "一句话破题直觉提示（标准 $...$ LaTeX，不剧透完整证明）",
        },
    }

    changed = False
    for key, val in desired_defs.items():
        if props.get(key) != val:
            props[key] = val
            changed = True

    if changed:
        _atomic_write_json(schema_path, schema)
    return changed


def apply_tiers_to_ssot(
    *,
    kb_dir: Path,
    out_dir: Path,
    app_out_dir: Path,
) -> int:
    """
    执行阶段 2（--apply）：
      1. 读取并严格校验 tier_map.json；
      2. 无损原子写回双科 SSOT JSON，严格核验总条目数等于 3,863（数分 2,746 + 高代 1,117），知识条目零改动；
      3. 确保 schema.json 含 tier / duplicate_of / hint 可选字段定义；
      4. 自动调用 build_app_data.py 将 tier 与 hint 透传打包至 data_ma.js / data_aa.js。
    """
    tier_map_path = out_dir / "tier_map.json"
    if not tier_map_path.is_file():
        raise FileNotFoundError(
            f"未找到分级映射表：{tier_map_path}。请先运行 --run 并完成人工审阅后再执行 --apply。"
        )

    raw_map = json.loads(tier_map_path.read_text(encoding="utf-8"))
    if not isinstance(raw_map, dict):
        raise ValueError("tier_map.json 根节点必须为 JSON 对象")
    entries_map = raw_map.get("entries") if isinstance(raw_map.get("entries"), dict) else raw_map
    if not isinstance(entries_map, dict) or not entries_map:
        raise ValueError("tier_map.json 中 entries 映射表为空")

    validated_map: dict[str, dict[str, Any]] = {}
    for pid, item in entries_map.items():
        if not isinstance(item, dict):
            raise ValueError(f"tier_map.json 条目 {pid} 格式无效（必须为对象）")
        tier = str(item.get("tier") or "").strip()
        if tier not in VALID_TIER_SET:
            raise ValueError(
                f"tier_map.json 条目 {pid} 的 tier 值非法：{tier!r}（仅允许 {VALID_TIERS}）"
            )
        dup_raw = item.get("duplicate_of")
        if dup_raw is not None and not isinstance(dup_raw, str):
            raise ValueError(f"tier_map.json 条目 {pid} 的 duplicate_of 必须为字符串或 null")
        dup_of = str(dup_raw).strip() if dup_raw else ""
        if dup_of == pid:
            dup_of = ""

        hint_raw = item.get("hint")
        if hint_raw is not None and not isinstance(hint_raw, str):
            raise ValueError(f"tier_map.json 条目 {pid} 的 hint 必须为字符串")
        hint = str(hint_raw or "").strip()

        validated_map[str(pid)] = {
            "tier": tier,
            "duplicate_of": dup_of,
            "hint": hint,
        }

    # 先在内存中完成双科全量读取、完整性校验与转换，全部通过后再执行原子替换
    staged_writes: list[tuple[Path, str, dict[str, int]]] = []
    grand_before = 0
    grand_after = 0

    for code in ("ma", "aa"):
        spec = SUBJECT_SPECS[code]
        subj_name = spec["subject"]
        json_path = kb_dir / spec["rel_json"]
        if not json_path.is_file():
            raise FileNotFoundError(f"未找到 SSOT JSON：{json_path}")

        data = json.loads(json_path.read_text(encoding="utf-8"))
        before_total = 0
        before_knowledge = 0
        before_problem = 0
        unmapped_ids: list[str] = []
        knowledge_snapshots: list[str] = []
        problem_core_snapshots: list[tuple[str, tuple[str, ...]]] = []

        for ch in data.get("chapters") or []:
            for sec in ch.get("sections") or []:
                for entry in sec.get("entries") or []:
                    before_total += 1
                    cat = entry.get("category")
                    if cat == "knowledge":
                        before_knowledge += 1
                        knowledge_snapshots.append(json.dumps(entry, ensure_ascii=False, sort_keys=True))
                    elif cat == "problem":
                        before_problem += 1
                        pid = str(entry["id"])
                        base_keys = tuple(
                            k for k in entry.keys() if k not in ("tier", "duplicate_of", "hint")
                        )
                        problem_core_snapshots.append((pid, base_keys))
                        if pid not in validated_map:
                            unmapped_ids.append(pid)
                    else:
                        raise ValueError(f"发现未知 category={cat!r}（条目 {entry.get('id')}）")

        expected_subj_total = EXPECTED_CANONICAL_COUNTS[subj_name]
        if before_total != expected_subj_total:
            raise ValueError(
                f"{subj_name} 写回前总条目数异常：实际 {before_total}，期望严格等于 {expected_subj_total}"
            )
        if unmapped_ids:
            preview = ", ".join(unmapped_ids[:8])
            raise ValueError(
                f"{subj_name} 尚有 {len(unmapped_ids)} 道题目未在 tier_map.json 中完成分级（示例：{preview}）。"
                f"请先完成全库 --run 审阅后再执行 --apply。"
            )

        # 原地写入可选字段（保持原有字段顺序与全部原始值零变动）
        tier_counter = {"core": 0, "challenge": 0, "archive": 0}
        for ch in data.get("chapters") or []:
            for sec in ch.get("sections") or []:
                for entry in sec.get("entries") or []:
                    if entry.get("category") != "problem":
                        continue
                    pid = str(entry["id"])
                    m = validated_map[pid]
                    entry["tier"] = m["tier"]
                    tier_counter[m["tier"]] += 1

                    if m["duplicate_of"]:
                        entry["duplicate_of"] = m["duplicate_of"]
                    else:
                        entry.pop("duplicate_of", None)

                    if m["hint"]:
                        entry["hint"] = m["hint"]
                    else:
                        entry.pop("hint", None)

        # 序列化并回读做零损校验
        serialized = json.dumps(data, ensure_ascii=False, indent=2) + "\n"
        reparsed = json.loads(serialized)

        after_total = 0
        after_knowledge = 0
        after_problem = 0
        after_knowledge_snapshots: list[str] = []
        after_problem_core_snapshots: list[tuple[str, tuple[str, ...]]] = []

        for ch in reparsed.get("chapters") or []:
            for sec in ch.get("sections") or []:
                for entry in sec.get("entries") or []:
                    after_total += 1
                    if entry.get("category") == "knowledge":
                        after_knowledge += 1
                        after_knowledge_snapshots.append(
                            json.dumps(entry, ensure_ascii=False, sort_keys=True)
                        )
                    elif entry.get("category") == "problem":
                        after_problem += 1
                        base_keys = tuple(
                            k for k in entry.keys() if k not in ("tier", "duplicate_of", "hint")
                        )
                        after_problem_core_snapshots.append((str(entry["id"]), base_keys))

        if (
            after_total != before_total
            or after_knowledge != before_knowledge
            or after_problem != before_problem
        ):
            raise RuntimeError(
                f"{subj_name} 校验失败：写回前后条目数不一致 "
                f"({before_total} -> {after_total})"
            )
        if after_knowledge_snapshots != knowledge_snapshots:
            raise RuntimeError(f"{subj_name} 校验失败：检测到 knowledge 条目发生意外变更")
        if after_problem_core_snapshots != problem_core_snapshots:
            raise RuntimeError(f"{subj_name} 校验失败：检测到 problem 原有字段集合发生变化")

        grand_before += before_total
        grand_after += after_total
        staged_writes.append(
            (
                json_path,
                serialized,
                {
                    "total": after_total,
                    "knowledge": after_knowledge,
                    "problem": after_problem,
                    **tier_counter,
                },
            )
        )

    if grand_before != EXPECTED_CANONICAL_COUNTS["total"] or grand_after != EXPECTED_CANONICAL_COUNTS["total"]:
        raise RuntimeError(
            f"双科总条目数校验未通过：写回前 {grand_before}，写回后 {grand_after}，"
            f"期望严格等于 {EXPECTED_CANONICAL_COUNTS['total']}"
        )

    # 原子替换双科 SSOT JSON
    for target_path, content, info in staged_writes:
        _atomic_write_text(target_path, content)
        print(
            f"[SSOT 已更新] {target_path.name}: 总条目={info['total']} "
            f"(知识={info['knowledge']}, 题目={info['problem']} | "
            f"core={info['core']}, challenge={info['challenge']}, archive={info['archive']})"
        )

    # 同步确保 schema.json 包含可选字段定义
    schema_path = kb_dir / "schema.json"
    if ensure_schema_has_tier_properties(schema_path):
        print(f"[Schema 已同步] {schema_path}")
    elif schema_path.is_file():
        print(f"[Schema 已就绪] {schema_path}（已包含 tier / duplicate_of / hint 定义）")

    # 自动调用 build_app_data.py 重新构建 data_ma.js / data_aa.js
    cmd = [
        sys.executable,
        str(BUILD_APP_DATA_SCRIPT),
        "--kb-dir",
        str(kb_dir),
        "--out-dir",
        str(app_out_dir),
    ]
    print(f"[打包前端数据] 执行：{' '.join(cmd)}")
    proc = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace")
    if proc.stdout:
        print(proc.stdout.rstrip())
    if proc.returncode != 0:
        if proc.stderr:
            print(proc.stderr.rstrip(), file=sys.stderr)
        raise RuntimeError(f"build_app_data.py 执行失败（退出码 {proc.returncode}）")

    print(
        f"\n阶段 2 (--apply) 全部完成：双科总条目严格保持 {grand_after} 条（2,746 + 1,117），"
        f"前端数据包已同步输出至 {app_out_dir}。"
    )
    return 0


def build_arg_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Column math 离线题库去重与三层分级工具（先 --run 审阅，后 --apply 写回）",
    )
    parser.add_argument(
        "--run",
        action="store_true",
        help="执行阶段 1：按小节调用模型分级打标，生成缓存、tier_map.json 与 TIER_REVIEW_REPORT.md",
    )
    parser.add_argument(
        "--apply",
        action="store_true",
        help="执行阶段 2：读取审阅后的 tier_map.json，原子写回 SSOT JSON 并调用 build_app_data.py",
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="仅统计各小节题目数、分批情况与动态 core 配额分配，不调用 API、不修改任何文件",
    )
    parser.add_argument(
        "--subject",
        choices=("all", "ma", "aa"),
        default="all",
        help="目标科目：all（默认，双科）、ma（数学分析）、aa（高等代数）",
    )
    parser.add_argument(
        "--chapter",
        type=int,
        default=None,
        help="可选：仅针对指定章号执行（例如 --subject ma --chapter 2 用于单章试点验证）",
    )
    parser.add_argument(
        "--resume",
        dest="resume",
        action="store_true",
        default=True,
        help="断点续跑（默认开启）：自动跳过 _cache/ 中已完成且校验通过的小节",
    )
    parser.add_argument(
        "--no-resume",
        dest="resume",
        action="store_false",
        help="禁用断点跳过，强制重新请求所选范围内的全部小节",
    )
    parser.add_argument(
        "--delay",
        type=float,
        default=0.5,
        help="每次 API 请求之间的间隔秒数（默认 0.5 秒，失败时指数退避重试最多 3 次）",
    )
    parser.add_argument(
        "--kb-dir",
        type=Path,
        default=DEFAULT_KB_DIR,
        help=argparse.SUPPRESS,
    )
    parser.add_argument(
        "--out-dir",
        type=Path,
        default=DEFAULT_OUT_DIR,
        help=argparse.SUPPRESS,
    )
    parser.add_argument(
        "--config",
        type=Path,
        default=DEFAULT_CONFIG_PATH,
        help=argparse.SUPPRESS,
    )
    parser.add_argument(
        "--app-out-dir",
        type=Path,
        default=DEFAULT_APP_OUT_DIR,
        help=argparse.SUPPRESS,
    )
    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_arg_parser()
    args = parser.parse_args(argv)

    if args.delay < 0:
        parser.error("--delay 不能为负数。")

    if args.run and args.apply:
        parser.error("请遵循两阶段工作流：先执行 --run 审阅产物，确认无误后再单独执行 --apply。")

    if args.apply and args.dry_run:
        parser.error("--apply 与 --dry-run 不能同时使用。")

    if not (args.run or args.apply or args.dry_run):
        parser.print_help()
        return 0

    kb_dir = args.kb_dir.resolve()
    out_dir = args.out_dir.resolve()
    config_path = args.config.resolve()
    app_out_dir = args.app_out_dir.resolve()

    if args.apply:
        return apply_tiers_to_ssot(
            kb_dir=kb_dir,
            out_dir=out_dir,
            app_out_dir=app_out_dir,
        )

    all_plans: dict[str, list[dict[str, Any]]] = {}
    for code in ("ma", "aa"):
        _, secs = load_subject_sections(kb_dir, code)
        all_plans[code] = secs

    selected_codes = ["ma", "aa"] if args.subject == "all" else [args.subject]

    if args.dry_run:
        return run_dry_run(all_plans, selected_codes, args.chapter)

    return run_curation(
        all_plans,
        selected_codes=selected_codes,
        chapter_filter=args.chapter,
        resume=args.resume,
        delay=args.delay,
        out_dir=out_dir,
        config_path=config_path,
    )


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except Exception as exc:
        print(f"错误：{exc}", file=sys.stderr)
        raise SystemExit(1)
