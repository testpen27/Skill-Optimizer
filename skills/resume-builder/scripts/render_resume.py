#!/usr/bin/env python3
"""Render a resume content file (resume-content/v1 or v2) to self-contained HTML, and
optionally to PDF.

    python3 render_resume.py --list-designs
    python3 render_resume.py --init-contact contact.private.yaml
    python3 render_resume.py resume-content.md --design classic
    python3 render_resume.py resume-content.md --design ledger \
        --contact contact.private.yaml --pdf

Why this is a script rather than something the model does by hand:

* Privacy. Contact details live in a separate private file that the person fills in
  themselves. This script merges them into the output on the person's machine, so the
  model never has to read, repeat or retype them. The script never prints a contact
  value; it reports only which tokens were filled.
* Accuracy. The designs are stylesheets with no sample content, so no invented name,
  employer or number can leak from a template into someone's resume.

Standard library only. No network access. The HTML it writes contains no scripts and
loads nothing from outside the file.
"""

from __future__ import annotations

import argparse
import glob
import html
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
DESIGN_DIR = HERE.parent / "assets" / "designs"

# name -> (one-line description, ATS safety, sections placed in the side column,
#          whether the name block sits in the side column)
SIDE_DEFAULT = ["skills", "education", "certifications", "languages", "awards",
                "honors and awards", "professional memberships"]
DESIGNS = {
    "classic": ("Single column, centred serif header, ruled headings. The safe default "
                "for online application systems.", "safe", [], False),
    "ledger": ("Single column serif in the LaTeX tradition, employer and dates on one "
               "line. Suits engineering, data, and academic CVs of any length.",
               "safe", [], False),
    "compact": ("Dense single column sans with one accent colour. Fits a long "
                "technical history on one page.", "safe", [], False),
    "editorial": ("Centred serif with small-caps headings and generous margins. Suits "
                  "writing, consulting, policy and the humanities.", "safe", [], False),
    "timeline": ("Single column with dates in a left rail along a vertical line. Shows "
                 "progression clearly.", "fair", [], False),
    "sidebar": ("Two columns with a solid colour side rail for contact, skills and "
                "education. One page only; for resumes a person reads directly.",
                "poor", SIDE_DEFAULT, True),
    "atelier": ("Two columns split by a hairline, light uppercase name, lots of white "
                "space. For design and creative roles; one page only.",
                "poor", SIDE_DEFAULT, False),
}

CONTACT_TEMPLATE = """\
# Private contact details for the resume renderer.
#
# Fill this in yourself, in a text editor. Do not paste its contents into a chat.
# The renderer merges these values into the finished resume on your own machine.
# Leave a line empty to leave that item off the resume.
#
# Keep this file out of shared folders, cloud sync and git. Delete it when you are done.

name:
email:
phone:
location:
link_1:
link_2:

# Optional extra lines, printed under the contact details exactly as typed.
# Use these only for something an employer's instructions explicitly require.
extra_1:
extra_2:
"""

TOKEN_RE = re.compile(r"\{\{\s*([a-z][a-z0-9_]*)\s*\}\}")
SAFE_URL_RE = re.compile(r"^(https?://|mailto:)[^\s\"'<>]+$", re.I)
HEX_RE = re.compile(r"^#[0-9a-fA-F]{6}$")


# --------------------------------------------------------------------------- YAML
# A deliberately small parser for the frontmatter this skill writes: nested maps,
# block lists, inline lists and scalars. It never evaluates anything.

def _scalar(text: str):
    text = text.strip()
    if not text:
        return ""
    if text[0] in "\"'":
        quote = text[0]
        out, i = [], 1
        while i < len(text):
            ch = text[i]
            if ch == "\\" and quote == '"' and i + 1 < len(text):
                out.append(text[i + 1])
                i += 2
                continue
            if ch == quote:
                break
            out.append(ch)
            i += 1
        return "".join(out)
    text = re.sub(r"\s+#.*$", "", text).strip()
    if text.startswith("[") and not text.startswith("[[") and text.endswith("]"):
        inner = text[1:-1].strip()
        return [_scalar(p) for p in inner.split(",")] if inner else []
    return text


_KEY_RE = re.compile(r"^([A-Za-z_][\w-]*):(?:\s+(.*)|\s*)$")


def _parse_block(lines: list[tuple[int, str]], pos: int, indent: int):
    """Parse lines[pos:] at the given indent. Returns (value, next_pos)."""
    if pos >= len(lines):
        return "", pos
    is_list = lines[pos][1].startswith("- ") or lines[pos][1] == "-"
    result: list | dict = [] if is_list else {}
    while pos < len(lines):
        cur_indent, text = lines[pos]
        if cur_indent < indent:
            break
        if cur_indent > indent:
            pos += 1  # stray over-indented line; skip rather than guess
            continue
        if is_list:
            if not (text.startswith("- ") or text == "-"):
                break
            item = text[1:].strip()
            m = _KEY_RE.match(item)
            if m:  # list of maps: "- label: x" then further keys, indented
                child_indent = cur_indent + 2
                sub = [(child_indent, item)]
                pos += 1
                while pos < len(lines) and lines[pos][0] >= child_indent:
                    sub.append(lines[pos])
                    pos += 1
                value, _ = _parse_block(sub, 0, child_indent)
                result.append(value)
            else:
                result.append(_scalar(item))
                pos += 1
        else:
            m = _KEY_RE.match(text)
            if not m:
                pos += 1
                continue
            key, rest = m.group(1), (m.group(2) or "").strip()
            rest_no_comment = re.sub(r"^#.*$", "", rest).strip()
            pos += 1
            if rest_no_comment:
                result[key] = _scalar(rest)
            elif pos < len(lines) and (
                lines[pos][0] > cur_indent
                or (lines[pos][0] == cur_indent and lines[pos][1].startswith("- "))
            ):
                value, pos = _parse_block(lines, pos, lines[pos][0])
                result[key] = value
            else:
                result[key] = ""
    return result, pos


def parse_yaml(text: str) -> dict:
    lines = []
    for raw in text.splitlines():
        if not raw.strip() or raw.strip().startswith("#"):
            continue
        lines.append((len(raw) - len(raw.lstrip(" ")), raw.strip()))
    if not lines:
        return {}
    value, _ = _parse_block(lines, 0, lines[0][0])
    return value if isinstance(value, dict) else {}


def split_frontmatter(text: str) -> tuple[dict, str]:
    text = text.lstrip("\ufeff")
    m = re.match(r"^---\s*\n(.*?)\n---\s*\n?(.*)$", text, re.S)
    if not m:
        return {}, text
    return parse_yaml(m.group(1)), m.group(2)


def read_contact(path: Path) -> dict[str, str]:
    """Read the private contact file. Values are never printed by this script."""
    values = {}
    for raw in path.read_text(encoding="utf-8").splitlines():
        line = raw.strip()
        if not line or line.startswith("#") or ":" not in line:
            continue
        key, value = line.split(":", 1)
        key, value = key.strip().lower(), value.strip()
        if len(value) >= 2 and value[0] == value[-1] and value[0] in "\"'":
            value = value[1:-1]
        if re.fullmatch(r"[a-z][a-z0-9_]*", key) and value:
            values[key] = value
    return values


# ------------------------------------------------------------------------- inline

def fill_tokens(text: str, contact: dict[str, str], seen: dict[str, bool]) -> str:
    def repl(m):
        key = m.group(1)
        if key in contact:
            seen[key] = True
            return contact[key]
        seen.setdefault(key, False)
        return m.group(0)
    return TOKEN_RE.sub(repl, text)


def inline(text: str) -> str:
    """Escape text, then apply the small set of inline marks the content file uses."""
    out = html.escape(text, quote=True)
    out = re.sub(r"\[\[\s*(.+?)\s*\]\]",
                 lambda m: f'<mark class="open-item">[[ {m.group(1)} ]]</mark>', out)
    out = re.sub(r"\{\{\s*([a-z][a-z0-9_]*)\s*\}\}",
                 lambda m: f'<mark class="token">{{{{{m.group(1)}}}}}</mark>', out)

    def link(m):
        label, url = m.group(1), html.unescape(m.group(2))
        if not SAFE_URL_RE.match(url):
            return label
        return f'<a href="{html.escape(url, quote=True)}">{label}</a>'
    out = re.sub(r"\[([^\]\[]+)\]\(([^)\s]+)\)", link, out)
    out = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", out)
    out = re.sub(r"(?<![\w*])\*(?!\s)(.+?)(?<!\s)\*(?![\w*])", r"<em>\1</em>", out)
    return out


def slug(text: str) -> str:
    return re.sub(r"[^a-z0-9]+", "-", text.lower()).strip("-") or "section"


# --------------------------------------------------------------------------- body

LIST_RE = re.compile(r"^(\s*)(-|\d+\.)\s+(.*)$")


def render_list(items: list[tuple[int, bool, str]]) -> str:
    """items: (indent, ordered, text). Nesting is one level deep at most."""
    if not items:
        return ""
    base = min(i for i, _, _ in items)
    tag = "ol" if items[0][1] else "ul"
    out, i = [f"<{tag}>"], 0
    while i < len(items):
        indent, _, text = items[i]
        j = i + 1
        children = []
        while j < len(items) and items[j][0] > base:
            children.append(items[j])
            j += 1
        out.append(f"<li>{inline(text)}{render_list(children)}</li>")
        i = j
    out.append(f"</{tag}>")
    return "".join(out)


def split_meta(meta: str) -> tuple[str, str]:
    """'Location · Mar 2022 – Present' -> (location, dates). Either part may be empty."""
    parts = [p.strip() for p in meta.split(" · ")]
    if len(parts) == 1:
        looks_dated = re.search(r"\b(19|20)\d{2}\b|Present", parts[0])
        return ("", parts[0]) if looks_dated else (parts[0], "")
    return " · ".join(parts[:-1]), parts[-1]


def render_entry(heading: str, meta: str, blocks: list[str]) -> str:
    title, sep, org = heading.partition(" — ")
    loc, date = split_meta(meta) if meta else ("", "")
    what = f'<span class="title">{inline(title.strip())}</span>'
    if sep:
        what += f'<span class="dash"> — </span><span class="org">{inline(org.strip())}</span>'
    head = f'<div class="entry-head"><span class="what">{what}</span>'
    if date:
        head += f'<span class="date">{inline(date)}</span>'
    head += "</div>"
    if loc:
        head += f'<div class="entry-meta">{inline(loc)}</div>'
    return f'<div class="entry">{head}{"".join(blocks)}</div>'


def render_section_body(lines: list[str]) -> str:
    out: list[str] = []
    entry: dict | None = None
    list_items: list[tuple[int, bool, str]] = []
    para: list[str] = []

    def target() -> list[str]:
        return entry["blocks"] if entry is not None else out

    def flush_text():
        nonlocal list_items, para
        if list_items:
            target().append(render_list(list_items))
            list_items = []
        if para:
            text = " ".join(para)
            m = re.match(r"^\*\*(.+?):\*\*\s*(.*)$", text)
            if m:
                target().append(f'<p class="kv"><b>{inline(m.group(1))}:</b> '
                                f"{inline(m.group(2))}</p>")
            else:
                target().append(f"<p>{inline(text)}</p>")
            para = []

    def flush_entry():
        nonlocal entry
        flush_text()
        if entry is not None:
            out.append(render_entry(entry["heading"], entry["meta"], entry["blocks"]))
            entry = None

    i = 0
    while i < len(lines):
        line = lines[i].rstrip()
        if line.startswith("### "):
            flush_entry()
            entry = {"heading": line[4:].strip(), "meta": "", "blocks": []}
            nxt = lines[i + 1].strip() if i + 1 < len(lines) else ""
            if nxt and not nxt.startswith(("#", "**")) and not LIST_RE.match(nxt):
                entry["meta"] = nxt
                i += 1
        elif not line.strip():
            flush_text()
        else:
            m = LIST_RE.match(line)
            if m:
                if para:
                    flush_text()
                list_items.append((len(m.group(1)), m.group(2) != "-", m.group(3).strip()))
            elif list_items and line.startswith("  "):
                indent, ordered, text = list_items[-1]  # wrapped continuation line
                list_items[-1] = (indent, ordered, f"{text} {line.strip()}")
            else:
                if list_items:
                    flush_text()
                if line.strip().startswith("**") and para:
                    flush_text()
                para.append(line.strip())
        i += 1
    flush_entry()
    return "".join(out)


def parse_sections(body: str) -> list[tuple[str, list[str]]]:
    sections: list[tuple[str, list[str]]] = []
    in_fence = False
    for line in body.splitlines():
        if line.strip().startswith("```"):
            in_fence = not in_fence
            continue
        if in_fence:
            continue
        if line.startswith("## "):
            sections.append((line[3:].strip(), []))
        elif line.startswith("# "):
            continue
        elif sections:
            sections[-1][1].append(line)
    return [(t, ls) for t, ls in sections if any(x.strip() for x in ls)]


# ------------------------------------------------------------------------- header

def render_header(candidate: dict, contact: dict[str, str]) -> tuple[str, str]:
    name = str(candidate.get("name", "")).strip()
    headline = str(candidate.get("headline", "")).strip()
    ident = f'<h1 class="name">{inline(name)}</h1>' if name else ""
    if headline:
        ident += f'<p class="headline">{inline(headline)}</p>'

    items = []
    for key in ("location", "email", "phone"):
        value = str(candidate.get(key, "")).strip()
        if not value:
            continue
        if key == "email" and re.fullmatch(r"[^@\s{}]+@[^@\s{}]+", value):
            shown = (f'<a href="mailto:{html.escape(value, quote=True)}">'
                     f"{html.escape(value)}</a>")
        else:
            shown = inline(value)
        items.append(f'<li class="c-{key}">{shown}</li>')
    links = candidate.get("links") or []
    for link in links if isinstance(links, list) else []:
        if not isinstance(link, dict):
            continue
        label = str(link.get("label", "")).strip()
        url = str(link.get("url", "")).strip()
        if not url:
            continue
        href = url if re.match(r"^(https?://|mailto:)", url, re.I) else f"https://{url}"
        text = re.sub(r"^https?://(www\.)?", "", url).rstrip("/")
        other_scheme = (re.match(r"^[a-z][a-z0-9+.-]*:", url, re.I)
                        and not re.match(r"^(https?://|mailto:)", url, re.I))
        if TOKEN_RE.search(url) or other_scheme or not SAFE_URL_RE.match(href):
            items.append(f'<li class="c-link">{inline(label + ": " if label else "")}'
                         f"{inline(url)}</li>")
        else:
            items.append(f'<li class="c-link"><a href="{html.escape(href, quote=True)}">'
                         f"{html.escape(text)}</a></li>")
    for key in sorted(k for k in contact if re.fullmatch(r"extra_\d+", k)):
        items.append(f'<li class="c-extra">{html.escape(contact[key])}</li>')

    # The space between items is the only place the contact line is allowed to wrap.
    contact_html = f'<ul class="contact">{" ".join(items)}</ul>' if items else ""
    return f'<div class="ident">{ident}</div>', contact_html


# --------------------------------------------------------------------------- page

def build_html(meta: dict, body: str, design: str, contact: dict[str, str],
               paper: str) -> str:
    _, _, side_names, head_in_side = DESIGNS[design]
    hints = meta.get("layout_hints") if isinstance(meta.get("layout_hints"), dict) else {}
    candidate = meta.get("candidate") if isinstance(meta.get("candidate"), dict) else {}

    sections = parse_sections(body)
    order = hints.get("section_order") or []
    if isinstance(order, list) and order:
        rank = {str(name).lower(): i for i, name in enumerate(order)}
        sections = sorted(
            enumerate(sections),
            key=lambda p: (rank.get(p[1][0].lower(), len(rank)), p[0]),
        )
        sections = [s for _, s in sections]

    emphasis = [str(x).lower() for x in (hints.get("emphasis") or [])
                if isinstance(hints.get("emphasis"), list)]
    main_html, side_html = [], []
    for title, lines in sections:
        classes = f"sec sec-{slug(title)}"
        if title.lower() in emphasis:
            classes += " emphasis"
        block = (f'<section class="{classes}"><h2><span>{inline(title)}</span></h2>'
                 f"{render_section_body(lines)}</section>")
        (side_html if title.lower() in side_names else main_html).append(block)

    ident, contact_html = render_header(candidate, contact)
    density = str(hints.get("density", "standard")).lower()
    if density not in ("compact", "standard", "airy"):
        density = "standard"
    accent = str(hints.get("accent", "")).strip()
    accent_css = f":root{{--accent:{accent};}}" if HEX_RE.match(accent) else ""
    page_size = "A4" if paper == "a4" else "letter"

    css = (DESIGN_DIR / "base.css").read_text(encoding="utf-8")
    css += "\n" + (DESIGN_DIR / f"{design}.css").read_text(encoding="utf-8")
    css += f"\n@page{{size:{page_size};}}\n{accent_css}"

    if side_names:
        if head_in_side:
            head = ""
            side = f'<aside class="side"><header class="head">{ident}{contact_html}</header>'
        else:
            head = f'<header class="head">{ident}{contact_html}</header>'
            side = '<aside class="side">'
        layout = (f'{head}<div class="cols">{side}{"".join(side_html)}</aside>'
                  f'<main class="main">{"".join(main_html)}</main></div>')
    else:
        layout = (f'<header class="head">{ident}{contact_html}</header>'
                  f'<main class="main">{"".join(main_html)}</main>')

    return (
        "<!DOCTYPE html>\n"
        '<html lang="en">\n<head>\n<meta charset="utf-8">\n'
        "<meta http-equiv=\"Content-Security-Policy\" content=\"default-src 'none'; "
        "style-src 'unsafe-inline'\">\n"
        '<meta name="viewport" content="width=device-width, initial-scale=1">\n'
        "<title>Resume</title>\n"
        f"<style>\n{css}\n</style>\n</head>\n"
        f'<body class="design-{design} paper-{paper} density-{density}">\n'
        f'<div class="page">{layout}</div>\n</body>\n</html>\n'
    )


# ---------------------------------------------------------------------------- PDF

def find_browser() -> str | None:
    env = os.environ.get("CHROME_PATH")
    if env and Path(env).exists():
        return env
    for name in ("chromium", "chromium-browser", "google-chrome", "google-chrome-stable",
                 "chrome", "msedge", "microsoft-edge"):
        found = shutil.which(name)
        if found:
            return found
    patterns = [
        "/opt/pw-browsers/chromium",
        "/opt/pw-browsers/chromium-*/chrome-linux*/chrome",
        str(Path.home() / ".cache/ms-playwright/chromium-*/chrome-linux*/chrome"),
        "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
        "/Applications/Chromium.app/Contents/MacOS/Chromium",
        "/Applications/Microsoft Edge.app/Contents/MacOS/Microsoft Edge",
        "C:/Program Files/Google/Chrome/Application/chrome.exe",
        "C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe",
    ]
    for pattern in patterns:
        for match in sorted(glob.glob(pattern)):
            if Path(match).is_file() and os.access(match, os.X_OK):
                return match
    return None


def write_pdf(html_path: Path, pdf_path: Path) -> str | None:
    """Returns None on success, or a message explaining what to do instead."""
    browser = find_browser()
    if browser:
        # The flags after --headless stop the browser's own background traffic
        # (update checks and the like); printing a local file needs no network.
        cmd = [browser, "--headless", "--disable-gpu", "--no-first-run",
               "--disable-background-networking", "--disable-component-update",
               "--disable-sync", "--disable-extensions", "--no-pdf-header-footer",
               f"--print-to-pdf={pdf_path}", html_path.resolve().as_uri()]
        if hasattr(os, "geteuid") and os.geteuid() == 0:
            cmd.insert(1, "--no-sandbox")  # Chromium refuses to start as root otherwise
        try:
            subprocess.run(cmd, capture_output=True, timeout=120, check=False)
        except (OSError, subprocess.TimeoutExpired):
            pass
        if pdf_path.exists() and pdf_path.stat().st_size > 1000:
            return None
    try:
        import weasyprint  # type: ignore
        weasyprint.HTML(filename=str(html_path)).write_pdf(str(pdf_path))
        return None
    except Exception:
        pass
    return ("No PDF engine found. Open the HTML file in a browser, choose Print, set "
            "the destination to 'Save as PDF', margins to 'Default', and switch on "
            "'Background graphics'.")


def count_pdf_pages(pdf_path: Path) -> int:
    data = pdf_path.read_bytes()
    return len(re.findall(rb"/Type\s*/Page(?![s\w])", data))


# --------------------------------------------------------------------------- main

def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("content", nargs="?", help="resume content file (.md)")
    parser.add_argument("--design", default=None, help="design name; see --list-designs")
    parser.add_argument("--contact", default=None,
                        help="private contact file to merge into the output")
    parser.add_argument("--paper", choices=["a4", "letter"], default=None)
    parser.add_argument("--out", default=None, help="output HTML path")
    parser.add_argument("--pdf", action="store_true", help="also write a PDF")
    parser.add_argument("--list-designs", action="store_true")
    parser.add_argument("--init-contact", metavar="PATH",
                        help="write a blank private contact file and exit")
    args = parser.parse_args()

    if args.list_designs:
        for name, (desc, ats, side, _) in DESIGNS.items():
            columns = "two columns" if side else "one column"
            print(f"{name:10} ATS: {ats:5} {columns:12} {desc}")
        return 0

    if args.init_contact:
        path = Path(args.init_contact)
        if path.exists():
            print(f"{path} already exists; left untouched.")
            return 1
        path.write_text(CONTACT_TEMPLATE, encoding="utf-8")
        try:
            path.chmod(0o600)
        except OSError:
            pass
        print(f"Wrote a blank contact file to {path}. Fill it in yourself in a text "
              "editor; keep it out of shared folders and git.")
        return 0

    if not args.content:
        parser.error("a content file is required")
    content_path = Path(args.content)
    meta, body = split_frontmatter(content_path.read_text(encoding="utf-8"))
    hints = meta.get("layout_hints") if isinstance(meta.get("layout_hints"), dict) else {}

    design = (args.design or str(hints.get("design", "")) or "classic").lower()
    if design not in DESIGNS:
        print(f"Unknown design '{design}'. Choose from: {', '.join(DESIGNS)}")
        return 2
    paper = (args.paper or str(hints.get("paper", "")) or "a4").lower()
    if paper not in ("a4", "letter"):
        paper = "a4"

    contact: dict[str, str] = {}
    if args.contact:
        contact_path = Path(args.contact)
        if not contact_path.exists():
            print(f"Contact file {contact_path} not found.")
            return 2
        contact = read_contact(contact_path)

    # Fill tokens in the frontmatter values and the body. Only keys are reported.
    seen: dict[str, bool] = {}

    def fill(value):
        if isinstance(value, str):
            return fill_tokens(value, contact, seen)
        if isinstance(value, list):
            return [fill(v) for v in value]
        if isinstance(value, dict):
            return {k: fill(v) for k, v in value.items()}
        return value

    meta = fill(meta)
    body = fill_tokens(body, contact, seen)
    # A link or contact line whose token was left empty is dropped, not shown as a token.
    if args.contact:
        candidate = meta.get("candidate")
        if isinstance(candidate, dict):
            for key in ("location", "email", "phone"):
                if TOKEN_RE.fullmatch(str(candidate.get(key, "")).strip()):
                    candidate[key] = ""
            links = candidate.get("links")
            if isinstance(links, list):
                candidate["links"] = [
                    link for link in links
                    if isinstance(link, dict)
                    and not TOKEN_RE.fullmatch(str(link.get("url", "")).strip())
                ]

    out_path = Path(args.out) if args.out else content_path.with_name(f"resume-{design}.html")
    if out_path.resolve() == content_path.resolve():
        print("Refusing to overwrite the content file; choose a different --out.")
        return 2
    out_path.write_text(build_html(meta, body, design, contact, paper), encoding="utf-8")

    filled = sorted(k for k, v in seen.items() if v)
    unfilled = sorted(k for k, v in seen.items() if not v)
    open_items = len(re.findall(r"\[\[\s*.+?\s*\]\]", body))
    print(f"HTML: {out_path}  (design: {design}, paper: {paper}, "
          f"ATS: {DESIGNS[design][1]})")
    if seen:
        print(f"Contact tokens filled: {', '.join(filled) or 'none'}")
        if unfilled and args.contact:
            print(f"Contact tokens with no value in the contact file (left off the "
                  f"header): {', '.join(unfilled)}")
        elif unfilled:
            print(f"Contact tokens still showing as placeholders: {', '.join(unfilled)}. "
                  "This copy is safe to share for feedback. Re-run with --contact for "
                  "the final version.")
    if open_items:
        print(f"Open [[ ]] placeholders still in the document: {open_items}. "
              "They are highlighted in the output; fill them before sending it out.")

    if args.pdf:
        pdf_path = out_path.with_suffix(".pdf")
        problem = write_pdf(out_path, pdf_path)
        if problem:
            print(problem)
        else:
            pages = count_pdf_pages(pdf_path)
            target = str(hints.get("page_target", "")).strip()
            note = ""
            if target.isdigit() and pages and pages > int(target):
                note = f"  (over the page target of {target}; trim content or use a denser design)"
            print(f"PDF:  {pdf_path}  ({pages or '?'} page(s)){note}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
