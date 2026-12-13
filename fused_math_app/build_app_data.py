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

from knowledge_framework import enrich_entries_with_framework

ROOT = APP_DIR.parent
KB_DIR = ROOT / "fused_knowledge_base"
OUT_DIR = APP_DIR
VALID_PROBLEM_TIERS = {"core", "challenge", "archive"}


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

    id_redirects = dict(raw.get("idRedirects") or {})
    return raw, chapters_meta, entries, id_redirects


def pack_subject(json_path: Path, out_js_path: Path, global_var: str) -> dict[str, Any]:
    raw, chapters_meta, entries, id_redirects = load_canonical_subject(json_path)
    subject = raw["subject"]

    # 注入跨书统一知识框架专题、去书本化标题与因果链顺序
    topics_meta = enrich_entries_with_framework(subject, entries)

    payload = {
        "schema_version": "5.0.0",
        "subject": subject,
        "title": raw.get("title", ""),
        "main_textbook": raw.get("main_textbook", ""),
        "stats": raw.get("stats", {}),
        "chapters": chapters_meta,
        "topics": topics_meta,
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


if __name__ == "__main__":
    main()
