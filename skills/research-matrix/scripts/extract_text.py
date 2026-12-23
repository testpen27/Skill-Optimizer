#!/usr/bin/env python3
"""Save a paper's text for the reader, with page markers, and say what is unreadable.

    python3 extract_text.py paper.pdf --id tan2024 --out papers/
    python3 extract_text.py papers/tan2024.txt            # only check a saved text

From a PDF it writes papers/<id>.txt with a line "[[page 5, printed 105]]" at the
start of each page. "page" is the position in the PDF; "printed" is the number
printed on the page, given only when the same offset holds on most pages (it is
never guessed). check_evidence.py --write turns the markers into page numbers on
every quote. Uses pdftotext (poppler) if present, else pdfplumber or pypdf.

It then reports, for any saved text:
  - pages with almost no text (a scan or a figure page: OCR it or look at it);
  - tables whose numbers did not survive (only the caption, or an image): the
    reader must not quote numbers from them;
  - signs that this is a preprint or accepted manuscript, not the published
    version (its pages and sometimes its findings differ from the published one).
Exit code 1 when a PDF gives no text at all (damaged, or a scan). Exit code 0 even with findings: they are notes for the reader and the Summary sheet.
"""

import argparse
import os
import re
import shutil
import subprocess
import sys
from collections import Counter

PAGE_MARK = re.compile(r"\[\[page (\d+)(?:, printed (\d+))?\]\]")
CAPTION = re.compile(r"^[^\w\n]*(Table|TABLE|Jadual|JADUAL)\s+([A-Z]?\d+[A-Za-z]?|[IVX]+)\b", re.M)
NEXT_BLOCK = re.compile(r"^[^\w\n]*(?:Table|TABLE|Jadual|JADUAL|Figure|FIGURE|Fig\.|Rajah)\s+(?:[A-Z]?\d+|[IVX]+)\b|^#{1,4} |\[\[page ", re.M)
VERSION = re.compile(r"accepted manuscript|author(?:'s)? (?:accepted )?manuscript|post-?print|\bpre-?print\b|"
                     r"not (?:yet )?(?:been )?peer[- ]reviewed|arXiv:\d{4}\.\d+|\b(?:bio|med)Rxiv\b|SSRN", re.I)
MIN_PAGE_CHARS = 100
MIN_TABLE_NUMBERS = 4


def pdf_pages(path):
    """[text of page 1, text of page 2, ...] or raise RuntimeError."""
    if shutil.which("pdftotext"):
        r = subprocess.run(["pdftotext", "-enc", "UTF-8", path, "-"], capture_output=True)
        if r.returncode == 0:
            pages = r.stdout.decode("utf-8", "replace").split("\f")
            return pages[:-1] if pages and not pages[-1].strip() else pages
    try:
        import pdfplumber
        with pdfplumber.open(path) as pdf:
            return [p.extract_text() or "" for p in pdf.pages]
    except ImportError:
        pass
    try:
        from pypdf import PdfReader
        return [p.extract_text() or "" for p in PdfReader(path).pages]
    except ImportError:
        raise RuntimeError("no PDF reader found; install poppler-utils, pdfplumber or pypdf")


def printed_offset(pages):
    """printed page number minus PDF position, if one offset holds on most pages; else None."""
    votes = Counter()
    for i, t in enumerate(pages, 1):
        lines = [x.strip() for x in t.splitlines() if x.strip()]
        nums = set()
        for x in lines[:3] + lines[-3:]:
            if len(x) <= 120:
                nums |= {int(n) for n in re.findall(r"(?<![\d.,/:(-])\d{1,5}(?![\d.,/:)%-])", x)}
        votes.update({n - i for n in nums if not 1900 <= n <= 2100})
    if not votes:
        return None
    off, n = votes.most_common(1)[0]
    return off if n >= 3 and n >= 0.6 * len(pages) else None


def with_markers(pages):
    off = printed_offset(pages)
    out = []
    for i, t in enumerate(pages, 1):
        printed = f", printed {i + off}" if off is not None and i + off > 0 else ""
        out.append(f"[[page {i}{printed}]]\n{t.strip()}\n")
    return "\n".join(out)


def unreadable_tables(text):
    """Table labels whose caption is not followed by the table's numbers anywhere in the text."""
    ok, seen = set(), []
    for m in CAPTION.finditer(text):
        label = m.group(2)
        start = text.find("\n", m.end())
        start = len(text) if start < 0 else start
        nxt = NEXT_BLOCK.search(text, start + 1)
        end = min(nxt.start() if nxt else len(text), start + 2500)
        body = re.sub(r"!\[[^\]]*\]\([^)]*\)|\]\([^)]*\)|https?://\S+", " ", text[start:end])
        if label not in seen:
            seen.append(label)
        rows = [x for x in body.splitlines() if len(re.findall(r"(?<![\w.])[−–-]?\d*\.?\d+", x)) and len(x.split()) < 40]
        cells = sum(len(re.findall(r"(?<![\w.])[−–-]?\d*\.?\d+", x)) for x in rows)
        if cells >= MIN_TABLE_NUMBERS or len([x for x in body.splitlines() if x.count("|") >= 3]) >= 3:
            ok.add(label)          # its numbers, or a text table's rows, are there
    return [x for x in seen if x not in ok]


def text_notes(text):
    """Short notes about a saved text, for the Summary sheet and the reader."""
    notes = []
    marks = list(PAGE_MARK.finditer(text))
    if marks:
        low = [m.group(1) for k, m in enumerate(marks)
               if len(text[m.end():marks[k + 1].start() if k + 1 < len(marks) else len(text)].strip()) < MIN_PAGE_CHARS]
        if low:
            notes.append(f"no readable text on PDF page(s) {', '.join(low)} (scan or figure)")
    bad = unreadable_tables(text)
    if bad:
        notes.append(f"numbers of table(s) {', '.join(bad)} could not be read")
    v = VERSION.search(text[:4000])
    if v:
        notes.append(f'the text read may not be the published version (it says "{v.group(0)}")')
    return notes


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("file", help="a PDF, or a saved .txt/.md to check only")
    ap.add_argument("--id", help="the paper's id in lrm.json; names the saved file")
    ap.add_argument("--out", default="papers")
    a = ap.parse_args(argv)
    try:
        if a.file.lower().endswith(".pdf"):
            if not a.id:
                print("Error: give --id, the paper's id in lrm.json", file=sys.stderr)
                return 1
            pages = pdf_pages(a.file)
            if not any(t.strip() for t in pages):
                raise RuntimeError(f"no text could be read from {a.file} ({len(pages)} pages): the file is damaged or a "
                                   f"scan. Ask for another copy, or OCR it, before reading")
            text = with_markers(pages)
            os.makedirs(a.out, exist_ok=True)
            path = os.path.join(a.out, a.id + ".txt")
            with open(path, "w", encoding="utf-8") as fh:
                fh.write(text)
            off = printed_offset(pages)
            print(f"wrote {path}: {len(pages)} pages, {len(text.split())} words, "
                  + (f"printed page numbers found (page 1 is {1 + off})" if off is not None else "no printed page numbers found"))
        else:
            text = open(a.file, encoding="utf-8", errors="replace").read()
    except (OSError, RuntimeError) as e:
        print(f"Error: {e}", file=sys.stderr)
        return 1
    for n in text_notes(text):
        print("NOTE: " + n)
    return 0


if __name__ == "__main__":
    sys.exit(main())
