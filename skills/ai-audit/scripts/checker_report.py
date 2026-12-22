#!/usr/bin/env python3
"""Split a Turnitin AI Writing Report PDF into flagged and unflagged sentences.

The report marks the sentences its detector scored as likely AI by drawing a
coloured box behind them. Reading those boxes by eye across ten pages is slow
and easy to get wrong, and the useful question is comparative: what do the
flagged sentences have in common that the unflagged ones lack? This script
recovers the two sets so that comparison can be made on the actual text.

Usage:
    python checker_report.py REPORT.pdf            # readable summary
    python checker_report.py REPORT.pdf --json     # machine-readable
    python checker_report.py OLD.pdf --compare NEW.pdf   # before and after
    python checker_report.py --self-test

Needs PyMuPDF (`pip install pymupdf`). The report itself is the student's
work: read it, don't copy it anywhere it wasn't asked to go.

What it can and cannot tell you:
- It reads the highlights the report drew. It does not re-score anything,
  and it cannot say why the detector flagged a sentence; Turnitin states its
  model is a trained classifier whose individual predictions are not
  explainable feature by feature.
- Tables, headings and the reference list are excluded, as Turnitin excludes
  them from scoring. Words inside tables are counted separately so they do
  not pose as "unflagged prose".
- Highlights are grouped by colour. Since August 2026 Turnitin draws one
  colour (cyan). Older reports used a second colour (purple) for text it
  judged AI-generated and then AI-paraphrased; any second colour is reported
  separately rather than guessed at.
- --compare matches sentences between two reports by shared wording. A
  sentence rewritten beyond recognition shows up as one removed and one
  added, so treat the counts as a guide, not a measurement.
"""

import argparse
import json
import re
import sys
from difflib import SequenceMatcher

CYAN = (0.32, 0.78, 0.86)
BOILERPLATE = re.compile(
    r"^(Page \d+ of \d+ - .*|Submission ID.*|trn:oid:.*|turnitin)$", re.I
)
SCORE = re.compile(r"(\*|\d{1,3})%\s+detected as AI", re.I)
SENT_END = re.compile(r"[.?!]['\")\]]*$")


def _is_highlight(fill, rect):
    """A highlight is a saturated fill about one text line tall.

    Rules out hyperlink underlines (1pt tall), table-header shading (pale)
    and grid lines (grey).
    """
    if not fill or not (6 <= rect.height <= 22) or rect.width < 3:
        return False
    return max(fill) - min(fill) >= 0.3


def _colour_name(fill):
    if all(abs(a - b) < 0.06 for a, b in zip(fill, CYAN)):
        return "cyan (AI-generated)"
    return "other " + "#%02x%02x%02x" % tuple(int(c * 255) for c in fill)


def extract(path):
    import pymupdf

    doc = pymupdf.open(path)
    header_text = "\n".join(doc[i].get_text() for i in range(min(2, doc.page_count)))
    m = SCORE.search(header_text)
    score = m.group(1) + "%" if m else None

    # Running headers and footers of the submission itself (course name,
    # page numbers) repeat on most pages; they are not prose.
    from collections import Counter
    seen = Counter()
    for page in doc:
        seen.update({l.strip() for l in page.get_text().splitlines() if l.strip()})
    running = {l for l, n in seen.items() if n >= max(3, doc.page_count // 2)}

    stream = []          # (word, colour or None)
    table_words = 0
    in_references = False
    for page in doc:
        text = page.get_text()
        if "AI Writing Submission" not in text and "detected as AI" not in text:
            if page.number < 2:
                continue  # cover page
        if "detected as AI" in text and page.number < 2:
            continue      # overview page
        hl = []
        for d in page.get_drawings():
            f = d.get("fill")
            if f and _is_highlight(f, d["rect"]):
                hl.append((d["rect"], tuple(round(c, 2) for c in f)))
        try:
            tables = [pymupdf.Rect(t.bbox) for t in page.find_tables().tables]
        except Exception:
            tables = []
        lines = {}
        for x0, y0, x1, y1, w, b, ln, wn in page.get_text("words"):
            lines.setdefault((b, ln), []).append((x0, y0, x1, y1, w))
        for key in sorted(lines):
            words = lines[key]
            line_text = " ".join(w[4] for w in words).strip()
            if (BOILERPLATE.match(line_text) or re.fullmatch(r"\d+", line_text)
                    or line_text in running):
                continue
            if re.fullmatch(r"References|Reference list|Bibliography", line_text, re.I):
                in_references = True
            if in_references:
                continue
            for x0, y0, x1, y1, w in words:
                r = pymupdf.Rect(x0, y0, x1, y1)
                c = pymupdf.Point((x0 + x1) / 2, (y0 + y1) / 2)
                if any(t.contains(c) for t in tables):
                    table_words += 1
                    continue
                colour = next((col for R, col in hl if R.contains(c)), None)
                stream.append((w, colour))

    sentences = []
    buf = []
    for w, colour in stream:
        buf.append((w, colour))
        if SENT_END.search(w) and len(buf) >= 4:
            sentences.append(buf)
            buf = []
    if buf:
        sentences.append(buf)

    out = []
    for s in sentences:
        cols = [c for _, c in s if c]
        flagged = len(cols) * 2 > len(s)
        colour = max(set(cols), key=cols.count) if flagged else None
        text = " ".join(w for w, _ in s)
        if len(s) < 6:  # headings and fragments that slipped through
            continue
        out.append({"text": text, "words": len(s), "flagged": flagged,
                    "colour": _colour_name(colour) if colour else None})
    return {"score": score, "sentences": out, "table_words_excluded": table_words}


def summarise(result):
    s = result["sentences"]
    flagged = [x for x in s if x["flagged"]]
    clean = [x for x in s if not x["flagged"]]
    lines = [f"Reported score: {result['score'] or 'not found'}",
             f"Prose sentences recovered: {len(s)} "
             f"({len(flagged)} highlighted, {len(clean)} not)",
             f"Words in tables, excluded: {result['table_words_excluded']}"]
    by_colour = {}
    for x in flagged:
        by_colour.setdefault(x["colour"], []).append(x)
    for colour, xs in by_colour.items():
        lines.append(f"\n## Highlighted: {colour} ({len(xs)})")
        lines += ["- " + x["text"] for x in xs]
    lines.append(f"\n## Not highlighted ({len(clean)})")
    lines += ["- " + x["text"] for x in clean]
    lines.append(
        "\nThis is a reading of the report's highlights, not a re-score. Compare "
        "the two lists for what the flagged sentences share; see "
        "references/ai-checkers.md for how to read the result.")
    return "\n".join(lines)


SAME, REWRITTEN = 0.95, 0.4   # word-level similarity
GROUPS = [
    ("rewritten_now_clear", "Rewritten, now clear"),
    ("rewritten_still_flagged", "Rewritten, still flagged"),
    ("rewritten_newly_flagged", "Rewritten, newly flagged"),
    ("rewritten_still_clear", "Rewritten, clear before and after"),
    ("same_now_clear", "Untouched, now clear (context changed)"),
    ("same_still_flagged", "Untouched, still flagged"),
    ("same_newly_flagged", "Untouched, newly flagged (context changed)"),
    ("same_still_clear", "Untouched, clear before and after"),
    ("removed_flagged", "Removed, was flagged"),
    ("removed_unflagged", "Removed, was never flagged"),
    ("added_flagged", "Added, flagged"),
    ("added_clear", "Added, clear"),
]


def _hidden(result):
    """1-19% shows as *% with no highlights, so 'unhighlighted' means nothing."""
    return (result["score"] or "").startswith("*")


def compare(old, new):
    """Match sentences one to one, closest pairs first, and group the result."""
    toks = [[re.findall(r"\w+", x["text"].lower()) for x in r["sentences"]]
            for r in (old, new)]
    pairs = []
    for i, a in enumerate(toks[0]):
        m = SequenceMatcher(None, autojunk=False)
        m.set_seq2(a)
        for j, b in enumerate(toks[1]):
            m.set_seq1(b)
            if m.real_quick_ratio() >= REWRITTEN and m.quick_ratio() >= REWRITTEN:
                ratio = m.ratio()
                if ratio >= REWRITTEN:
                    pairs.append((-ratio, abs(i - j), i, j))
    groups = {k: [] for k, _ in GROUPS}
    used_old, used_new = {}, set()
    for neg, _, i, j in sorted(pairs):
        if i not in used_old and j not in used_new:
            used_old[i] = (j, -neg)
            used_new.add(j)
    for i, x in enumerate(old["sentences"]):
        if i not in used_old:
            groups["removed_flagged" if x["flagged"] else "removed_unflagged"].append(
                {"text": x["text"]})
            continue
        j, ratio = used_old[i]
        y = new["sentences"][j]
        kind = "same" if ratio >= SAME else "rewritten"
        state = {(1, 1): "still_flagged", (1, 0): "now_clear",
                 (0, 1): "newly_flagged", (0, 0): "still_clear"}[
                     (int(x["flagged"]), int(y["flagged"]))]
        item = {"text": y["text"]}
        if kind == "rewritten":
            item["was"] = x["text"]
        groups[f"{kind}_{state}"].append(item)
    for j, y in enumerate(new["sentences"]):
        if j not in used_new:
            groups["added_flagged" if y["flagged"] else "added_clear"].append(
                {"text": y["text"]})
    return {"old_score": old["score"], "new_score": new["score"],
            "highlights_hidden": _hidden(old) or _hidden(new), "groups": groups}


def summarise_compare(d):
    g = d["groups"]
    lines = [f"Reported score: {d['old_score'] or 'not found'} -> "
             f"{d['new_score'] or 'not found'}"]
    lost = g["removed_unflagged"]
    if d["highlights_hidden"]:
        lines.append(
            "\nOne report scored 1-19% (*%), so its highlights are hidden. "
            "Which sentences changed state cannot be read from it; only the "
            "wording changes are listed.")
        shown = [("Rewritten", [x for k in g if k.startswith("rewritten") for x in g[k]]),
                 ("Removed", g["removed_flagged"] + lost),
                 ("Added", g["added_flagged"] + g["added_clear"])]
    else:
        shown = [(label, g[k]) for k, label in GROUPS if k != "removed_unflagged"]
        lines.append("")
        lines += [f"{len(g[k]):4d}  {label}" for k, label in GROUPS]
        if lost:
            lines.append(
                f"\n## CHECK FIRST: {len(lost)} sentence(s) removed that were "
                "never flagged\nCutting these cannot have lowered the score, and may "
                "have cost the piece evidence or argument.")
            lines += ["- " + x["text"] for x in lost]
    for label, xs in shown:
        if not xs or label.startswith("Untouched, clear"):
            continue
        lines.append(f"\n## {label} ({len(xs)})")
        for x in xs:
            lines.append("- " + x["text"])
            if "was" in x:
                lines.append("    was: " + x["was"])
    lines.append(
        "\nCounts are this script's sentence matching, not Turnitin's. A lower "
        "score is not proof the piece got better: check what was removed.")
    return "\n".join(lines)


def _test_report(path, score, sentences):
    """Draw a two-page stand-in for a report. sentences: [(text, flagged)]."""
    import pymupdf

    doc = pymupdf.open()
    doc.new_page().insert_text((72, 60), f"{score} detected as AI")
    p = doc.new_page()
    p.insert_text((72, 40), "Page 2 of 2 - AI Writing Submission")
    y = 102
    for text, flagged in sentences:
        if flagged:
            p.draw_rect(pymupdf.Rect(70, y - 10, 500, y + 2), color=None, fill=CYAN)
        p.insert_text((72, y), text, fontsize=9)
        y += 28
    # A hyperlink underline: saturated, but too thin to be a highlight.
    p.draw_rect(pymupdf.Rect(70, y, 400, y + 1), color=None, fill=(0.02, 0.39, 0.76))
    doc.save(path)


def self_test():
    import os
    import tempfile

    generic = "Innovation drives success in every modern market today."
    own = "Our churn rose from 1.9% to 2.4% in Q3, which I did not expect."
    dropped = "Only four of the nine clinics replied, so treat this as a hint."
    before = [
        (generic, True), (own, False), (dropped, False),
        ("A rota is a schedule that assigns staff to each working shift.", True),
        ("Several further measures could be considered by managers later.", True),
        ("Parking near the clinic was the complaint we heard most often.", False),
    ]
    after = [
        (generic, True), (own, False),
        ("A rota is a schedule that our two nurses redraw every Friday.", False),
        ("Parking near the clinic was the complaint we heard most often.", True),
        ("The night shift costs more because agency cover is billed hourly.", False),
    ]
    with tempfile.TemporaryDirectory() as tmp:
        a, b, c = (os.path.join(tmp, n) for n in ("a.pdf", "b.pdf", "c.pdf"))
        _test_report(a, "45%", before)
        _test_report(b, "30%", after)
        _test_report(c, "*%", [(t, False) for t, _ in after])
        r, r2, hidden = extract(a), extract(b), extract(c)
    d = compare(r, r2)
    texts = {k: [x["text"] for x in v] for k, v in d["groups"].items()}
    report = summarise_compare(d)
    hidden_report = summarise_compare(compare(r, hidden))
    checks = [
        ("score read", r["score"] == "45%"),
        ("all sentences recovered", len(r["sentences"]) == 6),
        ("cyan sentence flagged", r["sentences"][0]["flagged"]
         and r["sentences"][0]["colour"].startswith("cyan")),
        ("plain sentence not flagged", not r["sentences"][1]["flagged"]),
        ("compare: untouched, still flagged", texts["same_still_flagged"] == [generic]),
        ("compare: rewritten, now clear", len(texts["rewritten_now_clear"]) == 1
         and texts["rewritten_now_clear"][0].startswith("A rota")),
        ("compare: untouched, newly flagged", len(texts["same_newly_flagged"]) == 1
         and texts["same_newly_flagged"][0].startswith("Parking")),
        ("compare: removed though never flagged", texts["removed_unflagged"] == [dropped]),
        ("compare: removed, was flagged", len(texts["removed_flagged"]) == 1),
        ("compare: added", len(texts["added_clear"]) == 1),
        ("compare: every sentence counted once",
         sum(len(v) for k, v in d["groups"].items() if not k.startswith("added")) == 6
         and sum(len(v) for k, v in d["groups"].items()
                 if not k.startswith("removed")) == 5),
        ("compare: warns about lost unflagged text", "never flagged" in report
         and dropped in report),
        ("compare: hidden highlights not read as clear",
         "highlights are hidden" in hidden_report
         and "now clear" not in hidden_report),
    ]
    failed = 0
    for name, ok in checks:
        print(f"[{'ok' if ok else 'FAIL'}] {name}")
        failed += not ok
    print("\nAll checks passed." if not failed else f"\n{failed} check(s) failed.")
    return 1 if failed else 0


def main():
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("pdf", nargs="?")
    ap.add_argument("--compare", metavar="NEW_PDF",
                    help="a later report on a revised draft of the same work")
    ap.add_argument("--json", action="store_true")
    ap.add_argument("--self-test", action="store_true")
    args = ap.parse_args()
    try:
        import pymupdf  # noqa: F401
    except ImportError:
        sys.exit("PyMuPDF is needed: pip install pymupdf")
    if args.self_test:
        sys.exit(self_test())
    if not args.pdf:
        ap.error("give a report PDF, or --self-test")
    result = extract(args.pdf)
    if args.compare:
        d = compare(result, extract(args.compare))
        print(json.dumps(d, indent=2) if args.json else summarise_compare(d))
        return
    print(json.dumps(result, indent=2) if args.json else summarise(result))


if __name__ == "__main__":
    main()
