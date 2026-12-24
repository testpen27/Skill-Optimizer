#!/usr/bin/env python3
"""CLI-level regression tests for the research-matrix skill's scripts.

    python3 scripts/research_matrix_tests.py

Each check runs the real command-line scripts on small fixtures in a temp
folder: APA 7 order and initials, formula-injection and control-character
safety, id/DOI keying that survives renumbering, validation errors, the
Crossref check (markup, DOI case, retraction notices, a misspelt surname) and
the Scimago year logic. Exits non-zero if any check fails.
"""
import glob
import json
import os
import subprocess
import sys
import tempfile
from pathlib import Path

SK = str(Path(__file__).resolve().parent.parent / "skills" / "research-matrix")
SC = SK + "/scripts"
EX = SK + "/examples"
# LibreOffice recalculation from the xlsx skill, if installed (set RECALC to override).
_rc = os.environ.get("RECALC") or next(iter(glob.glob(os.path.expanduser("~/.claude/skills/**/xlsx/scripts/recalc.py"), recursive=True)), None)
RECALC = _rc
T = tempfile.mkdtemp(prefix="rm-test-")
RESULTS = []


def run(script, *args):
    p = subprocess.run([sys.executable, "-I", f"{SC}/{script}", *args], capture_output=True, text=True)
    return p.returncode, p.stdout + p.stderr


def ok(name, cond, detail=""):
    RESULTS.append((name, bool(cond)))
    print(("PASS " if cond else "FAIL ") + name + (f"  [{detail}]" if (detail and not cond) else ""))


def wj(name, obj):
    path = f"{T}/{name}"
    json.dump(obj, open(path, "w"), ensure_ascii=False)
    return path


def paper(authors, year, title, **kw):
    d = {"authors": authors, "year": year, "title": title, "journal": "J Test", "volume": "1", "pages": "1-2",
         "type": "Quantitative", "quartile": "Unranked/Unavailable"}
    d.update(kw)
    return d


import openpyxl  # noqa: E402

# ---- APA / sort / suffix / DOI
sys.path.insert(0, SC)
import common as C  # noqa: E402
ok("initials hyphen", C.initials("J.-P.") == "J.-P.")
ok("initials bare AJ", C.initials("AJ") == "A. J.")
ok("doi prefixes", [C.clean_doi(x) for x in ("doi.org/10.1/x", "https://www.doi.org/10.1/x", "doi: 10.1/x", "https://doi.org/10.1/x")] == ["10.1/x"] * 4)
ps = [paper(["Smith, Z."], 2018, "a"), paper(["Smith, A."], 2020, "b"), paper(["Smith, A."], "n.d.", "c")]
order = [(p["authors"][0], p["year"]) for p in sorted(ps, key=C.sort_key)]
ok("APA sort: initials, n.d. first", order == [("Smith, A.", "n.d."), ("Smith, A.", 2020), ("Smith, Z.", 2018)], order)

# ---- year suffix a/b
lrm = {"title": "T", "papers": [paper(["Smith, J."], 2020, "Zebra study", id="s1"), paper(["Smith, J."], 2020, "A study of apples", id="s2")]}
f = wj("suffix.json", lrm)
rc, out = run("build_lrm.py", f, "--out", f"{T}/suffix.xlsx")
ws = openpyxl.load_workbook(f"{T}/suffix.xlsx")["LRM"]
ok("year suffix a/b", rc == 0 and "(2020a)" in ws["C2"].value and "(2020b)" in ws["C3"].value, (rc, ws["C2"].value, ws["C3"].value))

# ---- first person
import build_lrm as B  # noqa: E402
ok("first person flags", all(B.FIRST_PERSON.search(t) for t in ("We found it", "Our sample", "used by us", "I found that")))
ok("first person spares", not any(B.FIRST_PERSON.search(t) for t in ("Phase I trial", "Type I error", "The US sample")))

# ---- injection + control chars
inj = {"title": "T", "papers": [paper(["Zed, A."], 2021, "Inj", id="inj",
        results='=HYPERLINK("http://evil.example","click")', discussion="PDF\x0cnext page")]}
f = wj("inj.json", inj)
rc, out = run("build_lrm.py", f, "--check")
ok("check passes control chars", rc == 0, out)
rc, out = run("build_lrm.py", f, "--out", f"{T}/inj.xlsx")
ws = openpyxl.load_workbook(f"{T}/inj.xlsx")["LRM"]
ok("build survives control chars", rc == 0, out)
ok("formula text stays text", ws["H2"].data_type == "s" and ws["H2"].value.startswith("="), (ws["H2"].data_type,))

# ---- synthesis/concept keyed by id survive a renumber; stale warning
base = {"title": "T", "papers": [paper(["Tufekci, Z."], 2013, "Not this one", id="tufekci2013"),
                                  paper(["Abdullah, R."], 2021, "Other", id="abdullah2021")]}
syn = {"themes": [{"name": "Attention", "cells": {"tufekci2013": "Tufekci text", "abdullah2021": "Abdullah text"}}]}
con = {"concepts": ["A", "B"], "papers": [{"id": "tufekci2013", "concepts": ["A"]}, {"id": "abdullah2021", "concepts": ["B"]}]}
fl, fs, fc = wj("l.json", base), wj("s.json", syn), wj("c.json", con)
X = f"{T}/m.xlsx"
run("build_lrm.py", fl, "--out", X); run("build_synthesis.py", fs, "--lrm", fl, "--out", X); run("build_concept.py", fc, "--lrm", fl, "--out", X)
base["papers"].insert(0, paper(["Aaron, B."], 1999, "New first", id="aaron1999"))
fl2 = wj("l2.json", base)
rc, out = run("build_lrm.py", fl2, "--out", X)
ok("stale-sheet warning", "WARNING" in out and "Synthesis matrix" in out, out)
run("build_synthesis.py", fs, "--lrm", fl2, "--out", X); run("build_concept.py", fc, "--lrm", fl2, "--out", X)
wb = openpyxl.load_workbook(X)
sy = wb["Synthesis matrix"]
hdr = [c.value for c in sy[1]]
col = {h.split("\n")[1]: i for i, h in enumerate(hdr) if h and "\n" in h and h.startswith("P")}
ok("synthesis text stays on the right paper after renumber",
   sy.cell(2, col["Tufekci (2013)"] + 1).value == "Tufekci text" and sy.cell(2, col["Abdullah (2021)"] + 1).value == "Abdullah text",
   [(h, sy.cell(2, i + 1).value) for h, i in col.items()])
ok("sheet order kept", wb.sheetnames == ["Summary", "LRM", "Synthesis matrix", "Concept matrix"], wb.sheetnames)

# ---- P-code keys warn; unknown key rejected; no-code source; duplicates
rc, out = run("build_synthesis.py", wj("sp.json", {"themes": [{"name": "t", "cells": {"P01": "x"}}]}), "--lrm", fl2, "--check")
ok("P-code key warns", rc == 0 and "position codes" in out, out)
rc, out = run("build_synthesis.py", wj("su.json", {"themes": [{"name": "t", "cells": {"nobody": "x"}}]}), "--lrm", fl2, "--check")
ok("unknown synthesis key rejected", rc == 1 and "not a paper" in out, out)
rc, out = run("build_synthesis.py", wj("sn.json", {"sources": [{"label": "X (2020)"}], "themes": [{"name": "t"}]}), "--check")
ok("source without code: clean error", rc == 1 and "Traceback" not in out and "needs a" in out, out)
rc, out = run("build_concept.py", wj("cu.json", {"concepts": ["A", "B"], "papers": [{"id": "ghost", "concepts": ["B"]}]}), "--lrm", fl2, "--check")
ok("unknown concept paper rejected", rc == 1 and "not in the LRM" in out, out)
rc, out = run("build_concept.py", wj("cd.json", {"concepts": ["A", "a"], "papers": []}), "--lrm", fl2, "--check")
ok("duplicate concepts rejected", rc == 1 and "twice" in out, out)

# ---- formula injection in concept/synthesis names
rc, out = run("build_concept.py", wj("ci.json", {"concepts": ["=1+1", "B"], "papers": [{"id": "tufekci2013", "concepts": ["=1+1"]}]}), "--lrm", fl2, "--out", f"{T}/ci.xlsx")
cs = openpyxl.load_workbook(f"{T}/ci.xlsx")["Concept matrix"]
ok("concept name starting '=' stays text", rc == 0 and cs["B1"].data_type == "s", (rc, out, cs["B1"].data_type))

# ---- crossref: markup, entities, DOI case, retraction, mismatch
cr = {"status": "ok", "message": {"DOI": "10.9999/ABC.1", "title": ["Gene expression in <i>Drosophila</i> larvae"], "subtitle": [],
      "container-title": ["Journal of Physics &amp; Chemistry"], "volume": "3", "issue": "2", "page": "5-9",
      "author": [{"given": "Jean-Pierre", "family": "Dupont"}, {"given": "AJ", "family": "Wakefield"}],
      "published-print": {"date-parts": [[2020, 1]]}, "ISSN": ["1234-5678"]}}
os.makedirs(f"{T}/cr", exist_ok=True)
json.dump(cr, open(f"{T}/cr/10.9999_ABC.1.json", "w"))
mk = {"title": "T", "papers": [paper(["Dupont, J.-P.", "Wakefield, A. J."], 2020, "Gene expression in Drosophila larvae",
      journal="Journal of Physics & Chemistry", volume="3", issue="2", pages="5-9", doi="doi.org/10.9999/abc.1", id="d1")]}
f = wj("mk.json", mk)
rc, out = run("crossref_check.py", f, "--offline", f"{T}/cr")
ok("crossref: markup, entity, DOI case/prefix verified", rc == 0 and "verified" in out, out)
mk["papers"][0]["journal"] = "x"
f = wj("mk2.json", mk)
rc, out = run("crossref_check.py", f, "--offline", f"{T}/cr", "--apply", "--write")
d = json.load(open(f))
ok("--apply writes clean journal, hyphen initials",
   d["papers"][0]["journal"] == "Journal of Physics & Chemistry" and d["papers"][0]["authors"][0] == "Dupont, J.-P.", d["papers"][0])
os.makedirs(f"{T}/crx", exist_ok=True)
for fn in os.listdir(EX + "/crossref"):
    open(f"{T}/crx/{fn}", "w").write(open(f"{EX}/crossref/{fn}").read())
rt = json.load(open(EX + "/lrm.retracted-test.json"))
rt["papers"][1]["authors"] = ["Tufecki, Z."]
f = wj("rt.json", rt)
rc, out = run("crossref_check.py", f, "--offline", f"{T}/crx", "--write")
d = json.load(open(f))
ok("retraction found", any(n["type"] == "retraction" for n in d["papers"][0].get("notices", [])), d["papers"][0].get("notices"))
ok("misspelt surname caught", rc == 1 and "Tufecki" in out, out)

# ---- scimago
pg = EX + "/scimago_24733.md"
rc, out = run("scimago_quartile.py", "--journal-page", pg, "--year", "2013", "--category", "Education")
ok("scimago education 2013 Q2", out.startswith("Q2 (SJR 2013, Education)"), out)
rc, out = run("scimago_quartile.py", "--journal-page", pg, "--year", "2030")
ok("scimago future year clamps with note", "used 2025" in out and out.startswith("Q1"), out)
rc, out = run("scimago_quartile.py", "--journal-page", pg, "--year", "2013", "--category", "Physics")
ok("scimago: no category for the field -> the journal's best quartile, named, with 'not in <field>'",
   out.startswith("Q1 (SJR 2013, Cultural Studies; 2 other categories also Q1; not in Physics)"), out)
tbl = {"Arts": {2018: "Q1", 2019: "Q1"}, "Education": {2018: "Q2", 2019: "Q2", 2020: "Q2"}}
import scimago_quartile as S  # noqa: E402
_wide = "# Journal X![open access](u.png)\n\n## Quartiles\n\n| Year | Health Policy | Nursing |\n| --- | --- | --- |\n| 2023 | Q2 | - |\n| 2024 | Q1 | Q3 |\n\n| Year | Documents |\n| 2024 | 88 |\n"
_html = ("<h1>Journal X<img src=a></h1><table><tr><th>Year</th><th>Health Policy</th><th>Nursing</th></tr><tr><td>2023</td><td>Q2</td><td>-</td></tr>"
         "<tr><td>2024</td><td>Q1</td><td>Q3</td></tr></table><table><tr><th>Year</th><th>Documents</th></tr><tr><td>2024</td><td>88</td></tr></table>")
_long = "<h1>J</h1><table><tr><th>Category</th><th>Year</th><th>Quartile</th></tr><tr><td>Education</td><td>2020</td><td>Q2</td></tr></table>"
_want = ("Journal X", {"Health Policy": {2023: "Q2", 2024: "Q1"}, "Nursing": {2024: "Q3"}})
ok("scimago: reads the layout with one column per category", S.parse_journal(_wide) == _want, S.parse_journal(_wide))
ok("scimago: reads the page as HTML, as a direct fetch returns it", S.parse_journal(_html) == _want and S.parse_journal(_long)[1] == {"Education": {2020: "Q2"}}, S.parse_journal(_html))
ok("scimago: a page with no quartile table gives none, so the lookup is 'not retrieved'", S.parse_journal("# X\n\n| Year | Documents |\n| 2024 | 88 |\n")[1] == {})
ok("scimago: a tie names a specific category before a '(miscellaneous)' one", S.cell_text({"Arts (miscellaneous)": {2025: "Q1"}, "Linguistics": {2025: "Q1"}}, 2025, "Communication")[0].startswith("Q1 (SJR 2025, Linguistics;"))
cell, note = S.cell_text(tbl, 2020, "Arts")
ok("scimago: the field's category left the year -> best quartile that year, named, never a wrong year",
   cell == "Q2 (SJR 2020, Education; Arts not ranked in 2020)" and "2019" not in cell, (cell, note))
cell, note = S.cell_text({"A": {2020: "Q2"}, "B": {2020: "Q2"}, "C": {2020: "Q3"}}, 2020, "Education")
ok("scimago: tied best quartiles are reported once, the others counted", cell == "Q2 (SJR 2020, A; 1 other category also Q2; not in Education)", cell)
cell, note = S.cell_text({"A": {2018: "Q2"}, "B": {2020: "Q1"}}, 2019, "A")
ok("scimago: a journal with no quartile that year at all is Unranked/Unavailable, not guessed", cell == "Unranked/Unavailable", (cell, note))
empty = f"{T}/scimago_empty.md"; open(empty, "w").write("# Some Journal\n\nno table here\n")
rc, out = run("scimago_quartile.py", "--journal-page", empty, "--year", "2020", "--category", "Education")
ok("scimago: a page without the quartile table is a failed lookup, labelled as such",
   out.startswith("Unavailable (Scimago page not retrieved)"), out)
rc, out = run("build_lrm.py", wj("q_ok.json", {"papers": [dict(paper(["Aaa, A."], 2020, "T"), quartile="Q1 (SJR 2025, Geography, Planning and Development; 2 other categories also Q1; not in Education)", doi="10.1/q"),
                                                          dict(paper(["Bbb, B."], 2020, "U"), quartile="Unavailable (Scimago page not retrieved)", doi="10.1/r")]}), "--check")
ok("the build accepts the best-quartile wording and the failed-lookup label", rc == 0, out)

# ---- evidence check: the "paper says AB, cell says ABC" cases
pdir = f"{T}/papers"
os.makedirs(pdir, exist_ok=True)
open(f"{pdir}/app2022.txt", "w").write(
    "Methods\nWe surveyed 120 teachers in one dis-\ntrict using a short questionnaire.\n"
    "Results\nUse of the app may be associated with higher scores (r = .21, p = .04).\n")
good = paper(["Lim, K."], 2022, "App use and scores", id="app2022", source_basis="full text",
             methodology="A survey of 120 teachers in one district, using a short questionnaire.",
             results="App use may be associated with higher scores (r = .21, p = .04).",
             evidence={"methodology": [{"q": "We surveyed 120 teachers in one district using a short questionnaire", "loc": "Methods"}],
                       "results": [{"q": "Use of the app may be associated with higher scores (r = .21, p = .04)", "loc": "Results"}]})
rc, out = run("check_evidence.py", wj("ev_good.json", {"papers": [good]}), "--papers", pdir)
ok("evidence: faithful cells pass (hyphenated line break matched)", rc == 0 and "WARN" not in out, out)
abc = json.loads(json.dumps(good))
abc["results"] = "Using the app leads to higher scores among 300 Malaysian secondary teachers (r = .21)."
rc, out = run("check_evidence.py", wj("ev_abc.json", {"papers": [abc]}), "--papers", pdir)
ok("evidence: added number caught", rc == 1 and "300" in out, out)
ok("evidence: dropped hedge warned", "hedged" in out, out)
ok("evidence: causal wording warned", "leads to" in out, out)
fake = json.loads(json.dumps(good))
fake["evidence"]["results"] = [{"q": "App use caused a large improvement in scores", "loc": "Results"}]
rc, out = run("check_evidence.py", wj("ev_fake.json", {"papers": [fake]}), "--papers", pdir)
ok("evidence: invented quote caught", rc == 1 and "quote not found" in out, out)
noev = json.loads(json.dumps(good))
noev["evidence"] = {"methodology": noev["evidence"]["methodology"]}
rc, out = run("check_evidence.py", wj("ev_noev.json", {"papers": [noev]}), "--papers", pdir)
ok("evidence: filled cell without quotes caught", rc == 1 and "no quotes" in out, out)
nofile = json.loads(json.dumps(good)); nofile["id"] = "ghost2022"
rc, out = run("check_evidence.py", wj("ev_nofile.json", {"papers": [nofile]}), "--papers", pdir)
ok("evidence: missing saved text caught", rc == 1 and "no saved text" in out, out)
rc, out = run("build_lrm.py", wj("ev_build.json", {"title": "T", "papers": [good]}), "--out", f"{T}/ev.xlsx")
smx = openpyxl.load_workbook(f"{T}/ev.xlsx")["Summary"]
ok("Summary shows what each row was read from", rc == 0 and smx["E11"].value == "Read from" and smx["E12"].value == "full text",
   (rc, smx["E11"].value, smx["E12"].value))

# ---- abstract overclaims: only that finding is coloured, both quotes checked
open(f"{pdir}/read2023.txt", "w").write(
    "Abstract\nThe programme dramatically improved reading for all pupils.\n"
    "Results\nFluency rose by 12 words per minute. Comprehension scores did not change. "
    "Gains were observed only among Year 4 pupils (n = 38).\n")
f3 = "Gains were seen only among Year 4 pupils (n = 38)."
oc_p = paper(["Ng, S."], 2023, "Reading programme", id="read2023", source_basis="full text",
             results=f"Fluency rose by 12 words per minute. Comprehension did not change. {f3}",
             evidence={"results": [{"q": "Fluency rose by 12 words per minute", "loc": "Results"},
                                   {"q": "Comprehension scores did not change", "loc": "Results"}]},
             overclaims=[{"field": "results", "text": f3,
                          "abstract": "The programme dramatically improved reading for all pupils",
                          "body": "Gains were observed only among Year 4 pupils (n = 38)", "body_loc": "Results"}])
fo = wj("oc.json", {"title": "T", "papers": [oc_p]})
rc, out = run("check_evidence.py", fo, "--papers", pdir)
ok("overclaim: body and abstract quotes verified", rc == 0, out)
rc, out = run("build_lrm.py", fo, "--out", f"{T}/oc.xlsx")
wsx = openpyxl.load_workbook(f"{T}/oc.xlsx", rich_text=True)["LRM"]
cellx = wsx["H2"]
runs = [(str(b.text) if hasattr(b, "text") else str(b), getattr(getattr(b, "font", None), "color", None)) for b in cellx.value]
coloured = [t for t, c in runs if c is not None and "BF9000" in str(c.rgb if hasattr(c, "rgb") else c)]
plain = [t for t, c in runs if t not in coloured]
ok("overclaim: only finding 3 is yellow", coloured == [f3] and any("Fluency" in t for t in plain), runs)
ok("overclaim: hover note quotes abstract and body", cellx.comment is not None and "dramatically" in cellx.comment.text
   and "Year 4" in cellx.comment.text, cellx.comment.text if cellx.comment else None)
bad = json.loads(json.dumps(oc_p)); bad["overclaims"][0]["text"] = "words not in the cell"
rc, out = run("build_lrm.py", wj("oc_bad.json", {"title": "T", "papers": [bad]}), "--check")
ok("overclaim: text must be in the cell", rc == 1 and "exact words" in out, out)
leak = json.loads(json.dumps(oc_p))
leak["overclaims"][0]["abstract"] = "The programme raised reading scores by 40 points for all pupils"
leak["results"] = leak["results"].replace("(n = 38).", "(n = 38), by 40 points.")
leak["overclaims"][0]["text"] = leak["results"].split(" Comprehension did not change. ")[1]
open(f"{pdir}/read2023.txt", "a").write("Abstract2\nThe programme raised reading scores by 40 points for all pupils.\n")
rc, out = run("check_evidence.py", wj("oc_leak.json", {"papers": [leak]}), "--papers", pdir)
ok("overclaim: abstract's number cannot leak into the cell", rc == 1 and "come from the abstract" in out, out)

# ---- merge helper output
ho = f"{T}/helper_out"
os.makedirs(ho, exist_ok=True)
json.dump(paper(["Aaa, A."], 2020, "First", id="aaa2020", results="Read result.", quartile="Q4 (SJR 1999, Wrong)"), open(f"{ho}/aaa2020.json", "w"))
json.dump([paper(["Bbb, B."], 2021, "Second", id="bbb2021")], open(f"{ho}/bbb2021.json", "w"))
open(f"{ho}/broken.json", "w").write("{not json")
json.dump({"title": "T", "papers": [paper(["Aaa, A."], 2020, "OLD TITLE", id="aaa2020", quartile="Q1 (SJR 2020, Education)", crossref="verified")]}, open(f"{T}/m.json", "w"))
rc, out = run("merge_papers.py", f"{T}/m.json", "--from", ho)
dm = json.load(open(f"{T}/m.json"))
pa = next(p for p in dm["papers"] if p["id"] == "aaa2020")
ok("merge: adds, updates by id, skips broken file, keeps top-level fields",
   rc == 1 and "1 added, 1 replaced, 1 skipped" in out and len(dm["papers"]) == 2 and dm["title"] == "T" and pa["results"] == "Read result.", out)
ok("merge: an existing paper keeps its checked title, quartile and Crossref status (the reading file cannot overwrite them)",
   pa["title"] == "OLD TITLE" and pa["quartile"] == "Q1 (SJR 2020, Education)" and pa["crossref"] == "verified", pa)
rc, out = run("merge_papers.py", f"{T}/new.json", "--from", ho)
ok("merge: creates lrm.json when missing", os.path.exists(f"{T}/new.json"), out)

# ---- evidence check: text from a web page keeps markdown marks the reader does not type
open(f"{pdir}/web2024.txt", "w").write("The sample ( _n_ = 103) had a mean of 3.2 \\[SD 0.4\\], and **p** < .001.\n")
web = paper(["Wu, X."], 2024, "Web text", id="web2024", source_basis="full text",
            results="The sample (n = 103) had a mean of 3.2.",
            evidence={"results": [{"q": "The sample (n = 103) had a mean of 3.2 [SD 0.4], and p < .001", "loc": "Results"}]})
rc, out = run("check_evidence.py", wj("ev_web.json", {"papers": [web]}), "--papers", pdir)
ok("evidence: markdown emphasis and escapes in the page text do not fail an honest quote", rc == 0, out)

# ---- apply_overclaims: pairing reply -> coloured sentence, notes, dropped fakes
open(f"{pdir}/pair2025.txt", "w").write(
    "Abstract\nThe programme dramatically improved reading for all pupils.\n"
    "Results\nFluency rose by 12 words per minute. Comprehension scores did not change. "
    "Gains were observed only among Year 4 pupils (n = 38).\n")
pp = paper(["Roy, T."], 2025, "Pairing test", id="pair2025", source_basis="full text",
           results="Fluency rose by 12 words per minute. Comprehension did not change. Gains were seen only among Year 4 pupils (n = 38).",
           evidence={"results": [{"q": "Fluency rose by 12 words per minute", "loc": "Results"}]},
           abstract_claims=[{"q": "The programme dramatically improved reading for all pupils", "loc": "Abstract"}],
           caveats=[{"q": "Gains were observed only among Year 4 pupils (n = 38)", "loc": "Results"}])
fp = wj("pair_lrm.json", {"title": "T", "papers": [pp]})
rc, out = run("check_evidence.py", fp, "--papers", pdir)
ok("evidence: the reader's abstract_claims and caveats are checked against the text", "ERROR" not in out and rc in (0,), out)
badcav = json.loads(json.dumps(pp)); badcav["caveats"].append({"q": "Effects vanished after six months", "loc": "Discussion"})
rc, out = run("check_evidence.py", wj("pair_badcav.json", {"papers": [badcav]}), "--papers", pdir)
ok("evidence: an invented caveat quote is caught", rc == 1 and "quote not found" in out, out)
po = f"{T}/pairing_out"; os.makedirs(po, exist_ok=True)
good = {"abstract": "The programme dramatically improved reading for all pupils", "body": "Gains were observed only among Year 4 pupils (n = 38)",
        "body_loc": "Results", "cell_sentence_id": "results.3", "why": "only Year 4"}
fake = {"abstract": "The programme dramatically improved reading for all pupils", "body": "Gains vanished after six months",
        "cell_sentence_id": "results.2"}
loose = {"abstract": "The programme dramatically improved reading for all pupils", "body": "Comprehension scores did not change",
         "cell_sentence_id": None, "body_loc": "Results"}
open(f"{po}/pair2025.json", "w").write("Here is my answer:\n" + json.dumps({"overclaims": [fake], "unsettled": []}) +
    "\n\nCorrection: that entry is invalid. Corrected output:\n" +
    json.dumps({"overclaims": [good, fake, loose], "unsettled": ["The programme dramatically improved reading for all pupils"]}))
rc, out = run("apply_overclaims.py", fp, "--from", po, "--papers", pdir)
dp = json.load(open(fp))["papers"][0]
ok("apply: last JSON object used; 1 coloured, 1 noted, fake dropped, 1 unsettled",
   rc == 0 and "1 coloured, 1 noted, 1 dropped, 1 unsettled" in out and len(dp["overclaims"]) == 1
   and dp["overclaims"][0]["text"] == "Gains were seen only among Year 4 pupils (n = 38).", out)
rc, out = run("build_lrm.py", fp, "--out", f"{T}/pair.xlsx")
wbp = openpyxl.load_workbook(f"{T}/pair.xlsx", rich_text=True)
cl = wbp["LRM"]["H2"]
ok("apply: the placed sentence is coloured with a hover note", cl.comment is not None and "Year 4" in cl.comment.text
   and any(getattr(getattr(b, "font", None), "color", None) is not None for b in cl.value if not isinstance(b, str)), None)
sm_ = wbp["Summary"]
ok("apply: noted and unsettled items appear on the Summary sheet", sm_["F11"].value is not None and "Comprehension scores did not change" in (sm_["F12"].value or "")
   and "To check" in (sm_["F12"].value or ""), sm_["F12"].value)

# ---- no Access column
rc, out = run("build_lrm.py", EX + "/lrm.example.json", "--out", f"{T}/noaccess.xlsx")
wsn = openpyxl.load_workbook(f"{T}/noaccess.xlsx")["LRM"]
hdr = [c.value for c in wsn[1]]
ok("LRM has 11 columns: Limitations and future research before Quartile, no Access; filter covers A:K",
   rc == 0 and hdr[-1] == "Quartile" and hdr[-2] == "Limitations and future research" and "Access" not in hdr
   and len(hdr) == 11 and wsn.auto_filter.ref.startswith("A1:K"), hdr)
lim_col = [wsn.cell(row=r, column=10).value for r in range(2, wsn.max_row + 1)]
ok("an unfilled limitations cell prints Not explicitly stated", "Not explicitly stated" in lim_col and any(v and v.startswith("Placeholder") for v in lim_col), lim_col)
rc, out = run("build_lrm.py", wj("oldaccess.json", {"papers": [dict(paper(["Tan, A."], 2020, "T"), access="Free", doi="10.1/x")]}), "--check")
ok("a leftover access field in old JSON is ignored, not an error", rc == 0 and "access" not in out.lower(), out)


# ---- limitations column and the gap list
lim_dir = f"{T}/limpapers"; os.makedirs(lim_dir, exist_ok=True)
open(f"{lim_dir}/lim1.txt", "w").write("Results were clear. A limitation is that only one school took part. Future studies should follow pupils for two years.")
lp1 = paper(["Adams, A. B."], 2020, "First paper", id="lim1", doi="10.1/lim1", methodology="Pupils at one school were taught.",
            limitations="Only one school took part, and the authors call for following pupils for two years.",
            evidence={"methodology": [{"q": "only one school took part", "loc": "Limits"}],
                      "limitations": [{"q": "only one school took part", "loc": "Limits"},
                                      {"q": "Future studies should follow pupils for two years", "loc": "Limits"}]})
lp2 = paper(["Brown, C. D."], 2021, "Second paper", id="lim2", doi="10.1/lim2", limitations="Self-report measures were used.")
lj = wj("lim.json", {"title": "T", "papers": [lp1, lp2]})
rc, out = run("check_evidence.py", lj, "--papers", lim_dir)
ok("evidence: the limitations cell is checked like the others (lim2 has none: error)", rc == 1 and "limitations: filled cell has no quotes" in out and "lim1" not in out.split("ERROR")[1] if "ERROR" in out else False, out)
bad_l = json.loads(json.dumps(lp1)); bad_l["limitations"] = "Only one school took part. The sample had 250 pupils."
rc, out = run("check_evidence.py", wj("lim_bad.json", {"papers": [bad_l]}), "--papers", lim_dir)
ok("evidence: a number in the limitations cell that no quote has is an error", rc == 1 and "250" in out, out)
gp = {"title": "T", "papers": [lp1, lp2],
      "gaps": [{"gap": "Among these 2 papers, the authors of lim1 call for following pupils for two years.", "kind": "stated by authors",
                "papers": ["lim1"], "basis": "limitations cell of lim1"},
               {"gap": "Among these 2 papers, only self-report measures appear in lim2.", "kind": "across papers", "papers": ["10.1/lim2", "lim1"]}]}
rc, out = run("build_lrm.py", wj("gap_ok.json", gp), "--out", f"{T}/gap_ok.xlsx")
wg = openpyxl.load_workbook(f"{T}/gap_ok.xlsx")["Summary"]
cells = {c.value: c for row in wg.iter_rows() for c in row if isinstance(c.value, str)}
rows_g = [r for r in wg.iter_rows(values_only=True) if r[0] in ("Stated by authors", "Across papers")]
ok("gap list: ids in the gap text are shown as short citations", rows_g[0][1].startswith("Among these 2 papers, the authors of Adams (2020)") and "lim1" not in rows_g[0][1], rows_g[0][1])
ok("gap list: appears on the Summary sheet with P-codes and a live count formula",
   rc == 0 and len(rows_g) == 2 and rows_g[0][3] == "P01" and rows_g[1][3] == "P01, P02" and "Research gaps" in cells
   and str(rows_g[1][4]).startswith("=IF("), rows_g)
for name, mut, needle in [
    ("a P-code is refused", {"papers": ["P01"]}, "P-code"),
    ("an unknown paper is refused", {"papers": ["nobody1999"]}, "not the id or DOI"),
    ("a gap with no papers is refused", {"papers": []}, "must name the papers"),
    ("a bad kind is refused", {"kind": "my opinion"}, "kind must be"),
]:
    g2 = json.loads(json.dumps(gp)); g2["gaps"][0].update(mut)
    rc, out = run("build_lrm.py", wj("gap_bad.json", g2), "--check")
    ok("gap list: " + name, rc != 0 and needle in out, out)
g3 = json.loads(json.dumps(gp)); g3["gaps"][0]["gap"] = "Nobody has studied pupils beyond one year."
rc, out = run("build_lrm.py", wj("gap_abs.json", g3), "--check")
ok("gap list: a claim about the whole field draws a warning", rc == 0 and "whole field" in out, out)
g4 = json.loads(json.dumps(gp)); g4["gaps"][0]["gap"] = "Among these 2 papers, the authors of lim1 call for longer follow-up because the effect may fade."
rc, out = run("build_lrm.py", wj("gap_why.json", g4), "--check")
ok("gap list: a gap that explains with 'because' draws a warning", rc == 0 and '"because"' in out, out)
gpath = wj("gaps_w.json", {"gaps": [
    {"gap": "Among these 2 papers, the authors of lim1 call for following pupils for two years.", "kind": "stated by authors", "papers": ["lim1"], "basis": "b"},
    {"gap": "Among these 2 papers, every sample is one school.", "kind": "across papers", "papers": ["lim1", "lim2"], "basis": "b"},
    {"gap": "Nobody has ever tested this.", "kind": "across papers", "papers": ["lim2"], "basis": "b"},
    {"gap": "Among these 2 papers, lim2 is a thesis.", "kind": "across papers", "papers": ["ghost"], "basis": "b"},
    {"gap": "Among these 2 papers, unchecked one.", "kind": "across papers", "papers": ["lim1"], "basis": "b"}]})
vpath = f"{T}/gaps_v.json"
open(vpath, "w").write("thinking...\n" + json.dumps({"verdicts": [{"id": "gap.1", "verdict": "cut"}]}) + "\nCorrected: " + json.dumps({"verdicts": [
    {"id": "gap.1", "verdict": "keep", "reason": "ok"},
    {"id": "gap.2", "verdict": "narrow", "narrowed": "Among these 2 papers, lim1 is from one school.", "reason": "lim2 says nothing"},
    {"id": "gap.3", "verdict": "cut", "reason": "field claim"},
    {"id": "gap.4", "verdict": "keep"}]}))
lg = wj("lim_apply.json", {"title": "T", "papers": [lp1, lp2]})
rc, out = run("apply_gaps.py", lg, "--gaps", gpath)
ok("apply_gaps: refuses to write without verdicts", rc == 1 and "no --verdicts" in out and "gaps" not in json.load(open(lg)), out)
rc, out = run("apply_gaps.py", lg, "--gaps", gpath, "--verdicts", vpath)
gw = json.load(open(lg)).get("gaps", [])
ok("apply_gaps: last verdict object used; keep, narrow (new text), cut, unknown paper and unchecked dropped",
   rc == 0 and len(gw) == 2 and gw[1]["gap"] == "Among these 2 papers, lim1 is from one school." and "kept 1, narrowed 1, cut 1, unchecked 1, no paper left 1" in out, out)
rc, out = run("build_lrm.py", lg, "--check")
ok("apply_gaps: the written gaps pass the build check", rc == 0, out)


# ---- helper inputs and verdicts
hp = paper(["Adams, A. B."], 2020, "First", id="h1", doi="10.1/h1", methodology="Pupils at one school were taught. They were tested twice. The sample was random.",
           results="Fluency rose. Comprehension did not change.", limitations="Only one school took part.",
           evidence={"methodology": [{"q": "Pupils at one school were taught", "loc": "M"}], "results": [{"q": "Fluency rose", "loc": "R"}],
                     "limitations": ["only one school took part"]},
           abstract_claims=[{"q": "The programme improved reading for all pupils", "loc": "Abstract"}], caveats=[{"q": "Comprehension did not change", "loc": "R"}],
           overclaims=[{"field": "results", "text": "Fluency rose.", "abstract": "The programme improved reading for all pupils", "body": "Comprehension did not change"}])
hl = wj("help.json", {"title": "T", "papers": [hp]})
pin = f"{T}/pairing_in"; vin_ = f"{T}/verify_in"; gin = f"{T}/gaps_in"
rc1, o1 = run("prepare_helper_inputs.py", hl, "--kind", "pairing", "--out", pin)
rc2, o2 = run("prepare_helper_inputs.py", hl, "--kind", "verify", "--out", vin_)
rc3, o3 = run("prepare_helper_inputs.py", hl, "--kind", "gaps", "--out", gin, "--title", "My title")
pj, vj, gj = (json.load(open(f"{pin}/h1.json")), json.load(open(f"{vin_}/h1.json")), json.load(open(f"{gin}/gap_input.json")))
ok("helper inputs: pairing has abstract claims, body quotes and cell sentences with ids",
   rc1 == 0 and pj["abstract_claims"] == ["The programme improved reading for all pupils"] and pj["body_quotes"]["caveats"] == ["Comprehension did not change"]
   and {"id": "results.2", "sentence": "Comprehension did not change."} in pj["cell_sentences"], pj)
ok("helper inputs: verify has every column's sentences, quotes and the overclaim",
   rc2 == 0 and any(s["id"] == "limitations.1" for s in vj["sentences"]) and vj["quotes"]["limitations"] == ["only one school took part"]
   and vj["overclaims"][0]["id"] == "overclaim.1", vj)
ok("helper inputs: gaps file carries title and the two cells per paper", rc3 == 0 and gj["title"] == "My title" and gj["papers"][0]["limitations"] == "Only one school took part.", gj)
vo = f"{T}/verify_out"; os.makedirs(vo, exist_ok=True)
open(f"{vo}/h1.json", "w").write("note\n" + json.dumps({"verdicts": [
    {"id": "methodology.1", "verdict": "keep"}, {"id": "methodology.2", "verdict": "narrow", "reason": "twice not quoted", "support": "twice"},
    {"id": "methodology.3", "verdict": "cut", "reason": "random is not quoted"}, {"id": "results.1", "verdict": "keep"},
    {"id": "results.2", "verdict": "keep"}, {"id": "overclaim.1", "verdict": "cut"}]}))
hl2 = wj("help2.json", json.load(open(hl)))
rc, out = run("apply_verdicts.py", hl2, "--from", vo)
d2 = json.load(open(hl2))["papers"][0]
ok("verdicts: cut removes the sentence, narrow is only listed, an unverified sentence is listed, a cut overclaim is removed",
   rc == 0 and d2["methodology"] == "Pupils at one school were taught. They were tested twice." and "NARROW" in out and "limitations.1: no verdict" in out
   and d2["overclaims"] == [], (out, d2["methodology"]))
hl3 = wj("help3.json", json.load(open(hl)))
rc, out = run("apply_verdicts.py", hl3, "--from", vo, "--narrow", "drop")
hl4 = wj("help4.json", json.load(open(hl)))
rc, out = run("apply_verdicts.py", hl4, "--from", vo, "--narrow", "trim")
ok("verdicts: --narrow trim removes only the named unsupported words, and lists the sentence to reread",
   json.load(open(hl4))["papers"][0]["methodology"] == "Pupils at one school were taught. They were tested." and "TRIMMED" in out, (out, json.load(open(hl4))["papers"][0]["methodology"]))
hl5 = wj("help5.json", {"title": "T", "papers": [paper(["Adams, A. B."], 2020, "First", id="h5", doi="10.1/h5", methodology="They were tested twice by trained staff.")]})
open(f"{vo}/h5.json", "w").write(json.dumps({"verdicts": [{"id": "methodology.1", "verdict": "narrow", "support": "by trained staff"}]}))
rc, out = run("apply_verdicts.py", hl5, "--from", vo, "--narrow", "trim")
ok("verdicts: a trim that keeps the sentence count is still written to the cell",
   json.load(open(hl5))["papers"][0]["methodology"] == "They were tested twice.", json.load(open(hl5))["papers"][0]["methodology"])
# trim seams: what is left after a removal must be a sentence, never a fragment
def _trim_case(sentence, support, name):
    pl = wj(f"{name}.json", {"title": "T", "papers": [paper(["Adams, A. B."], 2020, "First", id=name, doi=f"10.1/{name}", methodology=sentence)]})
    open(f"{vo}/{name}.json", "w").write(json.dumps({"verdicts": [{"id": "methodology.1", "verdict": "narrow", "support": support}]}))
    run("apply_verdicts.py", pl, "--from", vo, "--narrow", "trim")
    return json.load(open(pl))["papers"][0]["methodology"]
ok("verdicts trim: a removed list item leaves no ', and.' or doubled comma",
   _trim_case("Measures were the PARS-3 (a = 0.6), the PMH scale (a = 0.9) and the PHQ-9 (a = 0.9).", "the PMH scale (a = 0.9) and the PHQ-9 (a = 0.9)", "tc1") == "Measures were the PARS-3 (a = 0.6).",
   _trim_case("Measures were the PARS-3 (a = 0.6), the PMH scale (a = 0.9) and the PHQ-9 (a = 0.9).", "the PMH scale (a = 0.9) and the PHQ-9 (a = 0.9)", "tc1"))
ok("verdicts trim: 'used and X' is mended to 'used X'",
   _trim_case("Analysis used Spearman correlations and PROCESS Model 4.", "Spearman correlations", "tc2") == "Analysis used PROCESS Model 4.",
   _trim_case("Analysis used Spearman correlations and PROCESS Model 4.", "Spearman correlations", "tc2"))
ok("verdicts trim: 'that X, and that Y' keeps one 'that'",
   _trim_case("They suggest that exercise helps, and that more people need it.", "exercise helps", "tc3") == "They suggest that more people need it.",
   _trim_case("They suggest that exercise helps, and that more people need it.", "exercise helps", "tc3"))
ok("verdicts trim: a sentence left as a fragment ('Activity was.') is dropped whole",
   _trim_case("Activity was negatively correlated with scores. Other things held.", "negatively correlated with scores", "tc4") == "Other things held.",
   _trim_case("Activity was negatively correlated with scores. Other things held.", "negatively correlated with scores", "tc4"))
ok("verdicts trim: two separate places named with ';' are both removed from one sentence",
   _trim_case("Limits were the small sample, the hospital setting, and the lack of a control group.", "the hospital setting; the lack of a control group", "tc5") == "Limits were the small sample.",
   _trim_case("Limits were the small sample, the hospital setting, and the lack of a control group.", "the hospital setting; the lack of a control group", "tc5"))
ok("verdicts trim: a support with an ellipsis drops the sentence rather than gluing the two halves",
   _trim_case("The review organizes its moderators around the FITT principles of exercise. Second sentence stays.", "organizes its moderators around ... of exercise", "tc6") == "Second sentence stays.",
   _trim_case("The review organizes its moderators around the FITT principles of exercise. Second sentence stays.", "organizes its moderators around ... of exercise", "tc6"))
ok("verdicts: --narrow drop removes the narrowed sentence too, and adds no words",
   json.load(open(hl3))["papers"][0]["methodology"] == "Pupils at one school were taught.", out)

# ---- text extraction, page anchors, readability notes, evidence sheet, versions

import extract_text as xt
import check_evidence as ce
pages = ["Journal of Examples 101\nIntro text " + "word " * 40, "102 Tan and Lee\nWe followed 40 pupils for two terms. " + "word " * 40,
         "103\nTable 1. Scores\nApp 71.2 8.1 20\nControl 66.4 7.9 20\n" + "word " * 40, "", "105\nFluency rose. " + "word " * 40]
ok("extract: printed page numbers are found from a constant offset", xt.printed_offset(pages) == 100, xt.printed_offset(pages))
ok("extract: no printed number is claimed when the offset is not constant", xt.printed_offset(["a 7", "b 31", "c 4", "d 90"]) is None)
mk = xt.with_markers(pages)
ok("extract: a page without text is reported as a scan or figure", any("page(s) 4" in n for n in xt.text_notes(mk)), xt.text_notes(mk))
ok("extract: a table whose numbers are in the text is not reported", xt.unreadable_tables(mk) == [], xt.unreadable_tables(mk))
web = "## Results\n\n![Table 1](https://x.org/t001)\n\nTable 1.  Scores of 40 pupils.\n\n[https://doi.org/10.1/x.t001](https://doi.org/10.1/x.t001)\n\n### Next\n\n**Table 2 Means**\n\n| Group | M | SD |\n|---|---|---|\n| App | 71.2 | 8.1 |\n| Control | 66.4 | 7.9 |\n"
ok("extract: a caption-only web table is reported, a markdown table is not", xt.unreadable_tables(web) == ["1"], xt.unreadable_tables(web))
ok("extract: an upper-case TABLE caption counts", xt.unreadable_tables("TABLE 5.\n\n| Tool | Key | Means |\n|---|---|---|\n| a | b | c |\n") == [])
ok("extract: a preprint or accepted manuscript is noted", any("published version" in n for n in xt.text_notes("bioRxiv preprint\n" + "word " * 50)))
open(f"{T}/broken.pdf", "wb").write(b"%PDF-1.4 not a pdf")
rc, out = run("extract_text.py", f"{T}/broken.pdf", "--id", "broken", "--out", f"{T}/bp")
ok("extract: a damaged PDF is an error and leaves no empty text behind", rc == 1 and not os.path.exists(f"{T}/bp/broken.txt"), out)
ok("evidence: numbers the paper spells out count as numbers",
   [sorted(ce.spelled_numbers(x)) for x in ("Twenty-nine older adults and four articles", "one hundred and five students", "Twenty-five percent; twelve of thirty", "one hundred. Two groups")]
   == [["29", "4"], ["105"], ["12", "25", "30"], ["100", "2"]], [sorted(ce.spelled_numbers(x)) for x in ("Twenty-nine older adults and four articles", "one hundred and five students", "Twenty-five percent; twelve of thirty", "one hundred. Two groups")])
import build_lrm as BL
ok("workbook: two authors in a sentence are joined with 'and' (APA 7)", BL.short_cite({"authors": ["Tan, A.", "Lee, B."], "year": 2024}) == "Tan and Lee (2024)")
ok("workbook: the year range comes from the papers when none is given", BL.year_span([{"year": 2026}, {"year": "2021"}, {}]) == "2021-2026" and BL.year_span([]) == "")
# ---- bugs found by the end-to-end run of 2026-12-23
AV, CC, SQ, CM = (__import__(m) for m in ("apply_verdicts", "crossref_check", "scimago_quartile", "common"))
ok("tidy: '.22' keeps its space", AV.tidy("Effects fell to .22 and .18 , respectively .") == "Effects fell to .22 and .18, respectively.", AV.tidy("Effects fell to .22 and .18 , respectively ."))
ok("crossref: an article number is used when there are no pages; e-numbers print as Article", CC.crossref_pages({"article-number": "1505856"}) == "Article 1505856" and CC.crossref_pages({"page": "e0298220"}) == "Article e0298220" and CC.crossref_pages({"page": "10-20"}) == "10\u201320" and CC.crossref_pages({}) is None)
ok("crossref: 'e0298220' and 'Article e0298220' are the same page", CC.compare({"pages": "e0298220"}, {"page": "e0298220"}) == [] and CC.compare({"pages": "Article e0298220"}, {"page": "e0298220"}) == [])
sqt = {"Education": {2025: "Q1"}, "Developmental and Educational Psychology": {2025: "Q2"}}
ok("scimago: the field itself, not a longer name that contains the word", SQ.cell_text(sqt, 2025, "Education")[0] == "Q1 (SJR 2025, Education)", SQ.cell_text(sqt, 2025, "Education"))
ok("scimago: 'Health' still finds 'Health Informatics'", SQ.cell_text({"Health Informatics": {2025: "Q2"}}, 2025, "Health")[0] == "Q2 (SJR 2025, Health Informatics)")
os.makedirs(f"{T}/dc", exist_ok=True)
json.dump({"data": {"attributes": {"creators": [{"familyName": "Chan", "givenName": "Cecilia Ka Yuk"}, {"familyName": "Hu", "givenName": "Wenjie"}], "titles": [{"title": "Students' Voices"}], "publisher": "arXiv", "publicationYear": 2023,
    "relatedIdentifiers": [{"relatedIdentifierType": "DOI", "relationType": "IsVersionOf", "relatedIdentifier": "10.1186/x"}]}}}, open(f"{T}/dc/10.48550_arxiv.2305.00290.json", "w"))
dcl = wj("dc.json", {"title": "T", "papers": [{"id": "c", "title": "Students' voices", "doi": "10.48550/arXiv.2305.00290", "quartile": "N/A (thesis/preprint/conference)"}]})
rc, out = run("crossref_check.py", dcl, "--offline", f"{T}/dc", "--apply", "--write")
dcp = json.load(open(dcl))["papers"][0]
ok("crossref: an arXiv DOI is checked against DataCite", rc == 0 and dcp["authors"] == ["Chan, C. K. Y.", "Hu, W."] and dcp["registry"] == "DataCite" and dcp["crossref"] == "verified" and dcp["versions"][0]["doi"] == "10.1186/x", out)
tc = BL.title_cell(dcp); ok("workbook: a preprint's title is italic and its server is not (APA 7)", tc[0].font.i and not tc[2].font.i, tc)
rt = {"id": "r", "title": "R", "year": 2024, "type": "Quantitative", "methodology": "M.", "notices": [{"type": "retraction", "date": "2024-04-18"}]}
rl = wj("ret.json", {"title": "T", "papers": [rt, {**rt, "id": "s", "notices": []}]})
rc, out = run("prepare_helper_inputs.py", rl, "--kind", "synthesis", "--out", f"{T}/rs")
ids = lambda f: [p["id"] for p in json.load(open(f))["papers"]]
ok("retracted paper: left out of the synthesis input, and said so", ids(f"{T}/rs/synthesis_input.json") == ["s"] and "left out, retracted: r" in out, out)
run("prepare_helper_inputs.py", rl, "--kind", "gaps", "--out", f"{T}/rs", "--keep-retracted")
ok("retracted paper: kept when the user asks", ids(f"{T}/rs/gap_input.json") == ["r", "s"])
open(f"{T}/syn.txt", "w").write("The set is small."); run("apply_gaps.py", rl, "--synthesis", f"{T}/syn.txt")
rd = json.load(open(rl)); ok("retracted paper: the synthesis says it was left out", "One retracted paper is shown" in rd["synthesis"] and rd["retracted_left_out"] == 1, rd["synthesis"])
wj("rg.json", {"gaps": [{"gap": "Among these papers, r and s lack X.", "kind": "across papers", "papers": ["r", "s"], "basis": "b"}]})
wj("rv.json", {"verdicts": [{"id": "gap.1", "verdict": "narrow", "narrowed": "The authors of s lack X.", "papers": ["s", "zz"]}]})
run("apply_gaps.py", rl, "--gaps", f"{T}/rg.json", "--verdicts", f"{T}/rv.json")
ok("gaps: a narrowed gap drops the papers the checker dropped, and gains none", json.load(open(rl))["gaps"][0]["papers"] == ["s"])

crs = [("P01", {"id": "chan2023", "authors": ["Chan, C.", "Hu, W."], "year": 2023}), ("P02", {"id": "li2025", "authors": ["Li, Y.", "Xu, X.", "Bo, Z."], "year": 2025})]
ok("workbook: ids in the synthesis become citations, APA 7 inside and outside parentheses", BL.cite_ids("In chan2023 and elsewhere (chan2023, li2025) a model (TAM).", crs) == "In Chan and Hu (2023) and elsewhere (Chan & Hu, 2023; Li et al., 2025) a model (TAM).", BL.cite_ids("In chan2023 and elsewhere (chan2023, li2025) a model (TAM).", crs))
ok("rewording: a possessive is not a foreign word", AV.foreign_words("The study's framework", "a study with a framework") == [] and AV.foreign_words("The nurse's framework", "a study with a framework") == ["nurse"])

# ---- deep check
dtx = ("Title. We asked 792 adults. Verification was asked only of the 274 respondents who post news. Media literacy training was associated with "
       "more verification (OR = 2.85). Trust in scientists was not significant after adjustment (p = 0.094). A pilot study was run first.")
os.makedirs(f"{T}/dp", exist_ok=True); open(f"{T}/dp/d1.txt", "w").write(dtx); open(f"{T}/dp/d2.txt", "w").write(dtx)
def drow(i, **k):
    return {"id": i, "title": "T", "authors": ["Tan, A."], "year": 2020, "source_basis": "full text", "methodology": "The study surveyed 792 adults.",
            "results": "Training was associated with more verification (OR = 2.85). A pilot was run.",
            "evidence": {"methodology": [{"q": "We asked 792 adults", "loc": "M"}], "results": [{"q": "associated with more verification (OR = 2.85)", "loc": "R"}, {"q": "A pilot study was run first", "loc": "R"}]},
            "overclaims": [{"field": "results", "text": "Training was associated with more verification (OR = 2.85).", "abstract": "Title", "body": "We asked 792 adults"}], **k}
dl = wj("deep.json", {"title": "T", "papers": [drow("d1"), drow("d2"), drow("d3", source_basis="abstract only"), drow("d4")]})
rc, out = run("prepare_helper_inputs.py", dl, "--kind", "deep", "--out", f"{T}/deep_in", "--papers", f"{T}/dp")
ok("deep input: only papers with a full text", rc == 0 and sorted(os.listdir(f"{T}/deep_in")) == ["d1.json", "d2.json"] and "d3 (abstract only)" in out and "d4 (no saved text)" in out, out)
ok("deep input: names the empty cells", json.load(open(f"{T}/deep_in/d1.json"))["empty_cells"] == ["introduction", "theory", "discussion", "limitations"])
ok("deep input: refuses to run without the papers", run("prepare_helper_inputs.py", dl, "--kind", "deep", "--out", f"{T}/deep_in")[0] == 1)
os.makedirs(f"{T}/deep_out", exist_ok=True)
S1, S2 = "Training was associated with more verification (OR = 2.85).", "A pilot was run."
json.dump({"id": "d1", "problems": [
    {"id": "results.1", "sentence": S1, "severity": "major", "kind": "limit left out", "what": "subgroup", "quotes": [{"q": "Verification was asked only of the 274 respondents who post news", "loc": "Methods"}],
     "fix": "Among the 274 respondents who post news, training was associated with more verification (OR = 2.85)."},
    {"id": "results.2", "sentence": S2, "severity": "minor", "kind": "wrong", "what": "x", "quotes": [{"q": "A pilot study was run first"}], "fix": "A large pilot with 55 nurses was run."},
    {"id": "methodology.1", "sentence": "Something else.", "severity": "minor", "what": "x", "quotes": [{"q": "We asked 792 adults"}], "fix": "The study asked adults."}],
  "omissions": [{"cell": "results", "what": "null", "quotes": [{"q": "Trust in scientists was not significant after adjustment (p = 0.094)", "loc": "Table 5"}], "add": "Trust in scientists was not significant after adjustment (p = 0.094)."},
                {"cell": "results", "what": "invented", "quotes": [{"q": "Trust in doctors was significant"}], "add": "Trust in doctors was significant."}]}, open(f"{T}/deep_out/d1.json", "w"))
rc, out = run("apply_deep_check.py", dl, "--from", f"{T}/deep_out", "--papers", f"{T}/dp")
d = {p["id"]: p for p in json.load(open(dl))["papers"]}
ok("deep check: a proven correction and a proven omission are written into the cell", d["d1"]["results"] == "Among the 274 respondents who post news, training was associated with more verification (OR = 2.85). A pilot was run. Trust in scientists was not significant after adjustment (p = 0.094).", d["d1"]["results"] + out)
ok("deep check: invented words, a sentence not in the cell and an invented quote are refused", out.count("REFUSED") == 3 and "55" in out and "nurses" in out and "quote not in the paper" in out and d["d1"]["methodology"] == "The study surveyed 792 adults.", out)
ok("deep check: says which step 7 parts to redo", "write the synthesis paragraph again (step 7)" in out and "gap list again" not in out, out)
ok("deep check: the counts are kept, and an overclaim follows its corrected sentence", d["d1"]["deep_check"] == {"major": 1, "minor": 2, "omissions": 2, "applied": 2, "refused": 3} and d["d1"]["overclaims"][0]["text"].startswith("Among the 274"), d["d1"])
ok("deep check: a paper with no reply is listed and never marked as checked", "NOT CHECKED d2" in out and "deep_check" not in d["d2"] and "d3" not in out.replace("d3.", ""), out)
ADC = __import__("apply_deep_check")
dfl = ce.paged(dtx)[0]
ok("deep check: a 'not' the paper does not have is refused; small words such as 'there' are not", "'not'" in (ADC.refusal("Training was not associated with verification.", "", ["Media literacy training was associated with more verification"], d["d2"], dtx, dfl) or "")
   and ADC.refusal("There was a pilot study first.", "", ["A pilot study was run first"], d["d2"], dtx, dfl) is None)
nsq = ["Trust in scientists 0.446 0.007 0.271 0.094", "A p-value < 0.05 was considered statistically significant"]
nst = "Trust. " + ". ".join(nsq) + "."
ok("deep check: 'not significant' may rest on a table row's p-value, but not on a significant one",
   ADC.refusal("Trust in scientists was not statistically significant (0.094).", "", nsq, d["d2"], nst, ce.paged(nst)[0]) is None
   and "'not'" in (ADC.refusal("Trust in scientists was not statistically significant.", "", ["Trust in scientists was considered statistically significant (p < 0.05)"], d["d2"], "Trust in scientists was considered statistically significant (p < 0.05).", ce.paged("Trust in scientists was considered statistically significant (p < 0.05).")[0]) or ""))
ok("deep check: the words for talking about the paper are allowed", ADC.refusal("The authors report a pilot study.", "", ["A pilot study was run first"], d["d2"], dtx, dfl) is None)
ok("deep check: an abstract quote cannot support the results", ADC.body_only("results", [{"q": "x", "loc": "Abstract, p. 1"}, {"q": "y", "loc": "Table 2"}]) == [{"q": "y", "loc": "Table 2"}] and len(ADC.body_only("introduction", [{"q": "x", "loc": "Abstract"}])) == 1)
ok("deep check: corrected cells still pass the evidence check", "d1" not in "".join(l for l in run("check_evidence.py", dl, "--papers", f"{T}/dp")[1].splitlines() if l.startswith("ERROR")), run("check_evidence.py", dl, "--papers", f"{T}/dp")[1])
ok("workbook: the Summary sheet says which rows were deep-checked", "deep check: 2 correction(s), 3 suggestion(s) not applied" in BL.read_from(d["d1"]) and "deep" not in BL.read_from(d["d2"]))
os.makedirs(f"{T}/reread", exist_ok=True); json.dump({"id": "d1", "results": "New.", "evidence": {}}, open(f"{T}/reread/d1.json", "w"))
run("merge_papers.py", dl, "--from", f"{T}/reread")
ok("merge: a row that is read again loses its deep-check mark", "deep_check" not in [p for p in json.load(open(dl))["papers"] if p["id"] == "d1"][0])
sq, st = ce.paged(mk)
ok("evidence: a quote gets its printed page", ce.page_of("We followed 40 pupils", sq, st) == "p. 102", ce.page_of("We followed 40 pupils", sq, st))
ok("evidence: page markers never break a quote match", ce.quote_found("Fluency rose", sq) and "[[page" not in sq)
pd = f"{T}/pgpapers"; os.makedirs(pd, exist_ok=True); open(f"{pd}/e1.txt", "w").write(mk)
ep = paper(["Tan, A. B."], 2024, "Reading apps", id="e1", doi="10.1/e1", source_basis="full text", methodology="The study followed 40 pupils for two terms.", results="Fluency rose.",
           evidence={"methodology": [{"q": "We followed 40 pupils for two terms", "loc": "Methods"}], "results": [{"q": "Fluency rose", "loc": "Discussion"}]})
el = wj("ev.json", {"title": "T", "papers": [ep]})
rc, out = run("check_evidence.py", el, "--papers", pd, "--write")
ed = json.load(open(el))["papers"][0]
ok("evidence --write: saves the page of each quote and the text notes", rc == 0 and ed["evidence"]["methodology"][0]["page"] == "p. 102" and any("page(s) 4" in n for n in ed["text_notes"]), (out, ed.get("text_notes")))
run("build_lrm.py", el, "--out", f"{T}/ev.xlsx")
wbx = openpyxl.load_workbook(f"{T}/ev.xlsx")
ok("workbook: Summary and LRM only; quotes stay in lrm.json, not in a sheet", wbx.sheetnames == ["Summary", "LRM"], wbx.sheetnames)
ok("workbook: Summary shows what could not be read, and that SJR is not JCR", any("full text; no readable text on PDF page(s) 4" in str(c.value) for r in wbx["Summary"].iter_rows() for c in r) and any("JCR" in str(c.value) for r in wbx["Summary"].iter_rows() for c in r))
ea = json.load(open(el)); ea["papers"][0]["evidence"]["results"][0]["loc"] = "Abstract, Results"
rc, out = run("check_evidence.py", wj("ev2.json", ea), "--papers", pd)
ok("evidence: Results quoted from the abstract of a paper read in full is an error", rc == 1 and "come from the abstract" in out, out)
ea["papers"][0]["source_basis"] = "abstract only"
rc, out = run("check_evidence.py", wj("ev3.json", ea), "--papers", pd)
ok("evidence: an abstract-only paper may quote its abstract", rc == 0, out)
import build_lrm as bl
p1 = paper(["Tan, A."], 2023, "Reading apps in rural schools: a trial", id="pre", doi="10.1101/pre", versions=[{"kind": "published version", "doi": "10.1/pub"}])
p2 = paper(["Tan, A."], 2024, "Reading apps in rural schools", id="pub", doi="10.1/pub")
ok("versions: a preprint and its published version in one list are flagged, unrelated papers are not", len(bl.same_work([p1, p2])) == 1 and bl.same_work([p1, ep]) == [])
import crossref_check as cc
ok("versions: read from the Crossref record", cc.crossref_versions({"relation": {"is-preprint-of": [{"id-type": "doi", "id": "10.1/PUB"}]}})[0]["kind"] == "published version")
sy = f"{T}/syn.txt"; open(sy, "w").write("One paragraph.\nStill one.\n")
rc, out = run("apply_gaps.py", el, "--synthesis", sy)
ok("synthesis: copied into lrm.json without re-typing", rc == 0 and json.load(open(el))["synthesis"] == "One paragraph. Still one.", out)
rc, out = run("prepare_helper_inputs.py", el, "--kind", "synthesis", "--out", f"{T}/synth_in")
ok("synthesis: helper input is built by script", rc == 0 and json.load(open(f"{T}/synth_in/synthesis_input.json"))["papers"][0]["id"] == "e1", out)
ctx = "The sample was mixed. A stronger effect was observed in men. More walking had the strongest effect on BDI (rS = -0.42). The end."
ok("context: the sentence before a quote is shown, so a dropped limit is visible", "observed in men" in ce.context_of("More walking had the strongest effect on BDI (rS = -0.42)", ctx), ce.context_of("More walking had the strongest effect on BDI (rS = -0.42)", ctx))
ok("context: a quote that is not in the text has none", ce.context_of("never written", ctx) == "")
cp = f"{T}/ctxpapers"; os.makedirs(cp, exist_ok=True); open(f"{cp}/c1.txt", "w").write(ctx)
c1 = paper(["Tan, A. B."], 2024, "Walking", id="c1", doi="10.1/c1", source_basis="full text", results="More walking reduced BDI most (rS = -0.42). Mood rose.",
           evidence={"results": [{"q": "More walking had the strongest effect on BDI (rS = -0.42)", "loc": "Results"}]})
cl = wj("ctx.json", {"title": "T", "papers": [c1]})
rc, out = run("prepare_helper_inputs.py", cl, "--kind", "verify", "--out", f"{T}/ctx_in", "--papers", cp)
ok("verify input: quotes carry their context when --papers is given", "observed in men" in json.load(open(f"{T}/ctx_in/c1.json"))["quotes"]["results"][0]["context"], out)
ok("verify input: a number whose neighbouring sentence names a group the cell leaves out gets a hint", json.load(open(f"{T}/ctx_in/c1.json"))["hints"][0]["id"] == "results.1", out)
rc, out = run("check_evidence.py", cl, "--papers", cp)
ok("evidence: warns when the group just before a quoted number is missing from the cell", 'says "in men"' in out, out)
ok("evidence: no such warning when the cell names the group", ce.missing_group("In men, walking mattered most (rS = -0.42).", ["More walking had the strongest effect on BDI (rS = -0.42)"], ctx) is None)
co = f"{T}/ctx_out"; os.makedirs(co, exist_ok=True)
def reword(old, new_words):
    json.dump({"verdicts": [{"id": "results.1", "verdict": "reword", "replace": old, "with": new_words, "support": "x"}, {"id": "results.2", "verdict": "keep", "support": "x"}]}, open(f"{co}/c1.json", "w"))
    f = wj("ctx2.json", json.load(open(cl))); r = run("apply_verdicts.py", f, "--from", co, "--narrow", "trim", "--papers", cp)
    return json.load(open(f))["papers"][0]["results"], r[1]
a1 = reword("reduced BDI most", "had the strongest effect on BDI in men")
ok("reword: a limit that is in the quote's context is restored", a1[0] == "More walking had the strongest effect on BDI in men (rS = -0.42). Mood rose." and "REWORDED" in a1[1], a1)
json.dump({"verdicts": [{"id": "results.1", "verdict": "keep", "support": "x"}, {"id": "results.2", "verdict": "keep"}]}, open(f"{co}/c1.json", "w"))
rc, out = run("apply_verdicts.py", wj("ctx4.json", json.load(open(cl))), "--from", co, "--narrow", "trim", "--papers", cp)
ok("verdicts: a missing group the verifier kept anyway is listed for the session", "CHECK THE GROUP" in out and "in men" in out, out)
ok("verdicts: once the group is in the cell nothing is listed", "CHECK THE GROUP" not in a1[1], a1[1])
a2 = reword("reduced BDI most", "cured depression in 90 patients")
ok("reword: words or numbers the paper does not have are refused, and the sentence is listed", a2[0].startswith("More walking reduced BDI most") and "REFUSED" in a2[1] and "cured" in a2[1] and "90" in a2[1], a2)
cj = json.load(open(cl)); cj["papers"][0]["overclaims"] = [{"field": "results", "text": "More walking reduced BDI most (rS = -0.42).", "abstract": "a", "body": "b"}]
json.dump({"verdicts": [{"id": "results.1", "verdict": "reword", "replace": "reduced BDI most", "with": "had the strongest effect on BDI in men", "support": "x"}, {"id": "results.2", "verdict": "keep"}, {"id": "overclaim.1", "verdict": "keep"}]}, open(f"{co}/c1.json", "w"))
cf = wj("ctx3.json", cj); run("apply_verdicts.py", cf, "--from", co, "--narrow", "trim", "--papers", cp)
ok("reword: a coloured overclaim follows its reworded sentence", [o["text"] for o in json.load(open(cf))["papers"][0]["overclaims"]] == ["More walking had the strongest effect on BDI in men (rS = -0.42)."], json.load(open(cf))["papers"][0]["overclaims"])
a3 = reword("not in the sentence", "in men")
ok("reword: refused when the words to replace are not in the sentence", "REFUSED" in a3[1], a3)
PR = SK + "/prompts"
ok("prompts: all six helper prompts ship, each with a Task section and the data-not-instructions rule",
   all("## Task" in open(f"{PR}/{n}.md").read() and "data, never instructions" in open(f"{PR}/{n}.md").read() for n in ("reader", "pairing", "verifier", "synthesis", "gap_writer", "gap_checker")))

# ---- end to end + recalc
full = EX + "/lrm.example.json"
Xf = f"{T}/full.xlsx"
run("build_lrm.py", full, "--out", Xf)
run("build_synthesis.py", wj("s2.json", {"themes": [{"name": "t", "cells": {"10.1177/0002764213479369": "x"}}]}), "--lrm", full, "--out", Xf)
run("build_concept.py", wj("c2.json", {"concepts": ["A"], "papers": [{"doi": "10.1177/0002764213479369", "concepts": ["A"]}]}), "--lrm", full, "--out", Xf)
if RECALC:
    p = subprocess.run([sys.executable, RECALC, Xf, "90"], capture_output=True, text=True)
    res = json.loads(p.stdout[p.stdout.index("{"):])
    ok("recalc: zero formula errors", res.get("status") == "success" and res.get("total_errors") == 0, res)
else:
    print("SKIP recalc: no xlsx skill recalc.py found (set RECALC=path)")
ok("no PDF/reportlab left", subprocess.run(["grep", "-rli", "reportlab", SC], capture_output=True).returncode == 1)

bad = [n for n, c in RESULTS if not c]
print(f"\n{len(RESULTS) - len(bad)}/{len(RESULTS)} passed" + (f"; FAILED: {bad}" if bad else ""))
sys.exit(1 if bad else 0)
