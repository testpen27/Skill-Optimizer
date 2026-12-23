#!/usr/bin/env python3
"""Check every LRM cell against the quotes it was written from, and every quote
against the paper text it was taken from.

    python3 check_evidence.py lrm.json --papers PAPERS_DIR [--write]

--write saves two things back to lrm.json: the page of every quote ("page"), when
the saved text has page markers (extract_text.py puts them there), and "text_notes",
what could not be read in the saved text (scanned pages, tables without their
numbers, signs of a preprint or accepted manuscript). Both appear in the workbook.

Each paper in lrm.json carries, per text column, the verbatim quotes the cell
was written from:

    "source_basis": "full text",            # or "partial" / "abstract only"
    "evidence": {
      "results": [{"q": "Teachers who used the app scored higher (p = .03)",
                   "loc": "Results, p. 7"}],
      ...
    }

and PAPERS_DIR holds the text that was read, one file per paper named after
its "id" (or its DOI with "/" replaced by "_"): <id>.txt or <id>.md.

"overclaims" (abstract claims more than the body) are checked too: both quotes
must be in the saved text, and no number may reach the cell from the abstract's
claim alone.

ERROR (exit 1), fix by cutting or narrowing the cell, never by adding:
  - a filled cell with no quotes;
  - a quote that is not in the paper's saved text (misquoted or invented);
    "..." inside a quote skips words, the pieces must appear in order;
  - a number in a cell that none of the paper's quotes contains
    (numbers are never computed, rounded or converted);
  - no saved text for a paper that has quotes;
  - a Results cell of a paper read in full whose quotes come from the abstract
    (quote the Results section instead; a protocol's own sentence is exempt).
WARN:
  - a column's quote is hedged ("may", "suggest", ...) and its cell is not;
  - a cell uses causal wording ("leads to", "improves", ...) its quotes do not;
  - the text just before a quoted number names a group ("in men") the cell leaves out;
  - no source_basis recorded for the paper.
"""

import os as _os
import sys as _sys

_sys.path.insert(0, _os.path.dirname(_os.path.abspath(__file__)))

import argparse
import json
import os
import re
import sys
import unicodedata

from common import clean_doi, scrub, split_sentences
from extract_text import PAGE_MARK, text_notes

TEXT_FIELDS = ["introduction", "methodology", "theory", "results", "discussion", "limitations"]
BASES = {"full text", "partial", "abstract only"}
HEDGES = re.compile(r"\b(may|might|could|suggests?|suggested|appears?|appeared|possibly|"
                    r"likely|tentative(?:ly)?|preliminary|seems?)\b", re.I)
CAUSAL = re.compile(r"\b(caus(?:e|es|ed|ing)|leads? to|led to|results? in|resulted in|due to|because of|"
                    r"effects? of|impacts? (?:on|of)|improv(?:e|es|ed)|increas(?:e|es|ed)|"
                    r"reduc(?:e|es|ed)|drives?|drove)\b", re.I)
PROTOCOL = re.compile(r"\bprotocol\b.*\bno results\b", re.I)
NUMBER = re.compile(r"(?<![\w.])(?:\d[\d,]*(?:\.\d+)?|\.\d+)")


def norm(s):
    """Lower-case, NFKC (ligatures), unify quotes and dashes, join words broken
    across lines by a hyphen, drop soft hyphens, collapse whitespace."""
    s = unicodedata.normalize("NFKC", s or "").replace("­", "")
    s = re.sub(r"[‘’‚‛′]", "'", s)
    s = re.sub(r"[“”„‟″]", '"', s)
    s = re.sub(r"[‐-―−]", "-", s)
    s = re.sub(r"(\w)-\s*\n\s*(\w)", r"\1\2", s)
    return re.sub(r"\s+", " ", s).strip().lower()


def squash(s):
    """The comparison form of a text: normalised, then with whitespace, markdown
    emphasis marks (_ and *) and backslash escapes removed. Text taken from a web
    page keeps '_n_' and '\\[' where a reader quotes 'n' and '['; a PDF has line
    and column breaks. None of that is a wrong quote."""
    return re.sub(r"[\s_*\\]", "", norm(s))


def quote_found(quote, text_sq):
    """Every '...'-separated piece of the quote appears in the text, in order.
    text_sq must be squash(text)."""
    pos = 0
    for piece in re.split(r"\s*(?:\.\.\.|\u2026)\s*", norm(quote)):
        piece = squash(piece.strip(" .,;:"))
        if not piece:
            continue
        i = text_sq.find(piece, pos)
        if i < 0:
            return False
        pos = i + len(piece)
    return True


def paged(text):
    """(squashed text without page markers, [(start offset, page label)]). The label is
    "p. 105" when the marker carries the printed number, else "PDF p. 5"."""
    marks = list(PAGE_MARK.finditer(text))
    if not marks:
        return squash(text), []
    out, starts, n = [squash(text[:marks[0].start()])], [], 0
    n = len(out[0])
    for k, m in enumerate(marks):
        body = squash(text[m.end():marks[k + 1].start() if k + 1 < len(marks) else len(text)])
        starts.append((n, f"p. {m.group(2)}" if m.group(2) else f"PDF p. {m.group(1)}"))
        out.append(body)
        n += len(body)
    return "".join(out), starts


def page_of(quote, text_sq, starts):
    """The page label where the quote starts, or None."""
    piece = next((squash(x.strip(" .,;:")) for x in re.split(r"\s*(?:\.\.\.|\u2026)\s*", norm(quote)) if x.strip(" .,;:")), "")
    i = text_sq.find(piece) if piece else -1
    if i < 0 or not starts:
        return None
    label = None
    for at, lab in starts:
        if at <= i:
            label = lab
    return label


def context_of(quote, text, before=320, after=160):
    """The paper's text around a quote: '...before [QUOTE] after...', whole sentences where possible,
    or "" when the quote is not found. A quote can be exact and still mislead when its limit (in men
    only, at follow-up, in a sensitivity analysis) sits in the sentence next to it."""
    keep, idx = [], []
    for m in PAGE_MARK.finditer(text):
        text = text[:m.start()] + " " * (m.end() - m.start()) + text[m.end():]
    for i, ch in enumerate(text):
        for c in squash(ch):
            keep.append(c)
            idx.append(i)
    flat = "".join(keep)
    pieces = [squash(x.strip(" .,;:")) for x in re.split(r"\s*(?:\.\.\.|\u2026)\s*", norm(quote)) if x.strip(" .,;:")]
    if not pieces:
        return ""
    a = flat.find(pieces[0])
    b = flat.find(pieces[-1], a) if a >= 0 else -1
    if a < 0 or b < 0:
        return ""
    lo, hi = idx[a], idx[min(b + len(pieces[-1]), len(idx)) - 1] + 1
    left, right = text[max(0, lo - before):lo], text[hi:hi + after]
    m = re.search(r"(?<=[.!?])\s+(?=[A-Z\[*_])", left)           # start at a sentence, not mid-word
    left = left[m.end():] if m and len(left) - m.end() > 60 else left
    ends = [x.end() for x in re.finditer(r"[.!?](?=\s|$)", right)]
    right = right[:ends[-1]] if ends else right
    clean = lambda t: re.sub(r"\s+", " ", re.sub(r"!?\[([^\]]*)\]\([^)]*\)", r"\1", t)).strip()
    return f"{clean(left)} [QUOTE] {clean(right)}".strip()


def numbers(s):
    """Numbers as written, normalised only so the same value matches: '1,234' ->
    '1234', '.03' -> '0.03'. No rounding: 0.031 and 0.03 stay different."""
    out = set()
    for n in NUMBER.findall(s or ""):
        n = n.replace(",", "")
        out.add("0" + n if n.startswith(".") else n)
    return out


_ONES = dict(zip("zero one two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen sixteen "
                 "seventeen eighteen nineteen".split(), range(20)))
_TENS = dict(zip("twenty thirty forty fifty sixty seventy eighty ninety".split(), range(20, 100, 10)))


def spelled_numbers(s):
    """Numbers a quote spells out ("Twenty-nine older adults", "one hundred and five"), as digits,
    so a cell that writes 29 is not reported as a number the paper never gives."""
    out, total, live = set(), 0, False
    for w in re.findall(r"[a-z]+|[^\sa-z-]", (s or "").lower()) + ["."]:
        if w in _ONES or w in _TENS:
            v = _ONES.get(w, _TENS.get(w))
            if live and not (total % 100 == 0 and total or (w in _ONES and 0 < v < 10 and total % 100 >= 20 and total % 10 == 0)):
                out.add(str(total))
                total = 0
            total, live = total + v, True
        elif w == "hundred" and live and 0 < total < 10:
            total *= 100
        elif not (w == "and" and live and total and total % 100 == 0):
            if live:
                out.add(str(total))
            total, live = 0, False
    return out


def paper_text(papers_dir, p):
    keys = [k for k in (p.get("id"), clean_doi(p.get("doi")).replace("/", "_") if p.get("doi") else None) if k]
    try:
        names = os.listdir(papers_dir)
    except OSError:
        return None, None
    for k in keys:
        for name in names:
            base, ext = os.path.splitext(name)
            if ext.lower() in (".txt", ".md") and base.lower() == k.lower():
                path = os.path.join(papers_dir, name)
                return open(path, encoding="utf-8", errors="replace").read(), path
    return None, None


GROUP = re.compile(r"\b(?:in|among|for|of) (?:the |older |younger |adult )?(men|women|males|females|boys|girls|"
                   r"(?:\w+ )?(?:sub-?group|sub-?sample)s?)\b", re.I)


def missing_group(sentence, quotes, text):
    """A group ("in men") that the paper names in the two sentences before a quoted number, when
    neither the quote nor the cell sentence names it; else None. A hint for a person, not a proof."""
    nums = {n for n in numbers(sentence) if "." in n}
    for q in quotes:
        if not nums & numbers(q):
            continue
        before = context_of(q, text).split("[QUOTE]")[0]
        near = " ".join(re.split(r"(?<=[.!?])\s+", before.strip())[-2:])
        for m in GROUP.finditer(near):
            word = m.group(1).lower()
            stem = word.split()[-1].rstrip("s")
            if not re.search(rf"\b{re.escape(stem)}", (sentence + " " + q).lower()):
                return m.group(0)
    return None


def check(data, papers_dir):
    errors, warns = [], []
    for i, p in enumerate(data.get("papers") or [], 1):
        tag = f"paper {i} ({p.get('id') or (p.get('title') or 'untitled')[:30]})"
        ev = p.get("evidence") or {}
        if p.get("source_basis") not in BASES:
            warns.append(f"{tag}: no source_basis (full text / partial / abstract only)")
        quotes_all = []
        for f in TEXT_FIELDS:
            for item in ev.get(f) or []:
                quotes_all.append((f, item.get("q") if isinstance(item, dict) else str(item)))
        for kind in ("abstract_claims", "caveats"):          # the reader's exhaustive quote lists
            for item in p.get(kind) or []:
                quotes_all.append(("_" + kind, item.get("q") if isinstance(item, dict) else str(item)))
        over = p.get("overclaims") or []
        for oc in over:
            if oc.get("body") and oc.get("field") in TEXT_FIELDS:
                quotes_all.append((oc["field"], oc["body"]))
        text, path = paper_text(papers_dir, p) if (quotes_all or over) else (None, None)
        if quotes_all and text is None:
            errors.append(f"{tag}: no saved text in {papers_dir} named after its id or DOI; "
                          f"save the text that was read as <id>.txt")
        text_n, starts = paged(text) if text else (None, [])
        if text:
            p["text_notes"] = text_notes(text)
            for note in p["text_notes"]:
                warns.append(f"{tag}: {note}")
            for f in TEXT_FIELDS:
                for item in ev.get(f) or []:
                    if isinstance(item, dict) and starts:
                        pg = page_of(item.get("q") or "", text_n, starts)
                        if pg:
                            item["page"] = pg
        all_nums = set()
        for f, q in quotes_all:
            if f != "_abstract_claims":      # body quotes (columns and caveats) back a cell's numbers; the abstract's claims never do
                all_nums |= numbers(q) | spelled_numbers(q)
            if text_n is not None and not quote_found(q, text_n):
                errors.append(f"{tag} {f}: quote not found in {os.path.basename(path)}: \"{q[:90]}\"")
        for oc in over:
            a = oc.get("abstract") or ""
            if text_n is not None and a and not quote_found(a, text_n):
                errors.append(f"{tag}: overclaim's abstract quote not found in {os.path.basename(path)}: \"{a[:90]}\"")
            stray = numbers(a) - all_nums
            cell = p.get(oc.get("field")) or ""
            leaked = sorted(stray & numbers(cell))
            if leaked:
                errors.append(f"{tag} {oc.get('field')}: number(s) {', '.join(leaked)} come from the abstract's "
                              f"overclaim, not the body; write the body's figure")
        for f in TEXT_FIELDS:
            cell = (p.get(f) or "").strip()
            if not cell:
                continue
            qs = [q for ff, q in quotes_all if ff == f]
            if not qs:
                errors.append(f"{tag} {f}: filled cell has no quotes in evidence")
                continue
            from_abs = [it for it in ev.get(f) or [] if isinstance(it, dict) and "abstract" in (it.get("loc") or "").lower()]
            if from_abs and p.get("source_basis") == "full text" and f in ("results", "discussion") \
                    and not PROTOCOL.search(p.get("results") or ""):
                msg = (f"{tag} {f}: {len(from_abs)} of {len(ev[f])} quotes come from the abstract; "
                       f"quote the {'Results section' if f == 'results' else 'discussion or conclusion'} instead")
                (errors if f == "results" else warns).append(msg)
            missing = sorted(numbers(cell) - all_nums, key=lambda x: float(x))
            if missing:
                errors.append(f"{tag} {f}: number(s) {', '.join(missing)} in the cell are in none of the paper's quotes")
            if text and f == "results":
                for sent in split_sentences(cell):
                    g = missing_group(sent, qs, text)
                    if g:
                        warns.append(f'{tag} {f}: just before a quoted number the paper says "{g}", but the cell does not: '
                                     f'"{sent[:80]}"; check which group the number is for')
            joined = " ".join(qs)
            if HEDGES.search(joined) and not HEDGES.search(cell):
                h = HEDGES.search(joined).group(0)
                warns.append(f"{tag} {f}: the quote is hedged (\"{h}\") but the cell is not")
            for m in CAUSAL.finditer(cell):
                if not re.search(re.escape(m.group(0)), joined, re.I):
                    warns.append(f"{tag} {f}: causal wording \"{m.group(0)}\" is not in the quotes")
                    break
    return errors, warns


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("lrm")
    ap.add_argument("--papers", required=True, help="folder holding the saved text of each paper")
    ap.add_argument("--write", action="store_true", help="save page numbers and text notes to lrm.json")
    a = ap.parse_args(argv)
    try:
        data = scrub(json.load(open(a.lrm, encoding="utf-8")))
    except (OSError, json.JSONDecodeError) as e:
        print(f"Error: {e}", file=sys.stderr)
        return 1
    errors, warns = check(data, a.papers)
    if a.write:
        with open(a.lrm, "w", encoding="utf-8") as fh:
            json.dump(data, fh, ensure_ascii=False, indent=2)
    for w in warns:
        print("WARN:  " + w)
    for e in errors:
        print("ERROR: " + e)
    n = len(data.get("papers") or [])
    print(f"{'FAILED' if errors else 'OK'}: {n} papers, {len(errors)} errors, {len(warns)} warnings")
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
