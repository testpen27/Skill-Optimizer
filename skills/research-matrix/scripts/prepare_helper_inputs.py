#!/usr/bin/env python3
"""Build the input files that pairing, verification and gap helpers read, from lrm.json.

    python3 prepare_helper_inputs.py lrm.json --kind pairing --out pairing_in/
    python3 prepare_helper_inputs.py lrm.json --kind verify  --out verify_in/ --papers papers
    python3 prepare_helper_inputs.py lrm.json --kind deep    --out deep_in/ --papers papers
    python3 prepare_helper_inputs.py lrm.json --kind gaps    --out gaps_in/ --title "Research title"
    python3 prepare_helper_inputs.py lrm.json --kind synthesis --out synth_in/ --title "Research title"

pairing and verify write one <id>.json per paper (the formats in
references/overclaim-pairing.md and references/verifier-prompt.md); gaps writes
one gap_input.json for the whole set (references/gap-list.md); synthesis writes one
synthesis_input.json (prompts/synthesis.md); deep writes one <id>.json per paper that was not
read from its abstract only and has a saved text (prompts/deep_check.md). The session never
re-types these: that costs output tokens and is a chance to change a word.

With --papers, verify gives each methodology, results, discussion and limitations quote its
"context", the sentences around it in the saved text, so the verifier can see a limit that
the quote leaves out ("in men", "at follow-up", "before the main analysis").
"""

import os as _os
import sys as _sys

_sys.path.insert(0, _os.path.dirname(_os.path.abspath(__file__)))

import argparse
import json
import os
import sys

from check_evidence import context_of, missing_group, paper_text
from common import clean_doi, fold, is_retracted, scrub, split_sentences

COLS = ["introduction", "methodology", "theory", "results", "discussion", "limitations"]
PAIR_COLS = COLS[:5]
CONTEXT_COLS = {"introduction", "methodology", "theory", "results", "discussion", "limitations"}


def q_of(item):
    return (item.get("q") if isinstance(item, dict) else str(item)).strip()


def pid(p):
    return p.get("id") or clean_doi(p.get("doi")).replace("/", "_") or fold(p.get("title") or "")[:30]


def sentences(p, cols):
    out = []
    for c in cols:
        for k, s in enumerate(split_sentences(p.get(c) or ""), 1):
            out.append({"id": f"{c}.{k}", "sentence": s})
    return out


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("lrm")
    ap.add_argument("--kind", required=True, choices=["pairing", "verify", "gaps", "synthesis", "deep"])
    ap.add_argument("--out", required=True)
    ap.add_argument("--title", default="")
    ap.add_argument("--keep-retracted", action="store_true", help="count retracted papers in the synthesis and gaps (only if the user asks)")
    ap.add_argument("--papers", help="folder of saved paper texts; adds each quote's context to the verify input")
    a = ap.parse_args(argv)
    try:
        data = scrub(json.load(open(a.lrm, encoding="utf-8")))
    except (OSError, json.JSONDecodeError) as e:
        print(f"Error: {e}", file=sys.stderr)
        return 1
    os.makedirs(a.out, exist_ok=True)
    papers = data.get("papers") or []
    n = 0
    if a.kind in ("gaps", "synthesis") and not a.keep_retracted:
        gone = [p for p in papers if is_retracted(p)]
        if gone:
            papers = [p for p in papers if not is_retracted(p)]
            print(f"left out, retracted: {', '.join(pid(p) for p in gone)} (the row stays in the matrix, marked red)")
    if a.kind == "gaps":
        obj = {"title": a.title or data.get("title") or "",
               "papers": [{"id": pid(p), "year": p.get("year"), "type": p.get("type"),
                           "methodology": p.get("methodology") or "Not retrieved",
                           "limitations": p.get("limitations") or "Not explicitly stated"} for p in papers]}
        json.dump(obj, open(os.path.join(a.out, "gap_input.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
        print(f"wrote gap_input.json ({len(papers)} papers)")
        return 0
    if a.kind == "synthesis":
        obj = {"title": a.title or data.get("title") or "", "field": data.get("field") or "",
               "papers": [{"id": pid(p), **{k: p.get(k) for k in ("year", "type", "quartile")},
                           **{k: p.get(k) or ("Not explicitly stated" if k == "theory" else "Not retrieved")
                              for k in ("methodology", "theory", "results", "discussion")}} for p in papers]}
        json.dump(obj, open(os.path.join(a.out, "synthesis_input.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
        print(f"wrote synthesis_input.json ({len(papers)} papers)")
        return 0
    if a.kind == "deep":
        if not a.papers:
            print("Error: --kind deep needs --papers, the folder of saved paper texts", file=sys.stderr)
            return 1
        ids, skipped = [], []
        for p in papers:
            sents = sentences(p, COLS)
            why = ("abstract only" if p.get("source_basis") == "abstract only" else
                   "no saved text" if not paper_text(a.papers, p)[0] else None if sents else "empty row")
            if why:
                skipped.append(f"{pid(p)} ({why})")
                continue
            obj = {"id": pid(p), "type": p.get("type"), "sentences": sents,
                   "empty_cells": [c for c in COLS if not (p.get(c) or "").strip()]}
            json.dump(obj, open(os.path.join(a.out, f"{pid(p)}.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
            ids.append(pid(p))
        print(f"wrote {len(ids)} deep-check input file(s) to {a.out}: {', '.join(ids)}")
        if skipped:
            print(f"skipped, nothing to reread: {', '.join(skipped)}")
        return 0
    for p in papers:
        ev = p.get("evidence") or {}
        if a.kind == "pairing":
            claims = [q_of(x) for x in p.get("abstract_claims") or []]
            if not claims:
                continue
            obj = {"abstract_claims": claims,
                   "body_quotes": {"caveats": [q_of(x) for x in p.get("caveats") or []],
                                   "results_evidence": [q_of(x) for x in ev.get("results") or []],
                                   "discussion_evidence": [q_of(x) for x in ev.get("discussion") or []]},
                   "cell_sentences": sentences(p, PAIR_COLS)}
        else:
            sents = sentences(p, COLS)
            if not sents:
                continue
            text = (paper_text(a.papers, p)[0] or "") if a.papers else ""

            def shown(c, x):
                around = context_of(q_of(x), text) if text and c in CONTEXT_COLS else ""
                return {"q": q_of(x), "context": around} if around else q_of(x)
            obj = {"sentences": sents,
                   "quotes": {c: [shown(c, x) for x in ev.get(c) or []] for c in COLS if p.get(c)},
                   "overclaims": [{"id": f"overclaim.{k}", "field": oc.get("field"), "abstract": oc.get("abstract"),
                                   "body": oc.get("body"), "cell_text": oc.get("text")}
                                  for k, oc in enumerate(p.get("overclaims") or [], 1)]}
            hints = [{"id": x["id"], "hint": f'the paper says "{g}" just before this number'} for x in sents
                     if x["id"].startswith("results.") and text
                     for g in [missing_group(x["sentence"], [q_of(e) for e in ev.get("results") or []], text)] if g]
            if hints:
                obj["hints"] = hints
        json.dump(obj, open(os.path.join(a.out, f"{pid(p)}.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
        n += 1
    print(f"wrote {n} {a.kind} input file(s) to {a.out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
