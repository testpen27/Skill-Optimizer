#!/usr/bin/env python3
"""Render a report spec (from analyze.py, or written by hand) as APA 7 tables.

    python3 build_report.py results.json --docx report.docx --xlsx tables.xlsx \
        --md report.md --html report.html [--lang ms] [--prefix 4.] [--tables-only]

Spec: {"title": ..., "blocks": [ ... ]} where a block is one of
    {"type": "title" | "heading" | "paragraph", "text": "..."}
    {"type": "table", "title": "...", "columns": [{"label": "...", "align": "left"}, ...],
     "spanners": [{"label": "...", "from": 1, "to": 2}],        # optional, 0-based columns
     "rows": [["cell", ...], {"section": "Subheading"}, ...],
     "notes": {"general": "...", "specific": ["..."], "probability": "..."}}

Inline markup in any text: <i>M</i> italic, <sup>a</sup>, <sub>s</sub>.
In paragraphs, {T1} is the first table of the current section and {TN} the last.

APA 7 layout: bold table number, italic title-case title on the next line,
horizontal rules only (top, under the column heads, bottom), notes below in
the order general, specific, probability. --lang ms prints "Jadual" / "Nota".
--prefix 4. numbers tables 4.1, 4.2 (thesis chapter style).
"""
import argparse
import html as html_mod
import json
import re
import sys
from pathlib import Path

PAGE_W = 6.27  # inches of text width on A4 with 1-inch margins
WORDS = {"en": {"table": "Table", "note": "Note."}, "ms": {"table": "Jadual", "note": "Nota."}}
TAG = re.compile(r"<(/?)(i|sup|sub)>")


def segments(text):
    """Split marked-up text into (text, italic, vertical) runs."""
    out, state, pos = [], {"i": False, "sup": False, "sub": False}, 0
    for m in TAG.finditer(text):
        if m.start() > pos:
            out.append((text[pos:m.start()], state["i"], "sup" if state["sup"] else "sub" if state["sub"] else None))
        state[m.group(2)] = not m.group(1)
        pos = m.end()
    if pos < len(text):
        out.append((text[pos:], state["i"], "sup" if state["sup"] else "sub" if state["sub"] else None))
    return out


def plain(text):
    return TAG.sub("", text)


def number_blocks(spec, prefix, start):
    """Assign table numbers and resolve {T1}/{TN} in paragraphs."""
    blocks = spec["blocks"]
    n = start - 1
    section = []
    pending = []

    def flush():
        if not section:
            return
        for p in pending:
            p["text"] = p["text"].replace("{T1}", section[0]).replace("{TN}", section[-1])
            if section[0] == section[-1]:
                p["text"] = p["text"].replace(f"Tables {section[0]}–{section[-1]}", f"Table {section[0]}")

    for b in blocks:
        if b["type"] == "heading":
            flush()
            section, pending = [], []
        elif b["type"] == "table":
            n += 1
            b["number"] = f"{prefix}{n}"
            section.append(b["number"])
        elif b["type"] == "paragraph":
            pending.append(b)
    flush()
    return blocks


def note_lines(t, words):
    notes = t.get("notes") or {}
    lines = []
    if notes.get("general"):
        lines.append(f"<i>{words['note']}</i> {notes['general']}")
    for s in notes.get("specific") or []:
        lines.append(s)
    if notes.get("probability"):
        lines.append(notes["probability"])
    return lines


# ----------------------------------------------------------------- docx


def to_docx(blocks, path, words, tables_only, font, size):
    try:
        from docx import Document
        from docx.enum.table import WD_TABLE_ALIGNMENT
        from docx.enum.text import WD_ALIGN_PARAGRAPH
        from docx.oxml import OxmlElement
        from docx.oxml.ns import qn
        from docx.shared import Inches, Mm, Pt
    except ImportError:
        sys.exit("python-docx is missing. Run: pip install python-docx")

    doc = Document()
    st = doc.styles["Normal"]
    st.font.name = font
    st.font.size = Pt(size)
    st.element.rPr.rFonts.set(qn("w:eastAsia"), font)
    sec = doc.sections[0]
    sec.page_width, sec.page_height = Mm(210), Mm(297)  # A4, 1-inch margins
    sec.left_margin = sec.right_margin = sec.top_margin = sec.bottom_margin = Inches(1)

    def add_runs(par, text, bold=False, italic_all=False):
        for seg, it, vert in segments(text):
            r = par.add_run(seg)
            r.font.name, r.font.size = font, Pt(size)
            r.bold = bold
            r.italic = it or italic_all
            if vert == "sup":
                r.font.superscript = True
            elif vert == "sub":
                r.font.subscript = True

    def borders(cell, **edges):
        tcPr = cell._tc.get_or_add_tcPr()
        el = tcPr.find(qn("w:tcBorders"))
        if el is None:
            el = OxmlElement("w:tcBorders")
            tcPr.append(el)
        for edge, on in edges.items():
            tag = OxmlElement(f"w:{edge}")
            tag.set(qn("w:val"), "single" if on else "nil")
            tag.set(qn("w:sz"), "8")
            tag.set(qn("w:space"), "0")
            tag.set(qn("w:color"), "000000")
            old = el.find(qn(f"w:{edge}"))
            if old is not None:
                el.remove(old)
            el.append(tag)

    def tight(par, align=None, after=0):
        pf_ = par.paragraph_format
        pf_.space_before, pf_.space_after, pf_.line_spacing = Pt(0), Pt(after), 1.0
        if align is not None:
            par.alignment = align

    for b in blocks:
        kind = b["type"]
        if kind == "table":
            p = doc.add_paragraph()
            add_runs(p, f"{words['table']} {b['number']}", bold=True)
            tight(p)
            p.paragraph_format.keep_with_next = True
            p = doc.add_paragraph()
            add_runs(p, b["title"], italic_all=True)
            tight(p, after=6)
            p.paragraph_format.keep_with_next = True
            cols = b["columns"]
            sp = b.get("spanners") or []
            head_rows = 2 if sp else 1
            tbl = doc.add_table(rows=head_rows + len(b["rows"]), cols=len(cols))
            tbl.alignment = WD_TABLE_ALIGNMENT.LEFT
            tbl.autofit = True
            last = len(tbl.rows) - 1
            for ri, row in enumerate(tbl.rows):
                for cell in row.cells:
                    borders(cell, top=ri == 0, bottom=ri in (head_rows - 1, last), left=False, right=False)
            if sp:
                for s in sp:
                    a, z = tbl.cell(0, s["from"]), tbl.cell(0, s["to"])
                    m = a.merge(z)
                    m.text = ""
                    add_runs(m.paragraphs[0], s["label"])
                    tight(m.paragraphs[0], WD_ALIGN_PARAGRAPH.CENTER)
                    borders(m, top=True, bottom=True, left=False, right=False)
            for ci, c in enumerate(cols):
                cell = tbl.cell(head_rows - 1, ci)
                add_runs(cell.paragraphs[0], c["label"])
                tight(cell.paragraphs[0], WD_ALIGN_PARAGRAPH.LEFT if c.get("align") == "left"
                      else WD_ALIGN_PARAGRAPH.CENTER)
            has_sections = any(isinstance(r, dict) for r in b["rows"])
            for ri, row in enumerate(b["rows"], start=head_rows):
                if isinstance(row, dict):
                    m = tbl.cell(ri, 0).merge(tbl.cell(ri, len(cols) - 1))
                    m.text = ""
                    add_runs(m.paragraphs[0], row["section"])
                    tight(m.paragraphs[0], WD_ALIGN_PARAGRAPH.LEFT)
                    continue
                for ci, val in enumerate(row):
                    cell = tbl.cell(ri, ci)
                    par = cell.paragraphs[0]
                    add_runs(par, ("   " if has_sections and ci == 0 else "") + str(val))
                    tight(par, WD_ALIGN_PARAGRAPH.LEFT if cols[ci].get("align") == "left"
                          else WD_ALIGN_PARAGRAPH.CENTER)
            # Column widths follow the longest cell, so labels wrap on words rather than mid-word.
            lens = []
            for ci, c in enumerate(cols):
                cells_ = [plain(c["label"])] + [plain(str(r[ci])) for r in b["rows"] if not isinstance(r, dict)]
                longest = max(len(x) for x in cells_)
                lens.append(min(max(longest, 6), 40 if ci == 0 else 16) + 3)
            for s in sp:
                need = len(plain(s["label"])) + 2
                have = sum(lens[s["from"]:s["to"] + 1])
                if need > have:
                    for ci in range(s["from"], s["to"] + 1):
                        lens[ci] += (need - have) / (s["to"] - s["from"] + 1)
            widths = [n_ * 0.078 for n_ in lens]
            rest = sum(widths[1:])
            widths[0] = max(min(widths[0], PAGE_W - rest), 1.2)  # the label column gives way first
            scale = min(1.0, PAGE_W / sum(widths))
            widths = [w * scale for w in widths]
            tbl.autofit = False
            for ci, col in enumerate(tbl.columns):
                col.width = Inches(widths[ci])
            for ri, row in enumerate(tbl.rows):
                trPr = row._tr.get_or_add_trPr()
                trPr.append(OxmlElement("w:cantSplit"))
                for ci, cell in enumerate(row.cells):
                    cell.width = Inches(widths[ci])
                    if ri < last:
                        for par in cell.paragraphs:
                            par.paragraph_format.keep_with_next = True
            notes = note_lines(b, words)
            for i, line in enumerate(notes):
                p = doc.add_paragraph()
                add_runs(p, line)
                tight(p, after=0)
                if i == 0:
                    p.paragraph_format.space_before = Pt(4)
            doc.add_paragraph()
        elif tables_only:
            continue
        elif kind == "title":
            p = doc.add_paragraph()
            add_runs(p, b["text"], bold=True)
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        elif kind == "heading":
            p = doc.add_paragraph()
            add_runs(p, b["text"], bold=True)
            p.paragraph_format.keep_with_next = True
        elif kind == "paragraph":
            p = doc.add_paragraph()
            add_runs(p, b["text"])
            p.paragraph_format.line_spacing = 2.0
            p.paragraph_format.first_line_indent = Pt(36)
    doc.save(path)


# ----------------------------------------------------------------- xlsx


def to_xlsx(blocks, path, words):
    try:
        from openpyxl import Workbook
        from openpyxl.styles import Alignment, Border, Font, Side
        from openpyxl.utils import get_column_letter
    except ImportError:
        sys.exit("openpyxl is missing. Run: pip install openpyxl")
    wb = Workbook()
    wb.remove(wb.active)
    thin = Side(style="thin", color="000000")
    for b in blocks:
        if b["type"] != "table":
            continue
        ws = wb.create_sheet(f"{words['table']} {b['number']}"[:31])
        ws["A1"] = f"{words['table']} {b['number']}"
        ws["A1"].font = Font(name="Times New Roman", size=12, bold=True)
        ws["A2"] = plain(b["title"])
        ws["A2"].font = Font(name="Times New Roman", size=12, italic=True)
        cols = b["columns"]
        r = 4
        sp = b.get("spanners") or []
        if sp:
            for s in sp:
                ws.cell(r, s["from"] + 1, plain(s["label"]))
                ws.merge_cells(start_row=r, start_column=s["from"] + 1, end_row=r, end_column=s["to"] + 1)
                for ci in range(s["from"] + 1, s["to"] + 2):
                    ws.cell(r, ci).border = Border(bottom=thin)
            r += 1
        head_first, head_last = 4, r
        for ci, c in enumerate(cols, 1):
            ws.cell(r, ci, plain(c["label"]))
        for row in b["rows"]:
            r += 1
            if isinstance(row, dict):
                ws.cell(r, 1, plain(row["section"]))
                continue
            for ci, val in enumerate(row, 1):
                txt = plain(str(val))
                try:
                    num = float(txt.replace("−", "-")) if re.fullmatch(r"[−-]?\d*\.?\d+", txt) else None
                except ValueError:
                    num = None
                cell = ws.cell(r, ci, txt)
                if num is not None:
                    # keep the APA string (no leading zero, fixed decimals) and expose the value
                    cell.value = txt
        last = r
        for row in ws.iter_rows(min_row=4, max_row=last, max_col=len(cols)):
            for cell in row:
                left = cols[cell.column - 1].get("align") == "left"
                cell.font = Font(name="Times New Roman", size=12)
                cell.alignment = Alignment(horizontal="left" if left else "center", vertical="center",
                                           wrap_text=left)
                top = thin if cell.row == head_first else None
                bottom = thin if cell.row in (head_last, last) else cell.border.bottom
                cell.border = Border(top=top, bottom=bottom)
        r = last + 1
        for line in note_lines(b, words):
            ws.cell(r, 1, plain(line)).font = Font(name="Times New Roman", size=11)
            r += 1
        ws.column_dimensions["A"].width = 44
        for ci in range(2, len(cols) + 1):
            ws.column_dimensions[get_column_letter(ci)].width = 14
    if not wb.sheetnames:
        wb.create_sheet("Empty")
    wb.save(path)


# ----------------------------------------------------------------- markdown / html


def md_inline(text):
    text = re.sub(r"<i>(.*?)</i>", r"_\1_", text)
    return text.replace("|", "\\|")


def to_md(blocks, path, words, tables_only):
    out = []
    for b in blocks:
        kind = b["type"]
        if kind == "table":
            out += [f"**{words['table']} {b['number']}**", "", f"_{plain(b['title'])}_", ""]
            cols = b["columns"]
            sp = b.get("spanners") or []
            heads = [md_inline(c["label"]) for c in cols]
            for s in sp:
                for ci in range(s["from"], s["to"] + 1):
                    heads[ci] = f"{md_inline(s['label'])}: {heads[ci]}"
            out.append("| " + " | ".join(heads) + " |")
            out.append("|" + "|".join(":--" if c.get("align") == "left" else ":-:" for c in cols) + "|")
            for row in b["rows"]:
                if isinstance(row, dict):
                    out.append("| **" + md_inline(row["section"]) + "** |" + " |" * (len(cols) - 1))
                else:
                    out.append("| " + " | ".join(md_inline(str(v)) for v in row) + " |")
            out.append("")
            for line in note_lines(b, words):
                out += [md_inline(line), ""]
        elif tables_only:
            continue
        elif kind == "title":
            out += [f"# {plain(b['text'])}", ""]
        elif kind == "heading":
            out += [f"## {plain(b['text'])}", ""]
        elif kind == "paragraph":
            out += [md_inline(b["text"]), ""]
    Path(path).write_text("\n".join(out), encoding="utf-8")


def h_inline(text):
    parts, pos = [], 0
    for m in TAG.finditer(text):
        parts.append(html_mod.escape(text[pos:m.start()]))
        parts.append(m.group(0))
        pos = m.end()
    parts.append(html_mod.escape(text[pos:]))
    return "".join(parts)


CSS = """body{font-family:'Times New Roman',Times,serif;font-size:12pt;max-width:50em;margin:2em auto;line-height:1.5;color:#000;background:#fff}
table{border-collapse:collapse;margin:.3em 0;border-top:1px solid #000;border-bottom:1px solid #000}
th,td{padding:.2em .8em;text-align:center;font-weight:normal;border:none}
thead tr:last-child th{border-bottom:1px solid #000}
th.sp{border-bottom:1px solid #000}
.l{text-align:left}.ind{padding-left:1.6em}.tn{font-weight:bold;margin:1.2em 0 0}.tt{font-style:italic;margin:0 0 .3em}
.note{margin:.1em 0;font-size:11pt}"""


def to_html(blocks, path, words, tables_only, title):
    out = [f"<!DOCTYPE html><html lang='en'><head><meta charset='utf-8'><title>{html_mod.escape(title or 'Tables')}</title>",
           f"<style>{CSS}</style></head><body>"]
    for b in blocks:
        kind = b["type"]
        if kind == "table":
            cols = b["columns"]
            out.append(f"<p class='tn'>{words['table']} {b['number']}</p><p class='tt'>{h_inline(plain(b['title']))}</p><table><thead>")
            sp = b.get("spanners") or []
            if sp:
                cells, ci = [], 0
                while ci < len(cols):
                    s = next((s for s in sp if s["from"] == ci), None)
                    if s:
                        span = s["to"] - s["from"] + 1
                        cells.append(f"<th class='sp' colspan='{span}'>{h_inline(s['label'])}</th>")
                        ci += span
                    else:
                        cells.append("<th></th>")
                        ci += 1
                out.append("<tr>" + "".join(cells) + "</tr>")
            out.append("<tr>" + "".join(
                f"<th class='{'l' if c.get('align') == 'left' else ''}'>{h_inline(c['label'])}</th>" for c in cols) + "</tr></thead><tbody>")
            has_sections = any(isinstance(r, dict) for r in b["rows"])
            for row in b["rows"]:
                if isinstance(row, dict):
                    out.append(f"<tr><td class='l' colspan='{len(cols)}'>{h_inline(row['section'])}</td></tr>")
                    continue
                tds = []
                for ci, v in enumerate(row):
                    cls = "l" if cols[ci].get("align") == "left" else ""
                    if has_sections and ci == 0:
                        cls += " ind"
                    tds.append(f"<td class='{cls.strip()}'>{h_inline(str(v))}</td>")
                out.append("<tr>" + "".join(tds) + "</tr>")
            out.append("</tbody></table>")
            for line in note_lines(b, words):
                out.append(f"<p class='note'>{h_inline(line)}</p>")
        elif tables_only:
            continue
        elif kind == "title":
            out.append(f"<h1>{h_inline(b['text'])}</h1>")
        elif kind == "heading":
            out.append(f"<h2>{h_inline(b['text'])}</h2>")
        elif kind == "paragraph":
            out.append(f"<p>{h_inline(b['text'])}</p>")
    out.append("</body></html>")
    Path(path).write_text("\n".join(out), encoding="utf-8")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("spec")
    ap.add_argument("--docx")
    ap.add_argument("--xlsx")
    ap.add_argument("--md")
    ap.add_argument("--html")
    ap.add_argument("--lang", choices=list(WORDS), default="en")
    ap.add_argument("--prefix", default="", help="table number prefix, e.g. '4.' for Table 4.1")
    ap.add_argument("--start", type=int, default=1, help="first table number")
    ap.add_argument("--tables-only", action="store_true", help="leave out headings and paragraphs")
    ap.add_argument("--font", default="Times New Roman")
    ap.add_argument("--size", type=float, default=12)
    ap.add_argument("--allow-drafts", action="store_true",
                    help="render even if draft paragraphs still hold [bracketed] placeholders")
    args = ap.parse_args()
    spec = json.loads(Path(args.spec).read_text(encoding="utf-8"))
    if isinstance(spec, list):
        spec = {"blocks": spec}
    for b in spec["blocks"]:
        if b["type"] == "table":
            width = len(b["columns"])
            for i, row in enumerate(b["rows"]):
                if not isinstance(row, dict) and len(row) != width:
                    sys.exit(f"Table '{plain(b['title'])}': row {i + 1} has {len(row)} cells, expected {width}")
    blocks = number_blocks(spec, args.prefix, args.start)
    left = [b["text"] for b in blocks if b["type"] == "paragraph" and re.search(r"\[[A-Z][^\]]{12,}\]", b["text"])]
    if left and not args.tables_only and not args.allow_drafts:
        sys.exit("Draft paragraphs still hold [bracketed] placeholders; write them out first "
                 "(or pass --tables-only / --allow-drafts):\n  " + "\n  ".join(t[:110] for t in left))
    words = WORDS[args.lang]
    made = []
    if args.docx:
        to_docx(blocks, args.docx, words, args.tables_only, args.font, args.size)
        made.append(args.docx)
    if args.xlsx:
        to_xlsx(blocks, args.xlsx, words)
        made.append(args.xlsx)
    if args.md:
        to_md(blocks, args.md, words, args.tables_only)
        made.append(args.md)
    if args.html:
        to_html(blocks, args.html, words, args.tables_only, spec.get("title"))
        made.append(args.html)
    if not made:
        sys.exit("Nothing to write: pass at least one of --docx --xlsx --md --html")
    print(f"{sum(b['type'] == 'table' for b in blocks)} table(s) written to: " + ", ".join(made))


if __name__ == "__main__":
    main()
