# -*- coding: utf-8 -*-
"""
build_app_data.py — 轻量确定性打包脚本（v5.0 SSOT）

直接读取单一数据源 `fused_knowledge_base/` 下的规范化 JSON（schema v2.0.0），
注入跨书统一知识框架专题 (`knowledge_framework.py`) 后压缩打包为离线前端数据包：
  - fused_math_app/data_ma.js  (window.__FUSED_MA_GZ_B64__)
  - fused_math_app/data_aa.js  (window.__FUSED_AA_GZ_B64__)

支持直接双击 index.html (file:// 协议，零后端依赖) 秒开运行。
"""

from __future__ import annotations

import argparse
import base64
import gzip
import json
import sys
from collections import Counter
from pathlib import Path
from typing import Any

APP_DIR = Path(__file__).resolve().parent
if str(APP_DIR) not in sys.path:
    sys.path.insert(0, str(APP_DIR))

from knowledge_framework import enrich_entries_with_framework, get_subject_kp_index

ROOT = APP_DIR.parent
KB_DIR = ROOT / "fused_knowledge_base"
OUT_DIR = APP_DIR
VALID_PROBLEM_TIERS = {"core", "challenge", "archive"}
VALID_DIFF_LEVELS = {"L1", "L2", "L3", "L4", "L5"}
VALID_ROLES = {"mother", "variant"}


def load_canonical_subject(json_path: Path) -> tuple[dict[str, Any], list[dict[str, Any]], list[dict[str, Any]], dict[str, str]]:
    """读取 SSOT 规范化知识库 JSON，返回 (raw, chapters_meta, entries, id_redirects)。"""
    raw = json.loads(json_path.read_text(encoding="utf-8"))
    chapters_meta: list[dict[str, Any]] = []
    entries: list[dict[str, Any]] = []

    for ch in raw["chapters"]:
        sec_metas: list[dict[str, Any]] = []
        ch_k = 0
        ch_p = 0
        for sec in ch["sections"]:
            sec_entries = list(sec.get("entries") or [])
            for e in sec_entries:
                item = dict(e)
                # 显式校验并透传题库三层分级可选字段（tier / duplicate_of / hint）
                if item.get("category") == "problem":
                    tier_val = item.get("tier")
                    if isinstance(tier_val, str) and tier_val in VALID_PROBLEM_TIERS:
                        item["tier"] = tier_val
                    elif "tier" in item:
                        item.pop("tier", None)

                    dup_val = item.get("duplicate_of")
                    if isinstance(dup_val, str) and dup_val.strip():
                        item["duplicate_of"] = dup_val.strip()
                    elif "duplicate_of" in item:
                        item.pop("duplicate_of", None)

                    hint_val = item.get("hint")
                    if isinstance(hint_val, str) and hint_val.strip():
                        item["hint"] = hint_val.strip()
                    elif "hint" in item:
                        item.pop("hint", None)

                    rel_ids = item.get("related_ids")
                    if isinstance(rel_ids, list):
                        clean_rel = []
                        for rid in rel_ids:
                            rs = str(rid or "").strip()
                            if rs and rs != item.get("id") and rs not in clean_rel:
                                clean_rel.append(rs)
                        if clean_rel:
                            item["related_ids"] = clean_rel
                        else:
                            item.pop("related_ids", None)
                    elif "related_ids" in item:
                        item.pop("related_ids", None)

                    rel_kids = item.get("related_knowledge_ids")
                    if isinstance(rel_kids, list):
                        clean_kids = []
                        for kid in rel_kids:
                            ks = str(kid or "").strip()
                            if ks and ks not in clean_kids:
                                clean_kids.append(ks)
                        if clean_kids:
                            item["related_knowledge_ids"] = clean_kids
                        else:
                            item.pop("related_knowledge_ids", None)
                    elif "related_knowledge_ids" in item:
                        item.pop("related_knowledge_ids", None)

                    # 透传 SSOT v3.0.0 细粒度考点、融合与 L1-L5 难度字段
                    dl = item.get("difficulty_level")
                    if isinstance(dl, str) and dl in VALID_DIFF_LEVELS:
                        item["difficulty_level"] = dl
                    elif "difficulty_level" in item:
                        item.pop("difficulty_level", None)

                    rl = item.get("role")
                    if isinstance(rl, str) and rl in VALID_ROLES:
                        item["role"] = rl
                    elif "role" in item:
                        item.pop("role", None)

                    cid = item.get("canonical_id")
                    if isinstance(cid, str) and cid.strip():
                        item["canonical_id"] = cid.strip()
                    elif "canonical_id" in item:
                        item.pop("canonical_id", None)
                entries.append(item)
            sk = sum(1 for e in sec_entries if e.get("category") == "knowledge")
            sp = sum(1 for e in sec_entries if e.get("category") == "problem")
            ch_k += sk
            ch_p += sp
            sec_metas.append({
                "id": sec["id"],
                "title": sec["title"],
                "book_pages": sec.get("book_pages", ""),
                "pdf_pages": sec.get("pdf_pages", ""),
                "xie_cheng_refs": sec.get("xie_cheng_refs", []),
                "count": sk + sp,
            })

        chapters_meta.append({
            "slug": ch["slug"],
            "number": ch["number"],
            "title": ch["title"],
            "volume": ch.get("volume", ""),
            "volGroup": ch.get("volGroup", ""),
            "book_pages": ch.get("book_pages", ""),
            "pdf_pages": ch.get("pdf_pages", ""),
            "pdf_file": ch.get("pdf_file", ""),
            "summary": ch.get("summary", ""),
            "cross_refs": ch.get("cross_refs", []),
            "sections": sec_metas,
            "knowledgeCount": ch_k,
            "problemCount": ch_p,
            "totalCount": ch_k + ch_p,
        })

    for idx, e in enumerate(entries, 1):
        e["order"] = idx

    valid_ids = {e["id"] for e in entries}
    valid_k_ids = {e["id"] for e in entries if e.get("category") == "knowledge"}

    for item in entries:
        eid = item["id"]
        # 校验 Math 2.0 原子依赖图谱字段 (uses_ids / equiv_ids / refutes)
        for edge_field in ("uses_ids", "equiv_ids"):
            raw_list = item.get(edge_field)
            if isinstance(raw_list, list):
                cleaned_edges: list[str] = []
                for tid in raw_list:
                    ts = str(tid or "").strip()
                    if ts and ts != eid and ts in valid_k_ids and ts not in cleaned_edges:
                        cleaned_edges.append(ts)
                if cleaned_edges:
                    item[edge_field] = cleaned_edges
                else:
                    item.pop(edge_field, None)
            elif edge_field in item:
                item.pop(edge_field, None)

        raw_refutes = item.get("refutes")
        if isinstance(raw_refutes, list):
            cleaned_refutes: list[dict[str, str]] = []
            seen_rt: set[str] = set()
            for r in raw_refutes:
                if not isinstance(r, dict):
                    continue
                tid = str(r.get("target_id") or "").strip()
                cond = str(r.get("condition") or "").strip()
                if tid and cond and tid != eid and tid in valid_k_ids and tid not in seen_rt:
                    seen_rt.add(tid)
                    cleaned_refutes.append({"target_id": tid, "condition": cond})
            if cleaned_refutes:
                item["refutes"] = cleaned_refutes
            else:
                item.pop("refutes", None)
        elif "refutes" in item:
            item.pop("refutes", None)

        # 校验 Math 2.0 陈述与多证法解耦字段 (proof_preamble / proofs[])
        raw_proofs = item.get("proofs")
        if isinstance(raw_proofs, list) and len(raw_proofs) >= 2:
            cleaned_proofs: list[dict[str, Any]] = []
            for p_idx, p in enumerate(raw_proofs, 1):
                if not isinstance(p, dict):
                    continue
                lbl = str(p.get("label") or f"证法{p_idx}").strip()
                cnt = str(p.get("content") or "").strip()
                if not cnt:
                    continue
                p_obj: dict[str, Any] = {
                    "id": str(p.get("id") or f"p{p_idx}").strip(),
                    "label": lbl,
                    "content": cnt,
                }
                p_uses = [
                    str(u).strip()
                    for u in (p.get("uses_ids") or [])
                    if str(u or "").strip() in valid_k_ids
                ]
                if p_uses:
                    p_obj["uses_ids"] = list(dict.fromkeys(p_uses))
                cleaned_proofs.append(p_obj)
            if len(cleaned_proofs) >= 2:
                item["proofs"] = cleaned_proofs
                pre = str(item.get("proof_preamble") or "").strip()
                if pre:
                    item["proof_preamble"] = pre
                else:
                    item.pop("proof_preamble", None)
            else:
                item.pop("proofs", None)
                item.pop("proof_preamble", None)
        else:
            item.pop("proofs", None)
            item.pop("proof_preamble", None)

        # 校验 Math 3.0 跨书符号提示 ID
        raw_nids = item.get("notation_ids")
        if isinstance(raw_nids, list):
            clean_nids = [str(nid).strip() for nid in raw_nids if str(nid or "").strip()]
            if clean_nids:
                item["notation_ids"] = list(dict.fromkeys(clean_nids))
            else:
                item.pop("notation_ids", None)
        elif "notation_ids" in item:
            item.pop("notation_ids", None)

        if item.get("category") == "problem" and item.get("related_knowledge_ids"):
            valid_rk = [k for k in item["related_knowledge_ids"] if k in valid_ids]
            if valid_rk:
                item["related_knowledge_ids"] = valid_rk
            else:
                item.pop("related_knowledge_ids", None)

    id_redirects = dict(raw.get("idRedirects") or {})
    return raw, chapters_meta, entries, id_redirects


def pack_subject(json_path: Path, out_js_path: Path, global_var: str) -> dict[str, Any]:
    raw, chapters_meta, entries, id_redirects = load_canonical_subject(json_path)
    subject = raw["subject"]

    # 注入跨书统一知识框架专题、三级考点树、去书本化标题与因果链顺序
    topics_meta = enrich_entries_with_framework(subject, entries)
    kp_map, method_tags = get_subject_kp_index(subject)

    reg_path = json_path.parent.parent / "spec_v3" / "notation_registry.json"
    notation_registry = json.loads(reg_path.read_text(encoding="utf-8")) if reg_path.is_file() else {}

    payload = {
        "schema_version": "5.2.0",
        "subject": subject,
        "title": raw.get("title", ""),
        "main_textbook": raw.get("main_textbook", ""),
        "stats": raw.get("stats", {}),
        "chapters": chapters_meta,
        "topics": topics_meta,
        "kps": list(kp_map.values()),
        "methodTags": method_tags,
        "notationRegistry": notation_registry,
        "entries": entries,
        "idRedirects": id_redirects,
    }

    raw_bytes = json.dumps(payload, ensure_ascii=False, separators=(",", ":")).encode("utf-8")
    gz_bytes = gzip.compress(raw_bytes, compresslevel=9)
    b64_str = base64.b64encode(gz_bytes).decode("ascii")

    js_content = (
        f"// Auto-generated by build_app_data.py from SSOT {json_path.name} (schema v{payload['schema_version']})\n"
        f"// Entries: {len(entries)} | Redirects: {len(id_redirects)} | Raw JSON: {len(raw_bytes):,} B | Gzip: {len(gz_bytes):,} B\n"
        f'window.{global_var} = "{b64_str}";\n'
    )
    out_js_path.write_text(js_content, encoding="utf-8")

    type_dist = Counter(e["type"] for e in entries)
    tier_dist = Counter(
        e["tier"] for e in entries if e.get("category") == "problem" and e.get("tier") in VALID_PROBLEM_TIERS
    )
    return {
        "subject": subject,
        "chapters": len(chapters_meta),
        "sections": sum(len(c["sections"]) for c in chapters_meta),
        "entries": len(entries),
        "redirects": len(id_redirects),
        "types": dict(type_dist.most_common()),
        "tiers": dict(tier_dist),
        "hints": sum(1 for e in entries if e.get("category") == "problem" and e.get("hint")),
        "related_links": sum(1 for e in entries if e.get("category") == "problem" and e.get("related_ids")),
        "knowledge_links": sum(1 for e in entries if e.get("category") == "problem" and e.get("related_knowledge_ids")),
        "uses_edges": sum(len(e.get("uses_ids") or []) for e in entries if e.get("category") == "knowledge"),
        "refutes_edges": sum(len(e.get("refutes") or []) for e in entries if e.get("category") == "knowledge"),
        "multi_proofs": sum(1 for e in entries if e.get("proofs")),
        "raw_kb": round(len(raw_bytes) / 1024, 1),
        "gz_kb": round(len(gz_bytes) / 1024, 1),
        "js_kb": round(len(js_content.encode("utf-8")) / 1024, 1),
    }


def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(description="从 SSOT 知识库构建离线前端数据包 data_ma.js / data_aa.js")
    parser.add_argument("--kb-dir", type=Path, default=KB_DIR, help="SSOT 知识库目录路径")
    parser.add_argument("--out-dir", type=Path, default=OUT_DIR, help="前端 JS 数据包输出目录路径")
    args = parser.parse_args(argv)

    kb_dir = args.kb_dir.resolve()
    out_dir = args.out_dir.resolve()
    out_dir.mkdir(parents=True, exist_ok=True)

    ma_info = pack_subject(
        kb_dir / "math_analysis" / "fused_math_analysis.json",
        out_dir / "data_ma.js",
        "__FUSED_MA_GZ_B64__",
    )
    aa_info = pack_subject(
        kb_dir / "advanced_algebra" / "fused_advanced_algebra.json",
        out_dir / "data_aa.js",
        "__FUSED_AA_GZ_B64__",
    )
    print("PACK SUCCESS (SSOT v5.0):")
    for info in (ma_info, aa_info):
        print(
            f"  [{info['subject']}] {info['chapters']} chapters, {info['sections']} sections, "
            f"{info['entries']} entries (redirects={info['redirects']}) | "
            f"raw {info['raw_kb']} KB -> gz {info['gz_kb']} KB -> js {info['js_kb']} KB"
        )
        print(f"    types: {info['types']}")
        if info["tiers"]:
            print(f"    tiers: {info['tiers']} (hints={info['hints']})")
        print(
            f"    math2_graph: uses_edges={info['uses_edges']}, refutes_edges={info['refutes_edges']}, "
            f"prob_knowledge_links={info['knowledge_links']}, multi_proofs={info['multi_proofs']}"
        )


if __name__ == "__main__":
    main()
