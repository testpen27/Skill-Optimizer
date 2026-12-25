#!/usr/bin/env python3
"""
verify_report.py — check a rendered report before it is delivered.

USAGE:
    python3 verify_report.py <data.json> <report.pdf> [--png-dir DIR]

Covers step 8 of the skill. A PDF that renders without an error can still be
wrong, and these are the faults that have actually shipped: links that point
nowhere, arrows that show as empty boxes, a comparison of rates with different
denominators, a table off the page edge, findings with no number in them.

Checks the data file:
  - every [[text|ref]] link names a table or chart id that exists;
  - section sizes match the spec (3-5 KPI cards, 3-5 findings, 3-6 charts,
    3-6 recommendations) and the glossary is filled in;
  - each finding and recommendation cites a figure and links to its source;
  - benchmark charts state both denominators, and benchmark sources carry a year;
  - the writing rules in references/report-spec.md (filler phrases, long sentences).

Checks the PDF:
  - every internal link lands on a real page;
  - symbol fonts are embedded, no text past the page margins;
  - the glossary is the last section; no page is nearly empty.

With --png-dir it also saves one PNG per page. Look at them: layout faults such
as overlapping chart labels are only visible to the eye.

Exit status is 1 if any ERROR is reported. A WARN is a judgment call: fix it or
be able to say why it stands.
"""

import argparse
import json
import re
import subprocess
import sys
from pathlib import Path

LINK_RE = re.compile(r"\[\[(.*?)\|(.*?)\]\]")
FILLER = [
    "it is worth noting", "it's worth noting", "it should be noted", "it is important to note",
    "in order to", "going forward", "moving forward", "leverage", "utilize", "robust",
    "holistic", "synergy", "deep dive", "at the end of the day", "needless to say",
    "as we can see", "interestingly", "notably", "overall,", "in conclusion", "in summary",
    "plays a crucial role", "a testament to", "landscape", "delve",
]
MAX_SENTENCE_WORDS = 35

errors, warnings, passed = [], [], []


def err(msg): errors.append(msg)
def warn(msg): warnings.append(msg)
def ok(msg): passed.append(msg)


def plain(text: str) -> str:
    return LINK_RE.sub(lambda m: m.group(1), text or "")


def check_data(data: dict):
    ids = {data["performance_table"]["id"]}
    if data.get("segment_table"):
        ids.add(data["segment_table"]["id"])
    ids |= {c["id"] for c in data.get("charts", [])}

    prose = {"summary": [data.get("summary", "")],
             "finding": data.get("findings", []),
             "analysis": data.get("analysis_paragraphs", []),
             "recommendation": [r.get("body", "") for r in data.get("recommendations", [])],
             "chart takeaway": [c.get("takeaway", "") for c in data.get("charts", [])]}

    bad_refs = sorted({ref for texts in prose.values() for t in texts
                       for _, ref in LINK_RE.findall(t or "") if ref not in ids})
    if bad_refs:
        err(f"links point to ids that do not exist: {bad_refs}. Known ids: {sorted(ids)}")
    else:
        ok("every [[link|ref]] names an existing table or chart")

    for name, items, lo, hi in [("KPI cards", data.get("kpis", []), 3, 5),
                                ("findings", data.get("findings", []), 3, 5),
                                ("charts", data.get("charts", []), 3, 6),
                                ("recommendations", data.get("recommendations", []), 3, 6)]:
        if not lo <= len(items) <= hi:
            warn(f"{len(items)} {name}; the spec asks for {lo}-{hi}")
    if not (data.get("summary") or "").strip():
        warn('no "summary": the executive summary opens without its bottom-line paragraph')

    for kind in ("finding", "recommendation"):
        for i, text in enumerate(prose[kind], 1):
            if not re.search(r"\d", plain(text)):
                warn(f"{kind} {i} cites no figure")
            if not LINK_RE.search(text or ""):
                warn(f"{kind} {i} has no link to the table or exhibit behind it")

    for c in data.get("charts", []):
        if c.get("type") == "benchmark" and not (c.get("account_basis") and c.get("benchmark_basis")):
            err(f"benchmark chart '{c['id']}' lacks account_basis/benchmark_basis, so a "
                "mismatch of denominators cannot be shown")
        if c.get("type") == "trend":
            n = len(c.get("labels", []))
            for s in c.get("series", []):
                if len(s.get("values", [])) != n:
                    err(f"chart '{c['id']}' series '{s.get('name')}' has "
                        f"{len(s.get('values', []))} values for {n} labels")
            if any(v is None for s in c.get("series", []) for v in s.get("values", [])) \
                    and not c.get("missing_labels"):
                warn(f"chart '{c['id']}' has gaps but no missing_labels, so they are not shaded")

    g = data.get("glossary", {})
    for part in ("definitions", "formulas", "benchmark_sources", "data_notes"):
        if not g.get(part):
            (warn if part == "benchmark_sources" else err)(f"glossary.{part} is empty")
    for b in g.get("benchmark_sources", []):
        if not re.search(r"20\d\d", b.get("source", "")):
            err(f"benchmark source for '{b.get('metric')}' has no year: {b.get('source')!r}")

    for cell in (c for row in data["performance_table"]["rows"] for c in row):
        value = cell.get("value", "") if isinstance(cell, dict) else str(cell)
        if re.search(r"\d\s*/\s*day|per day", value) and "total" in value:
            warn(f"table cell {value!r} packs total and per-day into one line; "
                 'put the per-day rate in "sub"')
            break

    for kind, texts in prose.items():
        for i, text in enumerate(texts, 1):
            p = plain(text)
            for phrase in FILLER:
                if phrase in p.lower():
                    warn(f'{kind} {i}: filler "{phrase.strip(",")}". Say the fact instead.')
            for sentence in re.split(r"(?<=[.!?])\s+", p):
                n = len(sentence.split())
                if n > MAX_SENTENCE_WORDS:
                    warn(f"{kind} {i}: a {n}-word sentence (limit {MAX_SENTENCE_WORDS}): "
                         f'"{sentence[:60]}..."')
    if data.get("meta", {}).get("account_name", "").strip().lower() in {"", "page", "account", "channel"}:
        warn("meta.account_name is a placeholder; ask for the account's name")


def check_pdf(pdf_path: Path, png_dir):
    from pypdf import PdfReader
    reader = PdfReader(str(pdf_path))
    n_pages = len(reader.pages)
    page_ids = {p.indirect_reference.idnum: i for i, p in enumerate(reader.pages)}
    dests = reader.named_destinations

    links = broken = 0
    for page in reader.pages:
        for annot in page.get("/Annots") or []:
            a = annot.get_object()
            if a.get("/Subtype") != "/Link":
                continue
            dest = a.get("/Dest")
            if dest is None and "/A" in a:
                dest = a["/A"].get("/D")
            if dest is None:
                continue
            links += 1
            if isinstance(dest, (str, bytes)):
                target = dests.get(dest if isinstance(dest, str) else dest.decode())
                page_ref = getattr(target, "page", None) if target is not None else None
            else:
                page_ref = dest[0]
            idnum = getattr(page_ref, "idnum", None)
            if idnum not in page_ids:
                broken += 1
    if broken:
        err(f"{broken} of {links} internal links do not land on a page")
    else:
        ok(f"all {links} internal links resolve")

    texts = [p.extract_text() or "" for p in reader.pages]
    # Arrows and symbols drawn in a font that is not embedded show as empty
    # boxes in viewers that lack that font.
    loose = set()
    for page in reader.pages:
        for font in ((page.get("/Resources") or {}).get("/Font") or {}).values():
            f = font.get_object()
            name = str(f.get("/BaseFont", "")).lstrip("/")
            if name in {"ZapfDingbats", "Symbol"} and "/FontDescriptor" not in f:
                loose.add(name)
    if loose:
        err(f"symbols are drawn in {sorted(loose)}, which is not embedded: arrows can show "
            "as empty boxes. Render with the current generate_report.py.")
    else:
        ok("symbol fonts are embedded")
    last_heading_page = max((i for i, t in enumerate(texts) if "Glossary" in t), default=None)
    if last_heading_page is None:
        err("no Glossary section found")
    elif any(h in t for t in texts[last_heading_page + 1:] for h in ("Recommendations", "Analysis\n")):
        err("a section follows the Glossary; it must be last")
    else:
        ok("glossary is the last section")

    for i, page in enumerate(reader.pages):
        has_image = bool((page.get("/Resources") or {}).get("/XObject"))
        if len(texts[i].split()) < (110 if i == n_pages - 1 else 60) and not has_image:
            last = " It is the last page: trim the data notes or definitions by a few lines." \
                if i == n_pages - 1 else ""
            warn(f"page {i + 1} is nearly empty ({len(texts[i].split())} words, no chart).{last}")

    # Text past the margins: pdftotext -bbox gives each word's box in points.
    try:
        out = subprocess.run(["pdftotext", "-bbox", str(pdf_path), "-"],
                             capture_output=True, text=True, timeout=60).stdout
        width = float(re.search(r'<page width="([\d.]+)"', out).group(1))
        over = [m.group(2) for m in re.finditer(r'xMax="([\d.]+)"[^>]*>([^<]*)<', out)
                if float(m.group(1)) > width - 36]
        if over:
            err(f"text runs past the right margin: {over[:5]}")
        else:
            ok("no text past the page margin")
    except Exception as e:  # poppler missing: say so rather than pass silently
        warn(f"margin check skipped ({type(e).__name__}); install poppler-utils or check by eye")

    ok(f"{n_pages} pages")
    if png_dir:
        png_dir.mkdir(parents=True, exist_ok=True)
        try:
            subprocess.run(["pdftoppm", "-r", "80", "-png", str(pdf_path), str(png_dir / "page")],
                           check=True, timeout=120)
            print(f"Page images: {png_dir}/page-*.png  (look at each one)")
        except Exception:
            try:
                from pdf2image import convert_from_path
                for i, im in enumerate(convert_from_path(str(pdf_path), dpi=80), 1):
                    im.save(png_dir / f"page-{i}.png")
                print(f"Page images: {png_dir}/page-*.png  (look at each one)")
            except Exception as e:
                warn(f"could not render page images ({type(e).__name__}); open the PDF and look")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("data_json")
    ap.add_argument("report_pdf")
    ap.add_argument("--png-dir")
    args = ap.parse_args()

    check_data(json.loads(Path(args.data_json).read_text()))
    # Absolute paths: a file name beginning with "-" must not be read as an
    # option by the poppler tools this script calls.
    check_pdf(Path(args.report_pdf).resolve(),
              Path(args.png_dir).resolve() if args.png_dir else None)

    for m in passed:
        print(f"  ok     {m}")
    for m in warnings:
        print(f"  WARN   {m}")
    for m in errors:
        print(f"  ERROR  {m}")
    print(f"\n{len(errors)} error(s), {len(warnings)} warning(s)")
    sys.exit(1 if errors else 0)


if __name__ == "__main__":
    main()
