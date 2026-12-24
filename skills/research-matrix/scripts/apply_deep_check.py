#!/usr/bin/env python3
"""Apply the optional deep check (prompts/deep_check.md) to lrm.json.

    python3 apply_deep_check.py lrm.json --from deep_out/ --papers papers

deep_out/<id>.json holds the problems and omissions a helper found by reading the whole paper
against its row. For each one:

  - every quote must be in the saved text of the paper, word for word, and for the results and
    discussion columns it must come from the body, not the abstract;
  - the sentence it corrects must still be in the cell, exactly;
  - every content word of the new sentence must be in the old sentence, in the quotes given or in
    the text around them (a "not" must be in the old sentence or the quotes themselves), and every number in the old sentence, the quotes given or that paper's
    recorded evidence.

What passes is written into the cell and its quotes are added to "evidence". What fails is listed
as REFUSED and changes nothing: the session settles it from the paper. Each paper that was checked
gets "deep_check" with the counts, which the Summary sheet shows. A paper with no reply is listed
and stays unmarked, so the workbook never claims a check that did not run.
"""

import os as _os
import sys as _sys

_sys.path.insert(0, _os.path.dirname(_os.path.abspath(__file__)))

import argparse
import json
import os
import re
import sys

from apply_overclaims import last_object_with, locate, reply_file
from apply_verdicts import foreign_words
from check_evidence import TEXT_FIELDS, context_of, numbers, paged, paper_text, quote_found, spelled_numbers
from common import is_retracted, scrub, split_sentences


def q_text(item):
    return ((item.get("q") if isinstance(item, dict) else str(item or "")) or "").strip()


NEGATION = re.compile(r"\b(?:not|no|nor|neither|never|none|without|cannot|fail(?:s|ed)?|lack(?:s|ed)?|non-?\w+|insignificant|"
                      r"insufficient)\b|n't\b", re.I)


NULL = re.compile(r"\b(?:not|no|no longer)\b[^.;,]{0,30}\b(?:significant|multivaria\w+|adjust\w+)", re.I)


def null_in_table(quotes):
    """A p-value or table row of 0.05 or more: the paper's own numbers for "not significant"."""
    return any(re.search(r"(?<![\d.])0?\.(?:0[5-9]|[1-9])\d*", re.sub(r"p(?:-value)?\s*[<≤]\s*0?\.\d+", " ", q, flags=re.I))
               for q in quotes)


def body_only(col, items):
    """Results and discussion rest on the body: a quote from the abstract cannot support them (check_evidence.py)."""
    items = [i for i in items or [] if q_text(i)]
    if col in ("results", "discussion"):
        items = [i for i in items if not (isinstance(i, dict) and "abstract" in (i.get("loc") or "").lower())]
    return items


# Words for talking about the paper itself; they add no fact about its findings.
FRAME = "authors researchers study paper table results conclude report reported show shows own adjusted unadjusted adjustment link path paths coefficient"


def refusal(new, old, quotes, p, text, flat):
    """Why the new sentence cannot be used, or None."""
    if not quotes:
        return "no quote from the body of the paper"
    for q in quotes:
        if not quote_found(q, flat):
            return f'quote not in the paper: "{q[:80]}"'
    if not new:
        return None
    if len(split_sentences(new)) != 1:
        return "not one sentence"
    if NEGATION.search(new) and not NEGATION.search(" ".join([old] + quotes)) \
            and not (NULL.search(new) and null_in_table(quotes)):
        return "a 'not' that neither the old sentence nor the quotes have"
    around = " ".join(context_of(q, text) for q in quotes)
    bad = [w for w in foreign_words(new, " ".join([old, around, FRAME] + quotes)) if not re.match(r"[\d.]", w)]
    known = set(numbers(old))
    recorded = [q_text(x) for f in TEXT_FIELDS for x in (p.get("evidence") or {}).get(f) or []]
    for q in quotes + recorded:
        known |= numbers(q) | spelled_numbers(q)
    bad += sorted(numbers(new) - known)
    return f"not in the quotes: {', '.join(bad)}" if bad else None


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("lrm")
    ap.add_argument("--from", dest="src", required=True)
    ap.add_argument("--papers", required=True, help="folder of saved paper texts")
    a = ap.parse_args(argv)
    try:
        data = json.load(open(a.lrm, encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as e:
        print(f"Error: {e}", file=sys.stderr)
        return 1
    if not os.path.isdir(a.src):
        print(f"Error: {a.src} is not a folder", file=sys.stderr)
        return 1
    tot = {"papers": 0, "major": 0, "minor": 0, "omissions": 0, "applied": 0, "refused": 0}
    lines, changed = [], set()
    for p in data.get("papers") or []:
        name = p.get("id") or p.get("doi") or ""
        f = reply_file(a.src, p)
        obj = last_object_with(open(f, encoding="utf-8", errors="replace").read(), "problems") if f else None
        if not obj:
            if p.get("source_basis") != "abstract only":
                lines.append(f"NOT CHECKED {name}: no usable reply")
            continue
        text = paper_text(a.papers, p)[0]
        if not text:
            lines.append(f"NOT CHECKED {name}: no saved text")
            continue
        flat = paged(text)[0]
        jobs, seen = [], set()
        for x in obj.get("problems") or []:            # find every sentence before any cell changes
            col, sent = locate(p, x.get("id"))
            sev = "major" if x.get("severity") == "major" else "minor"
            tot[sev] += 1
            jobs.append((x, col, sent, sev))
        c = {"major": sum(j[3] == "major" for j in jobs), "minor": sum(j[3] == "minor" for j in jobs),
             "omissions": len(obj.get("omissions") or []), "applied": 0, "refused": 0}
        tot["omissions"] += c["omissions"]

        def note(ok, head, was, now, what, why=None):
            c["applied" if ok else "refused"] += 1
            lines.append(f"{'FIXED' if ok else 'REFUSED'} {name} {head}: {what}\n"
                         + (f"    was: {was}\n" if was else "") + f"    now: {now or '(removed)'}"
                         + (f"\n    why refused: {why}; settle it from the paper" if why else ""))

        def keep_quotes(col, items):
            ev = p.setdefault("evidence", {}).setdefault(col, [])
            have = {q_text(e) for e in ev}
            ev.extend({"q": q_text(i), "loc": (i.get("loc") if isinstance(i, dict) else "") or "deep check"}
                      for i in items if q_text(i) not in have)

        for x, col, sent, sev in jobs:
            new, items = (x.get("fix") or "").strip(), body_only(col, x.get("quotes"))
            head = f"{x.get('id')} [{sev}, {x.get('kind') or 'wrong'}]"
            if not sent or sent.strip() != (x.get("sentence") or "").strip() or x.get("id") in seen:
                note(False, head, x.get("sentence"), new, x.get("what", ""), "that sentence is not in the cell (or was already changed)")
                continue
            why = refusal(new, sent, [q_text(i) for i in items], p, text, flat)
            if why:
                note(False, head, sent, new, x.get("what", ""), why)
                continue
            seen.add(x.get("id"))
            p[col] = re.sub(r"\s{2,}", " ", p[col].replace(sent, new, 1)).strip()
            for oc in p.get("overclaims") or []:       # an overclaim keeps its place on the corrected sentence
                if oc.get("field") == col and (oc.get("text") or "").strip() == sent.strip():
                    oc["text"] = new
            if new:
                keep_quotes(col, items)
            if not is_retracted(p):
                changed.add(col)
            note(True, head, sent, new, x.get("what", ""))
        for x in obj.get("omissions") or []:
            col, new = x.get("cell"), (x.get("add") or "").strip()
            items = body_only(col, x.get("quotes"))
            why = "no such column" if col not in TEXT_FIELDS else "nothing to add" if not new else \
                refusal(new, "", [q_text(i) for i in items], p, text, flat)
            if not why:
                p[col] = f"{(p.get(col) or '').strip()} {new}".strip()
                if not is_retracted(p):
                    changed.add(col)
                keep_quotes(col, items)
            note(not why, f"{col} [omission]", None, new, x.get("what", ""), why)
        if "overclaims" in p:
            p["overclaims"] = [oc for oc in p["overclaims"]
                               if (oc.get("text") or "").strip() and oc["text"].strip() in (p.get(oc.get("field")) or "")]
        p["deep_check"] = c
        tot["papers"] += 1
        tot["applied"] += c["applied"]
        tot["refused"] += c["refused"]
    with open(a.lrm, "w", encoding="utf-8") as fh:
        json.dump(scrub(data), fh, ensure_ascii=False, indent=2)
    print(f"deep check: {tot}")
    for ln in lines:
        print(ln)
    if tot["applied"]:
        redo = [n for n, cols in (("the synthesis paragraph", {"methodology", "theory", "results", "discussion"}),
                                  ("the gap list", {"methodology", "limitations"})) if changed & cols]
        print("NEXT: check_evidence.py --write, then " + (f"write {' and '.join(redo)} again (step 7), since the cells they rest on "
              f"changed, then rebuild" if redo else "rebuild; the synthesis and the gap list stand"))
    return 0


if __name__ == "__main__":
    sys.exit(main())
