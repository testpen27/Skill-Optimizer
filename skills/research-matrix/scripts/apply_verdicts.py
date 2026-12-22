#!/usr/bin/env python3
"""Apply the verifier's verdicts to lrm.json.

    python3 apply_verdicts.py lrm.json --from verify_out/ [--narrow report|trim|drop] [--papers papers]

verify_out/<id>.json is the verification helper's reply for one paper
(references/verifier-prompt.md): {"verdicts": [{"id": "results.2", "verdict":
"keep|cut|narrow|reword", "reason": "...", "support": "..."}]}; the LAST object with a
"verdicts" key is used. Ids are "<column>.<n>" (a sentence of that cell) or
"overclaim.<n>" (the n-th recorded overclaim).

  keep    nothing changes
  cut     the sentence is removed from its cell (an overclaim: removed)
  narrow  with --narrow trim only the unsupported words the verifier named ("support") are
          removed from the sentence (several places may be separated by ";" or "|"; an ellipsis ("...") means one phrase with words skipped, so the sentence goes whole; the seams
          are mended: no doubled commas, no ", and." or "used and X"; a sentence that is then under
          3 words, ends or begins as a fragment, or whose words are not found in it, is removed whole); with --narrow drop the whole sentence is removed;
          with --narrow report (default) nothing changes and the sentence is listed,
          with the unsupported words, for the session to rewrite closer to the quotes
  reword  "replace" becomes "with", which restores the paper's own strength or limit ("lowered" ->
          "was associated with lower"; "BDI" -> "BDI in men"). It is applied only if every content
          word and number of "with" is in the paper's quotes, their context (--papers) or the
          sentence itself; otherwise it is refused and listed for the session
A sentence or overclaim with no verdict was not verified: it is listed, not changed.
No fact is added here: the only new words a cell can get are the paper's own, checked as above. It also records, in
"verified_by", which quotes the verifier cited for each kept sentence; build_lrm.py lists them on
the Evidence sheet.
"""

import os as _os
import sys as _sys

_sys.path.insert(0, _os.path.dirname(_os.path.abspath(__file__)))

import argparse
import json
import os
import re
import sys

from apply_overclaims import last_object_with, reply_file
from check_evidence import context_of, missing_group, numbers, paper_text, squash
from common import scrub, split_sentences

COLS = ["introduction", "methodology", "theory", "results", "discussion", "limitations"]

# Words a sentence cannot end on, or start with: what is left after a removal is a fragment.
_DANGLING_END = {"was", "were", "is", "are", "will", "be", "been", "that", "of", "to", "the", "a", "an", "and",
                 "or", "with", "by", "in", "on", "for", "as", "include", "includes", "including", "used",
                 "than", "from", "at", "which", "who", "but"}
_LEAD_CONJ = ("and ", "or ", "but ")


def tidy(t):
    """Mend the seams a removal leaves (doubled commas, ', and.', 'used and X') without adding a word.
    Returns the sentence, or "" when what is left is a fragment, which the caller drops whole."""
    t = re.sub(r"\s{2,}", " ", t)
    t = re.sub(r"\s+([,.;:])", r"\1", t)
    t = re.sub(r"\bthat,\s*(?:and|or) that\b", "that", t)
    t = re.sub(r"[,;]\s*(?=[,;])", "", t)                      # ",," -> ","
    t = re.sub(r"[,;]?\s*\b(?:and|or|but)(?:\s+that)?\s*(?=[.!?]?$)", "", t)   # trailing ", and." / " and that."
    t = re.sub(r",\s*(?=[.!?]$)", "", t)                       # ",." -> "."
    t = re.sub(r"\b(that|include|includes|including|used|by|of|with|to|in|on|for|as|were|was|is|are)\s+(?:and|or)\s+",
               r"\1 ", t)                                      # "used and X" -> "used X"
    t = t.strip(" ,;")
    words = re.sub(r"[.!?]+$", "", t).split()
    if not words or words[-1].lower() in _DANGLING_END or t.lower().startswith(_LEAD_CONJ):
        return ""
    return t


def match_quotes(support, items):
    """The evidence quotes the verifier's "support" text refers to, in evidence order. The verifier may
    shorten a quote or list several ("x; y", "x / y"), so a piece matches when one contains the other."""
    pieces = [squash(x) for x in re.split(r"\s*[;|]\s*|\s+/\s+|\.\.\.|\u2026", support or "")]
    pieces = [x for x in pieces if len(x) >= 12]
    whole = squash(support or "")
    out = []
    for it in items or []:
        q = it.get("q") if isinstance(it, dict) else str(it)
        sq = squash(q)
        if sq and (sq in whole or any(x in sq or sq in x for x in pieces)):
            out.append(q)
    return out


_GRAMMAR = set("a an the of and or in on at to for with by as than that this these those it its their is are was were "
               "be been being not no only when after before between among from which who may might could also".split())


def foreign_words(new, allowed):
    """Content words and numbers of `new` that `allowed` (the quotes, context and sentence) does not hold.
    A word also counts as held when a word with the same first five letters is there (lower/lowered)."""
    have = set(re.findall(r"[^\W\d_]+", allowed.lower()))
    stems = {w[:5] for w in have if len(w) >= 5}
    out = [w for w in re.findall(r"[^\W\d_]+", new.lower())
           if w not in have and w not in _GRAMMAR and not (len(w) >= 5 and w[:5] in stems)]
    return out + sorted(numbers(new) - numbers(allowed))


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("lrm")
    ap.add_argument("--from", dest="src", required=True)
    ap.add_argument("--narrow", choices=["report", "trim", "drop"], default="report")
    ap.add_argument("--papers", help="folder of saved paper texts, to check a rewording against each quote's context")
    a = ap.parse_args(argv)
    try:
        data = json.load(open(a.lrm, encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as e:
        print(f"Error: {e}", file=sys.stderr)
        return 1
    if not os.path.isdir(a.src):
        print(f"Error: {a.src} is not a folder", file=sys.stderr)
        return 1
    tot = {"keep": 0, "cut": 0, "narrow": 0, "reword": 0, "unverified": 0, "no reply": 0}
    todo = []
    for p in data.get("papers") or []:
        name = p.get("id") or ""
        f = reply_file(a.src, p)
        if not f:
            tot["no reply"] += 1
            todo.append(f"{name}: no verifier reply found")
            continue
        obj = last_object_with(open(f, encoding="utf-8", errors="replace").read(), "verdicts")
        if not obj:
            tot["no reply"] += 1
            todo.append(f"{name}: reply has no verdicts")
            continue
        vs = {str(v.get("id")): v for v in obj["verdicts"] if isinstance(v, dict)}
        renamed = []                   # (column, old sentence, new sentence), so an overclaim keeps its place
        text = (paper_text(a.papers, p)[0] or "") if a.papers else ""
        for c in COLS:
            sents = split_sentences(p.get(c) or "")
            keep = []
            backed = []                # (sentence, the verifier's supporting quotes) for the Evidence sheet
            for k, s in enumerate(sents, 1):
                v = vs.get(f"{c}.{k}")
                how = (v or {}).get("verdict")
                if how == "keep":
                    tot["keep"] += 1
                    backed.append({"sentence": s, "quotes": match_quotes(v.get("support"), (p.get("evidence") or {}).get(c))})
                elif how == "reword":
                    tot["reword"] += 1
                    old, new = (v.get("replace") or "").strip(), (v.get("with") or "").strip()
                    qs = [q.get("q") if isinstance(q, dict) else str(q)
                          for col in COLS for q in (p.get("evidence") or {}).get(col) or []]
                    own = [q.get("q") if isinstance(q, dict) else str(q) for q in (p.get("evidence") or {}).get(c) or []]
                    allowed = " ".join([s] + qs + ([context_of(q, text) for q in own] if text else []))
                    bad = foreign_words(new, allowed) if new else ["(nothing to put in its place)"]
                    if not old or old not in s:
                        bad = ["(the words to replace are not in the sentence)"]
                    if bad:
                        todo.append(f'{name} {c}.{k} REWORDING REFUSED ({", ".join(bad)}): "{old}" -> "{new}"; '
                                    f'fix it by hand from the quotes ({v.get("reason", "")})')
                    else:
                        was, s = s, re.sub(r"\s{2,}", " ", s.replace(old, new, 1))
                        renamed.append((c, was, s))
                        todo.append(f'{name} {c}.{k} REWORDED (reread it): "{old}" -> "{new}"')
                        backed.append({"sentence": s, "quotes": match_quotes(v.get("support"), (p.get("evidence") or {}).get(c))})
                elif how == "narrow" and a.narrow == "trim":
                    sup = (v.get("support") or "").strip()
                    if sup and sup in s:
                        parts = [sup]
                    elif re.search(r"\.\.\.|\u2026", sup):
                        parts = []     # an ellipsis is one phrase with words skipped: no clean cut, drop the sentence
                    else:              # the verifier may name several separate places: "x; y", "x | y" or "x / y"
                        parts = [x.strip(" ,") for x in re.split(r"\s*[;|]\s*|\s+/\s+", sup)]
                        parts = [x for x in parts if x and x in s]
                    t = s
                    for x in parts:
                        t = t.replace(x, "", 1)
                    t = tidy(t) if parts else ""
                    tot["narrow"] += 1
                    if len(t.split()) >= 3:
                        keep.append(t if t[-1] in ".!?" else t + ".")
                        renamed.append((c, s, keep[-1]))
                        todo.append(f'{name} {c}.{k} TRIMMED (reread it): removed "{sup}"')
                    else:
                        todo.append(f'{name} {c}.{k} DROPPED whole (nothing usable left after removing "{sup}")')
                    continue
                elif how == "cut" or (how == "narrow" and a.narrow == "drop"):
                    tot["cut" if how == "cut" else "narrow"] += 1
                    continue
                elif how == "narrow":
                    tot["narrow"] += 1
                    todo.append(f'{name} {c}.{k} NARROW: remove "{v.get("support", "")}" ({v.get("reason", "")})')
                else:
                    tot["unverified"] += 1
                    todo.append(f"{name} {c}.{k}: no verdict, not verified")
                keep.append(s)
            if keep != sents:          # a removed sentence, or one trimmed in place
                p[c] = " ".join(keep)
            if vs:
                p.setdefault("verified_by", {})[c] = [b for b in backed if b["quotes"]]
        if text:                       # a hint the verifier did not resolve goes to the session, never silently past it
            rq = [q.get("q") if isinstance(q, dict) else str(q) for q in (p.get("evidence") or {}).get("results") or []]
            for sent in split_sentences(p.get("results") or ""):
                g = missing_group(sent, rq, text)
                if g:
                    todo.append(f'{name} results: CHECK THE GROUP. The paper says "{g}" just before the number in '
                                f'"{sent[:90]}"; read the passage and name the group if the number is for it')
        ocs = []
        for k, oc in enumerate(p.get("overclaims") or [], 1):
            v = vs.get(f"overclaim.{k}")
            if v and v.get("verdict") == "cut":
                tot["cut"] += 1
                continue
            if not v:
                tot["unverified"] += 1
            for c, was, now in renamed:
                if oc.get("field") == c and (oc.get("text") or "").strip() == was.strip():
                    oc["text"] = now
            ocs.append(oc)
        if "overclaims" in p:
            p["overclaims"] = [oc for oc in ocs if (oc.get("text") or "").strip() in (p.get(oc.get("field")) or "")]
    json.dump(scrub(data), open(a.lrm, "w", encoding="utf-8"), ensure_ascii=False, indent=2)
    print(f"verdicts applied: {tot}")
    for t in todo:
        print("TO DO: " + t)
    return 0


if __name__ == "__main__":
    sys.exit(main())
