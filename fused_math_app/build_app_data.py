# -*- coding: utf-8 -*-
"""
build_app_data.py — 将 fused_knowledge_base (v1.2.0) 打包为双科离线前端数据包
输出:
  - fused_math_app/data_ma.js  (window.__FUSED_MA_GZ_B64__)
  - fused_math_app/data_aa.js  (window.__FUSED_AA_GZ_B64__)
支持直接双击 index.html (file:// 协议，零后端依赖) 秒开运行。
"""

import base64
import gzip
import json
from collections import Counter
from pathlib import Path

from dedup_and_merge import (
    classify_type_group_v4,
    normalize_subject_entries,
    write_optimization_manifest,
)
from knowledge_framework import enrich_entries_with_framework

ROOT = Path(__file__).resolve().parent.parent
KB_DIR = ROOT / "fused_knowledge_base"
OUT_DIR = Path(__file__).resolve().parent
MANIFEST_PATH = ROOT / "study_derivatives" / "去重与结构优化清单.md"


def classify_sources(subject: str, bucket: str, raw_source: str) -> tuple[list[str], str]:
    """返回 (sourceGroups 列表, 卡片显示的精简来源标签)"""
    s = (raw_source or "").strip()
    if bucket == "core":
        if subject == "math_analysis":
            return ["core"], "华师大第5版主线"
        return ["core"], "王高代第5版主线"

    if bucket == "fusion":
        label = f"多书深化 · {s}" if s else "多书深化注记"
        groups = ["fusion"]
        if "谢惠民" in s:
            groups.append("xie")
        if "程艺" in s:
            groups.append("cheng")
        if "李扬" in s:
            groups.append("liyang")
        if "王高代" in s or "王萼芳" in s:
            groups.append("wang")
        return groups, label

    if bucket in ("ly_k", "ly_p"):
        return ["liyang"], "李扬强化讲义"

    # supplement_knowledge / supplement_problems
    groups = []
    if "谢惠民" in s:
        groups.append("xie")
    if "程艺" in s:
        groups.append("cheng")
    if "王萼芳" in s or "王高代" in s:
        groups.append("wang")
    if "李扬" in s:
        groups.append("liyang")
    if not groups:
        groups = ["wang" if subject == "advanced_algebra" else "xie"]

    # 精简可读标签
    if "谢惠民" in s and "程艺" in s:
        label = "谢惠民 & 程艺"
    elif "谢惠民" in s:
        if "上册" in s or "上" in s:
            label = "谢惠民 · 上册"
        elif "下册" in s or "下" in s:
            label = "谢惠民 · 下册"
        else:
            label = "谢惠民讲义"
    elif "程艺" in s:
        if "第一册" in s:
            label = "程艺 · 第一册"
        elif "第二册" in s:
            label = "程艺 · 第二册"
        elif "第三册" in s:
            label = "程艺 · 第三册"
        else:
            label = "程艺讲义"
    elif "王萼芳" in s or "王高代" in s:
        label = "王高代第5版原书"
    else:
        label = s or "补充资料"

    return groups, label


def classify_type_group(category: str, raw_type: str, bucket: str, title: str = "") -> str:
    """归一化侧边栏类型过滤器分组（v4.0：拆分 定理 / 命题 / 推论/引理）"""
    return classify_type_group_v4(category, raw_type, bucket, title)


def get_vol_group(subject: str, ch_num: int, ch_vol: str) -> str:
    if subject == "math_analysis":
        if ch_vol == "下册":
            return "下册"
        return "上册"  # 上册 + 上册附录 归入上册
    # advanced_algebra
    if 1 <= ch_num <= 5:
        return "第1–5章"
    return "第6–10章及附录"


def pack_subject(json_path: Path, out_js_path: Path, global_var: str) -> dict:
    raw = json.loads(json_path.read_text(encoding="utf-8"))
    subject = raw["subject"]
    prefix = "MA" if subject == "math_analysis" else "AA"

    chapters_meta = []
    entries = []
    seen_ids = set()
    order_counter = 0

    def register_entry(entry: dict):
        nonlocal order_counter
        eid = entry["id"]
        if eid in seen_ids:
            idx = 2
            while f"{eid}-{idx}" in seen_ids:
                idx += 1
            eid = f"{eid}-{idx}"
            entry["id"] = eid
        seen_ids.add(eid)
        order_counter += 1
        entry["order"] = order_counter
        entries.append(entry)

    for ch in raw["chapters"]:
        ch_num = ch["number"]
        ch_slug = ch["slug"]
        ch_title = ch["title"]
        ch_vol = ch["volume"]
        vol_group = get_vol_group(subject, ch_num, ch_vol)

        sec_metas = []
        ch_total = 0
        ch_k = 0
        ch_p = 0

        for sec in ch["sections"]:
            sec_id = sec["id"]
            sec_title = sec["title"]
            sec_book_pages = sec.get("book_pages", "")
            sec_pdf_pages = sec.get("pdf_pages", "")
            sec_refs = sec.get("xie_cheng_refs", [])
            sec_count = 0

            # 1. 主线核心定理
            for idx, item in enumerate(sec.get("core_theorems", []), 1):
                src_groups, src_label = classify_sources(subject, "core", "")
                raw_type = item.get("type") or "定理"
                code = item.get("code") or ""
                title = item.get("title") or code or "主线核心条目"
                display_title = f"{code} · {title}" if code and code not in title else title
                origin_parts = [p for p in [f"书 p.{sec_book_pages}" if sec_book_pages else "", f"PDF p.{sec_pdf_pages}" if sec_pdf_pages else ""] if p]
                register_entry({
                    "id": f"{prefix}-CORE-{sec_id}-{idx:02d}",
                    "subject": subject,
                    "category": "knowledge",
                    "bucket": "core",
                    "sourceGroups": src_groups,
                    "sourceLabel": src_label,
                    "code": code,
                    "type": raw_type,
                    "typeGroup": classify_type_group("knowledge", raw_type, "core"),
                    "title": display_title,
                    "primary": item.get("statement", ""),
                    "secondary": item.get("proof_outline", ""),
                    "difficulty": "",
                    "origin": " / ".join(origin_parts),
                    "tags": ["主线核心", raw_type],
                    "chapterSlug": ch_slug,
                    "chapterNumber": ch_num,
                    "chapterTitle": ch_title,
                    "volGroup": vol_group,
                    "sectionId": sec_id,
                    "sectionTitle": sec_title,
                })
                sec_count += 1
                ch_k += 1

            # 2. 多书深化注记
            for idx, item in enumerate(sec.get("fusion_notes", []), 1):
                raw_src = item.get("source", "")
                src_groups, src_label = classify_sources(subject, "fusion", raw_src)
                topic = item.get("topic") or "多书融合深化注记"
                register_entry({
                    "id": f"{prefix}-FUSION-{sec_id}-{idx:02d}",
                    "subject": subject,
                    "category": "knowledge",
                    "bucket": "fusion",
                    "sourceGroups": src_groups,
                    "sourceLabel": src_label,
                    "code": "",
                    "type": "深化注记",
                    "typeGroup": "深化/注记",
                    "title": topic,
                    "primary": item.get("content", ""),
                    "secondary": "",
                    "difficulty": "",
                    "origin": raw_src,
                    "tags": ["多书深化", "思想贯通"],
                    "chapterSlug": ch_slug,
                    "chapterNumber": ch_num,
                    "chapterTitle": ch_title,
                    "volGroup": vol_group,
                    "sectionId": sec_id,
                    "sectionTitle": sec_title,
                })
                sec_count += 1
                ch_k += 1

            # 3. 谢/程/王 原书补充知识
            for idx, item in enumerate(sec.get("supplement_knowledge", []), 1):
                raw_src = item.get("source", "")
                src_groups, src_label = classify_sources(subject, "supp_k", raw_src)
                raw_type = item.get("type") or "命题"
                code = item.get("code") or ""
                title = item.get("title") or code
                display_title = f"{code} · {title}" if code and code not in title else title
                register_entry({
                    "id": item.get("id") or f"{prefix}-SUPPK-{sec_id}-{idx:02d}",
                    "subject": subject,
                    "category": "knowledge",
                    "bucket": "supp_k",
                    "sourceGroups": src_groups,
                    "sourceLabel": src_label,
                    "code": code,
                    "type": raw_type,
                    "typeGroup": classify_type_group("knowledge", raw_type, "supp_k"),
                    "title": display_title,
                    "primary": item.get("statement", ""),
                    "secondary": item.get("proof", ""),
                    "difficulty": "",
                    "origin": item.get("origin", ""),
                    "tags": item.get("tags") or [],
                    "chapterSlug": ch_slug,
                    "chapterNumber": ch_num,
                    "chapterTitle": ch_title,
                    "volGroup": vol_group,
                    "sectionId": sec_id,
                    "sectionTitle": sec_title,
                })
                sec_count += 1
                ch_k += 1

            # 4. 李扬强化知识
            for idx, item in enumerate(sec.get("liyang_knowledge", []), 1):
                raw_src = item.get("source", "李扬强化讲义")
                src_groups, src_label = classify_sources(subject, "ly_k", raw_src)
                raw_type = item.get("type") or "定理"
                code = item.get("code") or ""
                title = item.get("title") or code
                register_entry({
                    "id": item.get("id") or f"{prefix}-LYK-{sec_id}-{idx:02d}",
                    "subject": subject,
                    "category": "knowledge",
                    "bucket": "ly_k",
                    "sourceGroups": src_groups,
                    "sourceLabel": src_label,
                    "code": code,
                    "type": raw_type,
                    "typeGroup": classify_type_group("knowledge", raw_type, "ly_k"),
                    "title": title,
                    "primary": item.get("statement", ""),
                    "secondary": item.get("proof", ""),
                    "difficulty": "",
                    "origin": item.get("origin", ""),
                    "tags": item.get("tags") or [],
                    "chapterSlug": ch_slug,
                    "chapterNumber": ch_num,
                    "chapterTitle": ch_title,
                    "volGroup": vol_group,
                    "sectionId": sec_id,
                    "sectionTitle": sec_title,
                })
                sec_count += 1
                ch_k += 1

            # 5. 谢/程/王 原书习题与补充题
            for idx, item in enumerate(sec.get("supplement_problems", []), 1):
                raw_src = item.get("source", "")
                src_groups, src_label = classify_sources(subject, "supp_p", raw_src)
                raw_type = item.get("type") or "习题"
                code = item.get("code") or ""
                title = item.get("title") or code
                display_title = f"{code} · {title}" if code and code not in title else title
                register_entry({
                    "id": item.get("id") or f"{prefix}-SUPPP-{sec_id}-{idx:02d}",
                    "subject": subject,
                    "category": "problem",
                    "bucket": "supp_p",
                    "sourceGroups": src_groups,
                    "sourceLabel": src_label,
                    "code": code,
                    "type": raw_type,
                    "typeGroup": classify_type_group("problem", raw_type, "supp_p"),
                    "title": display_title,
                    "primary": item.get("question", ""),
                    "secondary": item.get("solution", ""),
                    "difficulty": item.get("difficulty") or "强化",
                    "origin": item.get("origin", ""),
                    "tags": item.get("tags") or [],
                    "chapterSlug": ch_slug,
                    "chapterNumber": ch_num,
                    "chapterTitle": ch_title,
                    "volGroup": vol_group,
                    "sectionId": sec_id,
                    "sectionTitle": sec_title,
                })
                sec_count += 1
                ch_p += 1

            # 6. 李扬强化例题
            for idx, item in enumerate(sec.get("liyang_problems", []), 1):
                raw_src = item.get("source", "李扬强化讲义")
                src_groups, src_label = classify_sources(subject, "ly_p", raw_src)
                raw_type = item.get("type") or "例题"
                code = item.get("code") or ""
                title = item.get("title") or code
                register_entry({
                    "id": item.get("id") or f"{prefix}-LYP-{sec_id}-{idx:02d}",
                    "subject": subject,
                    "category": "problem",
                    "bucket": "ly_p",
                    "sourceGroups": src_groups,
                    "sourceLabel": src_label,
                    "code": code,
                    "type": raw_type,
                    "typeGroup": classify_type_group("problem", raw_type, "ly_p"),
                    "title": title,
                    "primary": item.get("question", ""),
                    "secondary": item.get("solution", ""),
                    "difficulty": item.get("difficulty") or "强化",
                    "origin": item.get("origin", ""),
                    "tags": item.get("tags") or [],
                    "chapterSlug": ch_slug,
                    "chapterNumber": ch_num,
                    "chapterTitle": ch_title,
                    "volGroup": vol_group,
                    "sectionId": sec_id,
                    "sectionTitle": sec_title,
                })
                sec_count += 1
                ch_p += 1

            ch_total += sec_count
            sec_metas.append({
                "id": sec_id,
                "title": sec_title,
                "book_pages": sec_book_pages,
                "pdf_pages": sec_pdf_pages,
                "xie_cheng_refs": sec_refs,
                "count": sec_count,
            })

        chapters_meta.append({
            "slug": ch_slug,
            "number": ch_num,
            "title": ch_title,
            "volume": ch_vol,
            "volGroup": vol_group,
            "book_pages": ch.get("book_pages", ""),
            "pdf_pages": ch.get("pdf_pages", ""),
            "pdf_file": ch.get("pdf_file", ""),
            "summary": ch.get("summary", ""),
            "cross_refs": ch.get("cross_refs", []),
            "sections": sec_metas,
            "knowledgeCount": ch_k,
            "problemCount": ch_p,
            "totalCount": ch_total,
        })

    # 执行 v4.0 规范化去重、推论归拢与单题拆分
    entries, id_redirects, opt_report = normalize_subject_entries(subject, entries)

    # 注入跨书统一知识框架专题、去书本化标题与因果链顺序
    topics_meta = enrich_entries_with_framework(subject, entries)

    # 基于规范化后的最终条目重新精确回填每章每节的计数
    sec_counts = Counter((e["chapterSlug"], e["sectionId"]) for e in entries)
    ch_k_counts = Counter(e["chapterSlug"] for e in entries if e["category"] == "knowledge")
    ch_p_counts = Counter(e["chapterSlug"] for e in entries if e["category"] == "problem")
    for ch_meta in chapters_meta:
        slug = ch_meta["slug"]
        for sm in ch_meta["sections"]:
            sm["count"] = sec_counts[(slug, sm["id"])]
        ch_meta["knowledgeCount"] = ch_k_counts[slug]
        ch_meta["problemCount"] = ch_p_counts[slug]
        ch_meta["totalCount"] = ch_k_counts[slug] + ch_p_counts[slug]

    payload = {
        "schema_version": "4.1.0",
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
        f"// Auto-generated by build_app_data.py from {json_path.name} (schema v{payload['schema_version']})\n"
        f"// Entries: {len(entries)} | Redirects: {len(id_redirects)} | Raw JSON: {len(raw_bytes):,} B | Gzip: {len(gz_bytes):,} B\n"
        f'window.{global_var} = "{b64_str}";\n'
    )
    out_js_path.write_text(js_content, encoding="utf-8")

    return {
        "subject": subject,
        "chapters": len(chapters_meta),
        "sections": sum(len(c["sections"]) for c in chapters_meta),
        "entries": len(entries),
        "redirects": len(id_redirects),
        "raw_kb": round(len(raw_bytes) / 1024, 1),
        "gz_kb": round(len(gz_bytes) / 1024, 1),
        "js_kb": round(len(js_content.encode("utf-8")) / 1024, 1),
        "report": opt_report,
    }


def main():
    ma_info = pack_subject(
        KB_DIR / "math_analysis" / "fused_math_analysis.json",
        OUT_DIR / "data_ma.js",
        "__FUSED_MA_GZ_B64__",
    )
    aa_info = pack_subject(
        KB_DIR / "advanced_algebra" / "fused_advanced_algebra.json",
        OUT_DIR / "data_aa.js",
        "__FUSED_AA_GZ_B64__",
    )
    write_optimization_manifest([ma_info["report"], aa_info["report"]], MANIFEST_PATH)
    print("PACK SUCCESS:")
    for info in (ma_info, aa_info):
        r = info["report"]
        print(
            f"  [{info['subject']}] {info['chapters']} chapters, {info['sections']} sections, "
            f"{info['entries']} entries (split {r['split_groups']}->{r['split_into_cards']}, "
            f"thm_merges={len(r['theorem_merges'])}, cor_folds={len(r['corollary_folds'])}, "
            f"prob_merges={len(r['problem_merges'])}, redirects={info['redirects']}) | "
            f"raw {info['raw_kb']} KB -> gz {info['gz_kb']} KB -> js {info['js_kb']} KB"
        )
    print(f"MANIFEST WRITTEN: {MANIFEST_PATH}")


if __name__ == "__main__":
    main()
