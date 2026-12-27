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

# 2. Verify 100% graph attached entry IDs & idRedirects targets exist in data_ma.js / data_aa.js
valid_ids = set()
all_entries = {}
all_chapters = []
all_topics = []
all_redirects = {}
for jsf in ["fused_math_app/data_ma.js", "fused_math_app/data_aa.js"]:
    txt = (ROOT / jsf).read_text(encoding="utf-8")
    m = re.search(r'"([A-Za-z0-9+/=]+)"', txt)
    assert m
    data = json.loads(gzip.decompress(base64.b64decode(m.group(1))).decode("utf-8"))
    for ch in data.get("chapters", []):
        all_chapters.append((data["subject"], ch))
    for tp in data.get("topics", []):
        all_topics.append((data["subject"], tp))
    for e in data["entries"]:
        valid_ids.add(e["id"])
        all_entries[e["id"]] = e
    for old_id, new_id in (data.get("idRedirects") or {}).items():
        all_redirects[old_id] = new_id

broken_redirects = [(k, v) for k, v in all_redirects.items() if v not in valid_ids]
assert len(broken_redirects) == 0, f"Broken idRedirects targets: {broken_redirects[:5]}"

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
bad_katex_macros = []
garbled_ctrl = []
same_pri_sec = []
bad_knowledge_bp = []
stem_leak_bugs = []
aa_placeholder_probs = []
short_prob_secondaries = []
omitted_proof_markers = []

NON_STANDARD_KATEX_RE = re.compile(r"\\(?:sh|ch|tg|ctg|arccot)\b")
STEM_LEAK_RE = re.compile(r"(?:^|\n)\s*(?:\*\*)?(?:分析|解答)\s*[.．:：]")
OMITTED_PROOF_RE = re.compile(r"留给读者|自行证明|自行计算|其他命题略|证明略|读者自行")
AA_PROBLEM_PLACEHOLDER = "提示：请结合本节定理与核心方法独立完成推导。"
KNOWLEDGE_BOILERPLATE_SECONDARIES = {
    "本节核心公式与方法梳理，详见上方完整讲义表述及下方配套定理与例题。",
    "基本定义与核心概念界定，请结合本节后续定理及典型例题深入理解。",
    "本条为章节核心概念、基本公式或前置性质综述，建议结合下方定理与例题深化理解。",
}
# 纯简答题/一句话结论白名单（其余所有题目 secondary 必须 >= 40 字符）
MIN_PROBLEM_SECONDARY_LEN = 40
SHORT_PROBLEM_SECONDARY_WHITELIST = {
    "XIE-P-2.4.3-1to6-Q3",  # 一句话 Stolz 点拨
    "CHENG1-P-1.2-1to7-Q2", # 奇偶子列发散简答
    "XIE-P-10.2.4-Q4",      # 拆区间极限为 0 简答
    "AA-P-0502",            # 一句话对合提示
    "MA-P-0621",            # 反例构造简答
}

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
    if e.get("category") == "knowledge" and s in KNOWLEDGE_BOILERPLATE_SECONDARIES:
        bad_knowledge_bp.append((eid, s[:30]))
    if e.get("category") == "problem":
        if STEM_LEAK_RE.search(p):
            stem_leak_bugs.append((eid, t))
        if AA_PROBLEM_PLACEHOLDER in s:
            aa_placeholder_probs.append((eid, t))
        if len(s) < MIN_PROBLEM_SECONDARY_LEN and eid not in SHORT_PROBLEM_SECONDARY_WHITELIST:
            short_prob_secondaries.append((eid, len(s), s[:40]))
    m_omit = OMITTED_PROOF_RE.search(p + "\n" + s)
    if m_omit:
        omitted_proof_markers.append((eid, m_omit.group(0)))
    for f, v in (("title", t), ("primary", p), ("secondary", s)):
        if f != "title" and re.search(r"(?:^|\n)#{1,4}\s+[^\n]+$", v):
            trailing_md_hdr.append((eid, f, v.splitlines()[-1]))
        m_macro = NON_STANDARD_KATEX_RE.search(v)
        if m_macro:
            bad_katex_macros.append((eid, f, m_macro.group(0)))
        if "\ufffd" in v or re.search(r"[\x00-\x08\x0b\x0c\x0e-\x1f]", v):
            garbled_ctrl.append((eid, f))

assert len(ultra_short_pri) == 0, f"Ultra-short primary (<8 chars): {ultra_short_pri[:5]}"
assert len(trailing_md_hdr) == 0, f"Stray trailing markdown headings: {trailing_md_hdr[:5]}"
assert len(ugly_title_dash) == 0, f"Raw $—$ in titles: {ugly_title_dash[:5]}"
assert len(bad_katex_macros) == 0, f"Non-standard KaTeX macros found: {bad_katex_macros[:5]}"
assert len(garbled_ctrl) == 0, f"Garbled/control chars found: {garbled_ctrl[:5]}"
assert len(same_pri_sec) == 0, f"Primary == Secondary: {same_pri_sec[:5]}"
assert len(bad_knowledge_bp) == 0, f"Knowledge template boilerplate secondary remains: {bad_knowledge_bp[:5]}"
assert len(stem_leak_bugs) == 0, f"Problem stem leak (分析./解答:) found: {stem_leak_bugs[:5]}"
assert len(aa_placeholder_probs) == 0, f"AA placeholder problem solutions remain: {aa_placeholder_probs[:5]}"
assert len(short_prob_secondaries) == 0, f"Problem secondary < {MIN_PROBLEM_SECONDARY_LEN} chars: {short_prob_secondaries[:5]}"
assert len(omitted_proof_markers) == 0, f"Omitted proof markers remain: {omitted_proof_markers[:5]}"
def _entry_or_redirect(eid: str) -> dict:
    return all_entries[all_redirects.get(eid, eid)]

assert "注：取反对角置换阵" not in _entry_or_redirect("AA-P-0252")["primary"] and "注：取反对角置换阵" in _entry_or_redirect("AA-P-0252")["secondary"], "AA-P-0252 note leak remains"
assert "分析." not in _entry_or_redirect("AA-P-0416")["primary"] and "**分析.**" in _entry_or_redirect("AA-P-0416")["secondary"], "AA-P-0416 analysis leak remains"
assert "分析." not in _entry_or_redirect("AA-P-0303")["primary"] and "**分析.**" in _entry_or_redirect("AA-P-0303")["secondary"], "AA-P-0303 analysis leak remains"
for pid in ("XIE-P-2.4.3-7to10-Q3", "XIE-P-2.5.5-Q4", "MA-P-0121", "MA-P-0250", "MA-P-0574"):
    sec_p = (_entry_or_redirect(pid).get("secondary") or "").strip()
    assert len(sec_p) >= 120 and "见程一" not in sec_p, f"{pid} Stage 2 expansion missing"
for pid in ("AA-P-0166", "AA-P-0507"):
    sec_p = (_entry_or_redirect(pid).get("secondary") or "").strip()
    assert AA_PROBLEM_PLACEHOLDER not in sec_p and "【另解" not in sec_p, f"{pid} alt-solution promotion incomplete"
assert "切线:" in (_entry_or_redirect("MA-K-0321").get("primary", "")) and "\\nabla F(P_0)" in (_entry_or_redirect("MA-K-0321").get("primary", "")), "MA-K-0321 truncated"
for pid in ("MA-P-0733", "MA-P-0734", "MA-P-0735", "MA-P-0737"):
    assert len(_entry_or_redirect(pid)["primary"]) > 100 and "**解答.**" in _entry_or_redirect(pid)["secondary"], f"{pid} errata missing"
assert "-k\\varliminf" in _entry_or_redirect("MA-K-0030")["secondary"], "MA-K-0030 limsup/liminf swap missing"
assert "Dirichlet 判别法" in _entry_or_redirect("MA-K-0220")["primary"], "MA-K-0220 truncated"
assert "第 13 竃" not in _entry_or_redirect("MA-K-0351")["secondary"], "MA-K-0351 OCR garbage remains"
assert "fx,gx" not in _entry_or_redirect("WANG-1.4-BEZOUT")["secondary"], "WANG-1.4-BEZOUT pre-merge AA_ENTRY_FIXES failed"
assert "(2)" in _entry_or_redirect("AA-P-0276")["primary"], "AA-P-0276 missing subpart (2)"
assert "\\neq 1" in _entry_or_redirect("AA-P-0614")["secondary"], "AA-P-0614 negation error remains"
assert "\\overline{(\\beta ,\\alpha )}" in _entry_or_redirect("AA-K-0295")["secondary"], "AA-K-0295 missing conjugate"
assert not any("$CTC$" in (e.get("title") or "") for e in all_entries.values()), "$CTC$ title typo remains"
split_goal_bugs = [
    eid for eid, e in all_entries.items()
    if eid.startswith("MA-P-") and re.match(r"^\*\*证明\.\*\*[\s\S]+?\n+\*\*(?:解答|提示|解)\.\*\*", (e.get("secondary") or "").strip())
]
assert len(split_goal_bugs) == 0, f"MA-P prove-goal-in-secondary bugs remain: {split_goal_bugs[:5]}"
print(
    f"FULL-CORPUS HYGIENE OK ({len(all_entries)} entries: 0 short stems, 0 trailing ###, "
    "0 $—$, 0 non-std KaTeX macros, 0 knowledge boilerplate secondary, 0 stem leaks, "
    "0 AA placeholder problems, 0 short problem secondaries, 0 omitted-proof markers, 0 garbled, 0 prove-goal splits)"
)
print("AA-P-0154, AA-P-0252, AA-P-0303, AA-P-0416, WANG-1.4-BEZOUT & STAGE 2 MA/AA COMPLETIONS OK")

# 5. Stage 3 Strict Gates: 8-Enum Type Whitelist, Zero AI-Cliché Blacklist, Zero Redundant '！'
STD_KNOWLEDGE_TYPES = {"定义", "定理", "命题", "推论", "引理", "反例"}
STD_PROBLEM_TYPES = {"例题", "习题"}
AI_CLICHE_BLACKLIST = (
    "代数心脏", "第一块基石", "深度融合", "核心工具箱", "秒杀", "闭环", "无缝衔接",
    "一网打尽", "高频考点", "必考", "值得注意的是", "综上所述", "至关重要",
    "不言而喻", "值得一提", "本质上是", "绝妙", "神来之笔", "降维打击",
    "底层逻辑", "核心枢纽", "画龙点睛", "醍醐灌顶", "一针见血", "融会贯通",
    "精髓", "基石", "利器", "妙招", "灵魂所在", "黄金法则", "大杀器", "天花板",
    "保驾护航", "万能钥匙", "核心武器", "强力武器", "终极武器", "杀手锏",
    "黄金搭档", "皇冠", "明珠", "压轴神器", "神器", "通杀", "绝招", "王牌", "杀招", "三驾马车",
)

bad_types = []
ai_blacklist_hits = []
excl_hits = []

for subj, ch in all_chapters:
    s = ch.get("summary", "") or ""
    for w in AI_CLICHE_BLACKLIST:
        if w in s:
            ai_blacklist_hits.append((f"{subj}:chapter:{ch['slug']}", w))
    if "！" in s:
        excl_hits.append((f"{subj}:chapter:{ch['slug']}", s.count("！")))

for subj, tp in all_topics:
    s = (tp.get("title", "") or "") + "\n" + (tp.get("subtitle", "") or "")
    for w in AI_CLICHE_BLACKLIST:
        if w in s:
            ai_blacklist_hits.append((f"{subj}:topic:{tp['id']}", w))
    if "！" in s:
        excl_hits.append((f"{subj}:topic:{tp['id']}", s.count("！")))

for eid, e in all_entries.items():
    cat = e.get("category", "")
    tp_val = e.get("type", "")
    tg_val = e.get("typeGroup", "")
    if cat == "knowledge" and (tp_val not in STD_KNOWLEDGE_TYPES or tg_val != tp_val):
        bad_types.append((eid, cat, tp_val, tg_val))
    elif cat == "problem" and (tp_val not in STD_PROBLEM_TYPES or tg_val != tp_val):
        bad_types.append((eid, cat, tp_val, tg_val))
    elif cat not in ("knowledge", "problem"):
        bad_types.append((eid, cat, tp_val, tg_val))

    for f in ("title", "frameworkTitle", "primary", "secondary"):
        val = e.get(f) or ""
        for w in AI_CLICHE_BLACKLIST:
            if w in val:
                ai_blacklist_hits.append((f"{eid}.{f}", w))
        if "！" in val:
            excl_hits.append((f"{eid}.{f}", val.count("！")))

assert len(bad_types) == 0, f"Non-standard type outside 8-enum whitelist: {bad_types[:10]}"
assert len(ai_blacklist_hits) == 0, f"AI-cliche blacklist hits found: {ai_blacklist_hits[:10]}"
assert len(excl_hits) == 0, f"Redundant full-width '！' found: {excl_hits[:10]}"

tutor_src = (ROOT / "fused_math_app" / "tutor_service.py").read_text(encoding="utf-8")
for req_tok in ("条件核对", "关键思路", "严谨推导"):
    assert req_tok in tutor_src, f"tutor_service.py missing required academic prompt phrase: {req_tok}"

ma_cnt = sum(1 for e in all_entries.values() if e.get("subject") == "math_analysis")
aa_cnt = sum(1 for e in all_entries.values() if e.get("subject") == "advanced_algebra")
print(
    f"STAGE 3 GATES OK: total={len(all_entries)} (MA={ma_cnt}, AA={aa_cnt}) | "
    f"redirects={len(all_redirects)} (0 broken) | 8-enum types=100% | "
    "AI-cliche hits=0 | full-width '！'=0 | tutor prompts OK"
)

# 6. Stage 4 Strict Gates: Math 2.0 Atomic DAG, 100% Problem-Theorem Links, Multi-Proofs, Math 3.0 Notation Registry & CSS 0 !important
reg_path = ROOT / "fused_knowledge_base" / "spec_v3" / "notation_registry.json"
assert reg_path.is_file(), "Missing notation_registry.json"
reg_data = json.loads(reg_path.read_text(encoding="utf-8"))
forbidden_res = [(m["id"], re.compile(m["forbidden_regex"])) for m in reg_data.get("enforced_macros", [])]
assert len(reg_data.get("conventions", [])) >= 12, "Too few cross-book notation conventions"

k_ids = {eid for eid, e in all_entries.items() if e.get("category") == "knowledge"}
p_ids = {eid for eid, e in all_entries.items() if e.get("category") == "problem"}

# 6a. Forbidden macro zero-hit assertion
macro_violations = []
for eid, e in all_entries.items():
    blob = "\n".join(str(e.get(f) or "") for f in ("title", "primary", "secondary", "hint"))
    for mid, fre in forbidden_res:
        m_hit = fre.search(blob)
        if m_hit:
            macro_violations.append((eid, mid, m_hit.group(0)))
assert len(macro_violations) == 0, f"Math 3.0 notation macro violations: {macro_violations[:5]}"

# 6b. Strict DAG acyclicity on uses_ids + symmetric equiv_ids + counterexample refutes + 100% problem links
uses_adj = {kid: list(all_entries[kid].get("uses_ids") or []) for kid in k_ids}
visit_state = {}
def _check_dag_dfs(u: str, path: list[str]) -> None:
    visit_state[u] = 1
    for v in uses_adj.get(u, []):
        assert v in k_ids and v != u, f"Invalid uses_ids target {v} from {u}"
        assert all_entries[v]["subject"] == all_entries[u]["subject"], f"Cross-subject uses_ids: {u} -> {v}"
        st = visit_state.get(v, 0)
        assert st != 1, f"Directed cycle detected in uses_ids: {' -> '.join(path + [u, v])}"
        if st == 0:
            _check_dag_dfs(v, path + [u])
    visit_state[u] = 2

for kid in k_ids:
    if visit_state.get(kid, 0) == 0:
        _check_dag_dfs(kid, [])

for kid in k_ids:
    for eq in all_entries[kid].get("equiv_ids") or []:
        assert eq in k_ids, f"Invalid equiv_ids {eq} on {kid}"
        assert kid in (all_entries[eq].get("equiv_ids") or []), f"Asymmetric equiv_ids between {kid} and {eq}"

ce_entries = [e for e in all_entries.values() if e.get("type") == "反例"]
unlinked_ces = [e["id"] for e in ce_entries if not e.get("refutes")]
assert len(unlinked_ces) == 0, f"Counterexample entries missing refutes edges: {unlinked_ces}"

unlinked_probs = [
    pid for pid in p_ids
    if not all_entries[pid].get("related_knowledge_ids")
    or any(k not in k_ids for k in all_entries[pid]["related_knowledge_ids"])
]
assert len(unlinked_probs) == 0, f"Problems missing valid related_knowledge_ids: {unlinked_probs[:10]}"

# 6c. Multi-proof structure & math delimiter balance assertion
multi_proof_entries = [e for e in all_entries.values() if e.get("proofs")]
assert len(multi_proof_entries) >= 60, f"Expected >= 60 decoupled multi-proof entries, got {len(multi_proof_entries)}"
for e in multi_proof_entries:
    assert len(e["proofs"]) >= 2 and e.get("secondary"), f"Invalid proofs structure on {e['id']}"
    for p in e["proofs"]:
        c_clean = p["content"].replace(r"\$", "")
        assert c_clean.count("$$") % 2 == 0, f"Unbalanced $$ in {e['id']} proof {p['id']}"
        assert c_clean.replace("$$", "").count("$") % 2 == 0, f"Unbalanced $ in {e['id']} proof {p['id']}"

# 6d. llms.txt & CSS 0 !important assertion
llms_kb = ROOT / "fused_knowledge_base" / "llms.txt"
llms_app = ROOT / "fused_math_app" / "llms.txt"
assert llms_kb.is_file() and llms_app.is_file(), "Missing llms.txt"
assert llms_kb.read_text(encoding="utf-8") == llms_app.read_text(encoding="utf-8") and llms_kb.stat().st_size > 30000

for css_name in ("base.css", "layout.css", "components.css", "sao.css", "print.css"):
    css_txt = re.sub(r"/\*[\s\S]*?\*/", "", (ROOT / "fused_math_app" / "css" / css_name).read_text(encoding="utf-8"))
    assert "!important" not in css_txt, f"Forbidden !important found in {css_name}"

total_uses_edges = sum(len(v) for v in uses_adj.values())
total_refutes = sum(len(all_entries[k].get("refutes") or []) for k in k_ids)
print(
    f"STAGE 4 MATH 2.0/3.0 GATES OK: DAG acyclic ({len(k_ids)} knowledge nodes, {total_uses_edges} uses_edges, "
    f"{total_refutes} refutes_edges) | problem_links={len(p_ids)}/{len(p_ids)} (100%) | "
    f"multi_proofs={len(multi_proof_entries)} | notation_conventions={len(reg_data['conventions'])} | "
    f"llms.txt={round(llms_kb.stat().st_size / 1024, 1)} KB | CSS !important=0"
)
print("ALL DERIVATIVES VERIFIED PASS!")
