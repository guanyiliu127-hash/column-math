# -*- coding: utf-8 -*-
import base64
import gzip
import json
import pathlib
import re
import sqlite3
import tempfile
import zipfile

ROOT = pathlib.Path(__file__).resolve().parent.parent

# 1. Verify all 4 .apkg files
for apkg in sorted((ROOT / "study_derivatives" / "anki").glob("*.apkg")):
    with tempfile.TemporaryDirectory() as td:
        with zipfile.ZipFile(apkg) as zf:
            names = zf.namelist()
            assert "collection.anki2" in names and "media" in names
            zf.extract("collection.anki2", td)
        conn = sqlite3.connect(str(pathlib.Path(td) / "collection.anki2"))
        n_notes = conn.execute("SELECT count(*) FROM notes").fetchone()[0]
        n_cards = conn.execute("SELECT count(*) FROM cards").fetchone()[0]
        decks = json.loads(conn.execute("SELECT decks FROM col").fetchone()[0])
        all_flds = [row[0] for row in conn.execute("SELECT flds FROM notes").fetchall()]
        conn.close()
        assert n_notes == n_cards and n_notes > 0
        has_mj = any(("\\(" in f) or ("\\[" in f) for f in all_flds)
        bad_nested_p = sum(1 for f in all_flds if re.search(r"<p><strong>[^<]+</strong><p>", f))
        assert bad_nested_p == 0, f"Nested <p> tags in {apkg.name}: {bad_nested_p}"
        print(f"APKG OK: {apkg.name} | notes=cards={n_notes} | decks={len(decks)-1} | mathjax={has_mj}")

# 2. Verify 100% graph attached entry IDs exist in data_ma.js / data_aa.js
valid_ids = set()
all_entries = {}
for jsf in ["fused_math_app/data_ma.js", "fused_math_app/data_aa.js"]:
    txt = (ROOT / jsf).read_text(encoding="utf-8")
    m = re.search(r'"([A-Za-z0-9+/=]+)"', txt)
    assert m
    data = json.loads(gzip.decompress(base64.b64decode(m.group(1))).decode("utf-8"))
    for e in data["entries"]:
        valid_ids.add(e["id"])
        all_entries[e["id"]] = e

gtxt = (ROOT / "fused_math_app" / "data_graph.js").read_text(encoding="utf-8")
chains = json.loads(gtxt.split("= ", 1)[1].rstrip(";\n "))
total_refs = missing_refs = 0
for ch in chains:
    for n in ch["nodes"]:
        for grp in ("core", "supp", "liyang"):
            for r in n[grp]:
                total_refs += 1
                if r["id"] not in valid_ids:
                    missing_refs += 1
print(f"GRAPH ID AUDIT: {len(chains)} chains | {total_refs} attached refs | missing={missing_refs}")
assert missing_refs == 0

# 3. Verify split problem card alignment, clean titles, and AA-P-0154 errata integrity
split_by_parent = {}
bad_split_titles = []
cross_kind_errors = []
kind_words = ("思考题", "练习题", "参考题", "综合题")

for eid, e in all_entries.items():
    if not re.search(r"-Q(?:\d+|REM)$", eid):
        continue
    title = e.get("title", "")
    if " · " in title:
        prefix, suffix = title.split(" · ", 1)
        if re.search(r"(?:\d+\s*[–—-]\s*\d+|第\s*\d+\s*题|全量|_\d+|[（(])", prefix):
            bad_split_titles.append((eid, title))
        # Check cross-kind mismatch between card title label and bold heading in secondary
        if not eid.endswith("-QREM"):
            t_kinds = [k for k in kind_words if k in suffix]
            sec_heads = re.findall(r"\*\*([^*]{1,40})\*\*", e.get("secondary", ""))
            if t_kinds and sec_heads:
                s_kinds = [k for k in kind_words if any(k in h for h in sec_heads)]
                if s_kinds and not (set(t_kinds) & set(s_kinds)):
                    cross_kind_errors.append((eid, title, sec_heads[:2]))
    if not eid.endswith("-QREM"):
        parent = re.sub(r"-Q\d+$", "", eid)
        split_by_parent.setdefault(parent, []).append(e)

dup_secondary = []
for parent, cards in split_by_parent.items():
    seen_sec = {}
    for c in cards:
        sec = (c.get("secondary") or "").strip()
        if sec in seen_sec:
            dup_secondary.append((parent, seen_sec[sec], c["id"]))
        else:
            seen_sec[sec] = c["id"]

print(
    f"SPLIT INTEGRITY AUDIT: parents={len(split_by_parent)} | "
    f"dup_secondary={len(dup_secondary)} | bad_titles={len(bad_split_titles)} | "
    f"cross_kind={len(cross_kind_errors)}"
)
assert len(dup_secondary) == 0, f"Duplicate secondary across split siblings: {dup_secondary[:5]}"
assert len(bad_split_titles) == 0, f"Leftover old group-range in split titles: {bad_split_titles[:5]}"
assert len(cross_kind_errors) == 0, f"Cross-kind mismatch in split cards: {cross_kind_errors[:5]}"

p154 = all_entries.get("AA-P-0154")
assert p154 is not None, "AA-P-0154 missing"
assert "四阶实方阵" in p154.get("primary", ""), "AA-P-0154 primary stem mismatch"
assert "|A|=-1" in p154.get("secondary", ""), "AA-P-0154 secondary proof mismatch"

# 4. Full-corpus hygiene & errata regression assertions (all 3,936+ entries)
ultra_short_pri = []
trailing_md_hdr = []
ugly_title_dash = []
bad_arccot = []
garbled_ctrl = []
same_pri_sec = []

for eid, e in all_entries.items():
    t = e.get("title", "") or ""
    p = (e.get("primary", "") or "").strip()
    s = (e.get("secondary", "") or "").strip()
    if len(p) < 8:
        ultra_short_pri.append((eid, p))
    if "$—$" in t:
        ugly_title_dash.append((eid, t))
    if p and s and p == s:
        same_pri_sec.append(eid)
    for f, v in (("primary", p), ("secondary", s)):
        if re.search(r"(?:^|\n)#{1,4}\s+[^\n]+$", v):
            trailing_md_hdr.append((eid, f, v.splitlines()[-1]))
        if re.search(r"\\arccot\b", v):
            bad_arccot.append((eid, f))
        if "\ufffd" in v or re.search(r"[\x00-\x08\x0b\x0c\x0e-\x1f]", v):
            garbled_ctrl.append((eid, f))

assert len(ultra_short_pri) == 0, f"Ultra-short primary (<8 chars): {ultra_short_pri[:5]}"
assert len(trailing_md_hdr) == 0, f"Stray trailing markdown headings: {trailing_md_hdr[:5]}"
assert len(ugly_title_dash) == 0, f"Raw $—$ in titles: {ugly_title_dash[:5]}"
assert len(bad_arccot) == 0, f"KaTeX-incompatible \\arccot found: {bad_arccot[:5]}"
assert len(garbled_ctrl) == 0, f"Garbled/control chars found: {garbled_ctrl[:5]}"
assert len(same_pri_sec) == 0, f"Primary == Secondary: {same_pri_sec[:5]}"
assert "切线:" in (all_entries["MA-K-0321"].get("primary", "")) and "\\nabla F(P_0)" in (all_entries["MA-K-0321"].get("primary", "")), "MA-K-0321 truncated"
for pid in ("MA-P-0733", "MA-P-0734", "MA-P-0735", "MA-P-0737"):
    assert len(all_entries[pid]["primary"]) > 100 and "**解答.**" in all_entries[pid]["secondary"], f"{pid} errata missing"
assert "-k\\varliminf" in all_entries["MA-K-0030"]["secondary"], "MA-K-0030 limsup/liminf swap missing"
assert "Dirichlet 判别法" in all_entries["MA-K-0220"]["primary"], "MA-K-0220 truncated"
assert "第 13 竃" not in all_entries["MA-K-0351"]["secondary"], "MA-K-0351 OCR garbage remains"
assert "fx,gx" not in all_entries["WANG-1.4-BEZOUT"]["secondary"], "WANG-1.4-BEZOUT pre-merge AA_ENTRY_FIXES failed"
assert "(2)" in all_entries["AA-P-0276"]["primary"], "AA-P-0276 missing subpart (2)"
assert "\\neq 1" in all_entries["AA-P-0614"]["secondary"], "AA-P-0614 negation error remains"
assert "\\overline{(\\beta ,\\alpha )}" in all_entries["AA-K-0295"]["secondary"], "AA-K-0295 missing conjugate"
assert not any("$CTC$" in (e.get("title") or "") for e in all_entries.values()), "$CTC$ title typo remains"
split_goal_bugs = [
    eid for eid, e in all_entries.items()
    if eid.startswith("MA-P-") and re.match(r"^\*\*证明\.\*\*[\s\S]+?\n+\*\*(?:解答|提示|解)\.\*\*", (e.get("secondary") or "").strip())
]
assert len(split_goal_bugs) == 0, f"MA-P prove-goal-in-secondary bugs remain: {split_goal_bugs[:5]}"
print(f"FULL-CORPUS HYGIENE OK ({len(all_entries)} entries: 0 short stems, 0 trailing ###, 0 $—$, 0 \\arccot, 0 garbled, 0 prove-goal splits)")
print("AA-P-0154, WANG-1.4-BEZOUT & MA/AA ERRATA INTEGRITY OK")
print("ALL DERIVATIVES VERIFIED PASS!")
