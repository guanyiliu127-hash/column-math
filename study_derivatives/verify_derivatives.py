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
        sample_flds = conn.execute("SELECT flds FROM notes LIMIT 1").fetchone()[0]
        conn.close()
        assert n_notes == n_cards and n_notes > 0
        has_mj = ("\\(" in sample_flds) or ("\\[" in sample_flds)
        print(f"APKG OK: {apkg.name} | notes=cards={n_notes} | decks={len(decks)-1} | mathjax={has_mj}")

# 2. Verify 100% graph attached entry IDs exist in data_ma.js / data_aa.js
valid_ids = set()
for jsf in ["fused_math_app/data_ma.js", "fused_math_app/data_aa.js"]:
    txt = (ROOT / jsf).read_text(encoding="utf-8")
    m = re.search(r'"([A-Za-z0-9+/=]+)"', txt)
    assert m
    data = json.loads(gzip.decompress(base64.b64decode(m.group(1))).decode("utf-8"))
    for e in data["entries"]:
        valid_ids.add(e["id"])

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
print("ALL DERIVATIVES VERIFIED PASS!")
