#!/usr/bin/env python3
"""Split a Turnitin AI Writing Report PDF into flagged and unflagged sentences.

The report marks the sentences its detector scored as likely AI by drawing a
coloured box behind them. Reading those boxes by eye across ten pages is slow
and easy to get wrong, and the useful question is comparative: what do the
flagged sentences have in common that the unflagged ones lack? This script
recovers the two sets, in document order, so that comparison can be made on
the actual text. Order matters: Turnitin scores each sentence in the context
of its neighbours, and highlights tend to fall in blocks of several sentences.
A block is one run of consecutive sentences that share a state.

Usage:
    python checker_report.py REPORT.pdf            # blocks in document order
    python checker_report.py REPORT.pdf --json     # machine-readable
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
"""

import argparse
import json
import re
import sys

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
        out.append({"n": len(out) + 1, "text": text, "words": len(s),
                    "flagged": flagged,
                    "colour": _colour_name(colour) if colour else None})
    blocks = find_blocks(out)
    return {"score": score, "sentences": out, "blocks": blocks,
            "structure": structure(out, blocks),
            "table_words_excluded": table_words}


def find_blocks(sentences):
    """Runs of consecutive sentences that share a highlight state."""
    blocks = []
    for x in sentences:
        if blocks and blocks[-1]["flagged"] == x["flagged"]:
            blocks[-1]["end"] = x["n"]
        else:
            blocks.append({"flagged": x["flagged"], "start": x["n"], "end": x["n"]})
    for b in blocks:
        b["sentences"] = b["end"] - b["start"] + 1
    return blocks


def structure(sentences, blocks):
    """How the highlights fall: in blocks, or scattered sentence by sentence."""
    sizes = sorted(b["sentences"] for b in blocks if b["flagged"])
    flagged = sum(sizes)
    return {
        "highlighted_sentences": flagged,
        "highlighted_blocks": len(sizes),
        "longest_block": sizes[-1] if sizes else 0,
        "median_block": sizes[len(sizes) // 2] if sizes else 0,
        "isolated_highlighted": sizes.count(1),
        "share_in_blocks_of_3_plus":
            round(100 * sum(n for n in sizes if n >= 3) / flagged) if flagged else 0,
    }


def summarise(result):
    s = result["sentences"]
    st = result["structure"]
    lines = [f"Reported score: {result['score'] or 'not found'}",
             f"Prose sentences recovered: {len(s)} "
             f"({st['highlighted_sentences']} highlighted, "
             f"{len(s) - st['highlighted_sentences']} not)",
             f"Words in tables, excluded: {result['table_words_excluded']}"]
    if st["highlighted_blocks"]:
        lines.append(
            f"Highlighted blocks: {st['highlighted_blocks']} "
            f"(median {st['median_block']} sentences, longest {st['longest_block']}); "
            f"{st['share_in_blocks_of_3_plus']}% of highlighted sentences sit in "
            f"blocks of 3 or more; standing alone: {st['isolated_highlighted']}")
    by_n = {x["n"]: x for x in s}
    for i, b in enumerate(result["blocks"], 1):
        first = by_n[b["start"]]
        state = (f"HIGHLIGHTED, {first['colour']}" if b["flagged"]
                 else "not highlighted")
        span = (f"sentence {b['start']}" if b["start"] == b["end"]
                else f"sentences {b['start']}-{b['end']}")
        lines.append(f"\n## Block {i}: {state} ({span})")
        lines += [f"{n}. {by_n[n]['text']}" for n in range(b["start"], b["end"] + 1)]
    lines.append(
        "\nThis is a reading of the report's highlights, not a re-score. Read the "
        "blocks first: what kind of passage each one is, and where a block "
        "starts and stops. See references/ai-checkers.md and "
        "references/observed-structures.md for how to read the result.")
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

    sentences = [
        ("Innovation drives success in every modern market today.", True),
        ("A rota is a schedule that assigns staff to each working shift.", True),
        ("Several further measures could be considered by managers later.", True),
        ("Our churn rose from 1.9% to 2.4% in Q3, which I did not expect.", False),
        ("Only four of the nine clinics replied, so treat this as a hint.", False),
        ("Overall, these points show that planning matters a great deal.", True),
        ("Parking near the clinic was the complaint we heard most often.", False),
    ]
    with tempfile.TemporaryDirectory() as tmp:
        path = os.path.join(tmp, "report.pdf")
        _test_report(path, "45%", sentences)
        r = extract(path)
    st = r["structure"]
    report = summarise(r)
    checks = [
        ("score read", r["score"] == "45%"),
        ("all sentences recovered", len(r["sentences"]) == 7),
        ("cyan sentence flagged", r["sentences"][0]["flagged"]
         and r["sentences"][0]["colour"].startswith("cyan")),
        ("plain sentence not flagged", not r["sentences"][3]["flagged"]),
        ("sentences numbered in order", [x["n"] for x in r["sentences"]] == list(range(1, 8))),
        ("blocks alternate in document order",
         [(b["flagged"], b["start"], b["end"]) for b in r["blocks"]]
         == [(True, 1, 3), (False, 4, 5), (True, 6, 6), (False, 7, 7)]),
        ("two highlighted blocks, longest 3", st["highlighted_blocks"] == 2
         and st["longest_block"] == 3),
        ("one isolated highlighted sentence", st["isolated_highlighted"] == 1),
        ("three of four highlighted sentences in blocks of 3+",
         st["share_in_blocks_of_3_plus"] == 75),
        ("single-sentence block named as one sentence",
         "(sentence 6)" in report and "6-6" not in report),
        ("summary lists blocks in order", report.index("Block 1: HIGHLIGHTED")
         < report.index("Block 2: not highlighted") < report.index("Block 3: HIGHLIGHTED")),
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
    print(json.dumps(result, indent=2) if args.json else summarise(result))


if __name__ == "__main__":
    main()
