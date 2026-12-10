# -*- coding: utf-8 -*-
"""
sync_kb_markdown.py — 从 SSOT JSON（schema v2.0.0）确定性同步重建双科 35 篇 Markdown 与 INDEX.md

零第三方依赖（仅用 Python 标准库）。每当 fused_math_analysis.json 或 fused_advanced_algebra.json
更新后执行本脚本，确保 Markdown 文本、tier 分层标牌、破题提示与 SSOT JSON 100% 一致。
"""

from __future__ import annotations

from collections import Counter
import json
from pathlib import Path
from typing import Any
import urllib.parse

REPO_ROOT = Path(__file__).resolve().parent.parent.parent
KB_DIR = REPO_ROOT / "fused_knowledge_base"

TIER_LABELS = {
    "core": "精刷母题",
    "challenge": "进阶拔高",
    "archive": "同构备查",
}

TYPE_ORDER = ("定义", "定理", "命题", "推论", "引理", "反例", "例题", "习题")


def _format_type_breakdown(entries: list[dict[str, Any]], category: str) -> str:
    cnt = Counter(e.get("type", "") for e in entries if e.get("category") == category)
    parts = [f"{tp} {cnt[tp]}" for tp in TYPE_ORDER if cnt.get(tp)]
    return " / ".join(parts)


def _render_entry_md(e: dict[str, Any]) -> list[str]:
    lines: list[str] = []
    meta_bits = [f"`{e['id']}`", str(e.get("type") or "")]
    if e.get("category") == "problem":
        tier = e.get("tier")
        if tier in TIER_LABELS:
            meta_bits.append(TIER_LABELS[tier])
        if e.get("difficulty"):
            meta_bits.append(str(e["difficulty"]))
    if e.get("sourceLabel"):
        meta_bits.append(str(e["sourceLabel"]))

    lines.append(f"#### {e['title']}（{' · '.join(b for b in meta_bits if b)}）")
    origin = str(e.get("origin") or "").strip()
    dup_of = str(e.get("duplicate_of") or "").strip()
    if origin and dup_of:
        lines.append(f"*出处：{origin} ｜ 同源精刷母题：`{dup_of}`*")
    elif origin:
        lines.append(f"*出处：{origin}*")
    elif dup_of:
        lines.append(f"*同源精刷母题：`{dup_of}`*")
    lines.append("")

    pri = str(e.get("primary") or "").strip()
    if pri:
        lines.append(pri)
        lines.append("")

    hint = str(e.get("hint") or "").strip()
    if e.get("category") == "problem" and hint:
        lines.append("<details>")
        lines.append("<summary>展开破题提示</summary>")
        lines.append("")
        lines.append(hint)
        lines.append("")
        lines.append("</details>")
        lines.append("")

    sec = str(e.get("secondary") or "").strip()
    if sec:
        summary_lbl = "展开解答" if e.get("category") == "problem" else "展开证明 / 推导"
        lines.append("<details>")
        lines.append(f"<summary>{summary_lbl}</summary>")
        lines.append("")
        lines.append(sec)
        lines.append("")
        lines.append("</details>")
        lines.append("")

    return lines


def render_chapter_md(raw: dict[str, Any], ch: dict[str, Any]) -> str:
    sections = ch.get("sections") or []
    all_entries = [e for s in sections for e in (s.get("entries") or [])]
    k_cnt = sum(1 for e in all_entries if e.get("category") == "knowledge")
    p_cnt = sum(1 for e in all_entries if e.get("category") == "problem")
    tot = k_cnt + p_cnt
    k_bd = _format_type_breakdown(all_entries, "knowledge")
    p_bd = _format_type_breakdown(all_entries, "problem")

    lines: list[str] = [
        "---",
        f"subject: {raw['subject']}",
        f"schema_version: {raw.get('schema_version', '2.0.0')}",
        f"chapter_number: {ch['number']}",
        f"title: {json.dumps(ch['title'], ensure_ascii=False)}",
        f"main_textbook: {json.dumps(raw.get('main_textbook', ''), ensure_ascii=False)}",
        f"book_pages: {json.dumps(ch.get('book_pages', ''), ensure_ascii=False)}",
        f"pdf_pages: {json.dumps(ch.get('pdf_pages', ''), ensure_ascii=False)}",
        f"knowledge_count: {k_cnt}",
        f"problem_count: {p_cnt}",
        f"total_count: {tot}",
        "---",
        "",
        f"# {ch['title']}",
        "",
    ]

    pdf_file = str(ch.get("pdf_file") or "").strip()
    pdf_pages = str(ch.get("pdf_pages") or "").strip()
    book_pages = str(ch.get("book_pages") or "").strip()
    pdf_link = ""
    if pdf_file and pdf_pages:
        encoded = urllib.parse.quote(pdf_file, safe="/")
        pdf_link = f" · [原 PDF 第 {pdf_pages} 页](../../{encoded})"
    elif pdf_pages:
        pdf_link = f" · PDF p.{pdf_pages}"

    lines.append(f"> **主线教材**：{raw.get('main_textbook', '')} · 书本 p.{book_pages}{pdf_link}  ")
    k_stat = f"理论条目 {k_cnt}" + (f"（{k_bd}）" if k_bd else "")
    p_stat = f"题目条目 {p_cnt}" + (f"（{p_bd}）" if p_bd else "")
    lines.append(f"> **本章统计**：{len(sections)} 个小节 · {k_stat} · {p_stat}  ")
    lines.append("> **返回导航**：[本学科总纲](INDEX.md) | [融合知识库总览](../README.md)")
    lines.append("")

    summary = str(ch.get("summary") or "").strip()
    cross_refs = ch.get("cross_refs") or []
    if summary or cross_refs:
        lines.append("## 本章导览与跨书对照")
        lines.append("")
        if summary:
            lines.append(summary)
            lines.append("")
        if cross_refs:
            lines.append("| 参考教材 / 讲义 | 对应章节与主题 | PDF 页码 | 答案页码 |")
            lines.append("| :--- | :--- | :--- | :--- |")
            for cr in cross_refs:
                b = str(cr.get("book") or "").replace("|", "\\|")
                s = str(cr.get("sections") or "").replace("|", "\\|")
                pp = str(cr.get("pdf_pages") or "—").replace("|", "\\|")
                ap = str(cr.get("answer_pages") or "—").replace("|", "\\|")
                lines.append(f"| {b} | {s} | {pp} | {ap} |")
            lines.append("")

    for sec in sections:
        lines.append("---")
        lines.append("")
        sec_pg_bits = []
        if sec.get("book_pages"):
            sec_pg_bits.append(f"书 p.{sec['book_pages']}")
        if sec.get("pdf_pages"):
            sec_pg_bits.append(f"PDF p.{sec['pdf_pages']}")
        sec_pg_suffix = f"（{' / '.join(sec_pg_bits)}）" if sec_pg_bits else ""
        lines.append(f"## {sec['title']}{sec_pg_suffix}")
        lines.append("")

        s_entries = list(sec.get("entries") or [])
        s_knows = [e for e in s_entries if e.get("category") == "knowledge"]
        s_probs = [e for e in s_entries if e.get("category") == "problem"]
        lines.append(f"*小节统计：理论 {len(s_knows)} · 题目 {len(s_probs)}*")
        lines.append("")

        if s_knows:
            lines.append(f"### 一、理论条目（共 {len(s_knows)} 条）")
            lines.append("")
            for e in s_knows:
                lines.extend(_render_entry_md(e))

        if s_probs:
            sec_label = "二、题目与解答" if s_knows else "一、题目与解答"
            lines.append(f"### {sec_label}（共 {len(s_probs)} 题）")
            lines.append("")
            for e in s_probs:
                lines.extend(_render_entry_md(e))

    return "\n".join(lines).rstrip() + "\n"


def render_index_md(raw: dict[str, Any]) -> str:
    chapters = raw.get("chapters") or []
    all_entries = [e for ch in chapters for s in (ch.get("sections") or []) for e in (s.get("entries") or [])]
    k_tot = sum(1 for e in all_entries if e.get("category") == "knowledge")
    p_tot = sum(1 for e in all_entries if e.get("category") == "problem")
    tot = k_tot + p_tot
    redir_cnt = len(raw.get("idRedirects") or {})
    core_tot = sum(1 for e in all_entries if e.get("category") == "problem" and e.get("tier") == "core")

    lines = [
        f"# {raw['title']}（SSOT 规范版 v{raw.get('schema_version', '2.0.0')}）",
        "",
        f"> **主线教材**：{raw.get('main_textbook', '')}  ",
        f"> **总计**：{len(chapters)} 章 · 理论条目 {k_tot} · 题目条目 {p_tot}"
        + (f"（含精刷母题 `core` {core_tot} 题）" if core_tot else "")
        + f" · 共 {tot} 条 · 历史 ID 重定向 {redir_cnt} 条",
        "",
        "| 章节 | 分册 | 书本页码 | 理论 | 题目 | 合计 |",
        "| :--- | :---: | :---: | :---: | :---: | :---: |",
    ]
    for ch in chapters:
        ch_entries = [e for s in (ch.get("sections") or []) for e in (s.get("entries") or [])]
        ck = sum(1 for e in ch_entries if e.get("category") == "knowledge")
        cp = sum(1 for e in ch_entries if e.get("category") == "problem")
        slug = ch["slug"]
        vol = ch.get("volGroup") or ch.get("volume") or ""
        bpg = ch.get("book_pages") or "—"
        lines.append(f"| [{ch['title']}]({slug}.md) | {vol} | {bpg} | {ck} | {cp} | {ck + cp} |")

    return "\n".join(lines) + "\n"


def sync_all(kb_dir: Path = KB_DIR) -> None:
    for sub_dir, json_name in (
        ("math_analysis", "fused_math_analysis.json"),
        ("advanced_algebra", "fused_advanced_algebra.json"),
    ):
        folder = kb_dir / sub_dir
        raw = json.loads((folder / json_name).read_text(encoding="utf-8"))
        for ch in raw.get("chapters") or []:
            md_path = folder / f"{ch['slug']}.md"
            md_path.write_text(render_chapter_md(raw, ch), encoding="utf-8")
        (folder / "INDEX.md").write_text(render_index_md(raw), encoding="utf-8")
        print(f"Synced Markdown: {sub_dir} ({len(raw.get('chapters') or [])} chapters + INDEX.md)")


if __name__ == "__main__":
    sync_all()
