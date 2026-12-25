#!/usr/bin/env python3
"""Mechanical checks for the December ilac-report layout (iteration 4 onwards).

Usage: python3 grade_december.py <iteration-dir> <check_format.py>

Reads eval-*/with_skill/run-*/outputs/{draft.md,*.docx} and writes
grading.json beside each outputs/ folder. The checks follow the skill's own
scheme: Issue formulated in the case, Law as it stood, Application as the
discussion, Conclusion as the verdict, plus verification and Word format.
They are text heuristics. Anything they cannot decide (whether a verdict is
well argued, whether a pinpoint is right) is left to the reader's judgement
and recorded in judgements.json, which is merged in when present.
"""
import json
import re
import subprocess
import sys
from pathlib import Path

WORD = re.compile(r"[A-Za-z0-9][A-Za-z0-9'’\-]*")
JURISDICTIONS = {
    "United Kingdom": r"\b(UK|United Kingdom|England|English|House of Lords|Strasbourg|European Court)\b",
    "Singapore": r"\bSingapore",
    "India": r"\bIndia",
    "Australia": r"\bAustralia",
    "United States": r"\b(United States|US Supreme Court|U\.S\.|First Amendment|American)\b",
    "Indonesia": r"\bIndonesia",
    "Hong Kong": r"\bHong Kong",
    "Canada": r"\bCanad",
    "South Africa": r"\bSouth Africa",
}
THEORIES = {
    "social responsibility": r"social responsibility",
    "public sphere": r"public sphere|Habermas",
    "political economy": r"political economy",
    "hegemony": r"hegemon|Gramsci",
    "development journalism / Asian values": r"development journalism|Asian values",
    "Hallin and Mancini": r"Hallin",
    "authoritarian / libertarian": r"authoritarian theory|libertarian theory",
    "chilling effect": r"chilling effect",
    "marketplace of ideas": r"marketplace of ideas",
}
CASE = re.compile(r"\*[^*\n]{3,120}? v\.? [^*\n]{2,120}?\*|\*[A-Z][A-Za-z' ]{2,40}\*(?= \((?:19|20)\d\d|\s*\(para)")


def words(text):
    """Count the way a word processor does: whitespace-separated tokens,
    after dropping Markdown markup and table rules."""
    text = re.sub(r"^\s*\|?[\s:|-]+\|?\s*$", " ", text, flags=re.M)   # table separator rows
    text = re.sub(r"[#*|>`]", " ", text)
    return sum(1 for tok in text.split() if WORD.search(tok))


def split_draft(md):
    lines = md.splitlines()
    idx = [i for i, l in enumerate(lines) if l.strip() == "---"]
    notes = "\n".join(lines[: idx[0]]) if idx else ""
    report = "\n".join(lines[idx[0] + 1:]) if idx else md
    m = re.search(r"^#{1,2}\s+References\s*$", report, re.M | re.I)
    body = report[: m.start()] if m else report
    refs = report[m.end():] if m else ""
    return notes, body, refs


def sections(body):
    """Level 1 sections keyed by their number ('1.0' ...) or lowercased title."""
    out, cur, buf = {}, None, []
    for line in body.splitlines():
        m = re.match(r"^#\s+(.*)$", line)
        if m:
            if cur is not None:
                out[cur] = "\n".join(buf)
            title = m.group(1).strip()
            n = re.match(r"(\d\.0)\b", title)
            cur, buf = (n.group(1) if n else title.lower()), [line]
        elif cur is not None:
            buf.append(line)
    if cur is not None:
        out[cur] = "\n".join(buf)
    return out


def find(secs, number, *names):
    if number in secs:
        return secs[number]
    for k, v in secs.items():
        if any(n in k for n in names):
            return v
    return ""


def issue_lines(text):
    """Numbered or bulleted items, else sentences ending in a question mark."""
    items = re.findall(r"^\s*(?:\d+\.|[-*]|\*\*Issue \d+[.:]?\*\*)\s+(.+)$", text, re.M)
    if not items:
        items = [s.strip() for s in re.findall(r"[^.?!\n]*\?", text)]
    return [i for i in items if len(i) > 20]


def check(name, passed, evidence):
    return {"text": name, "passed": bool(passed), "evidence": evidence}


def grade(run_dir, eval_name, check_format):
    out = run_dir / "outputs"
    md = (out / "draft.md").read_text(encoding="utf-8")
    notes, body, refs = split_draft(md)
    secs = sections(body)
    intro = find(secs, "1.0", "introduction")
    facts = find(secs, "2.0", "facts", "background")
    issues = find(secs, "3.0", "issues")
    law = find(secs, "4.0", "law")
    app = find(secs, "5.0", "application")
    concl = find(secs, "6.0", "conclusion")
    is_case = eval_name.startswith("case-report")
    res = []

    # --- Issue
    items = issue_lines(issues)
    # a question, optionally followed by a tag such as "(Question ii)"
    q = [i for i in items if re.search(r"\?\*?\s*(\([^)]*\))?\s*$", i)]
    res.append(check("I: an Issues section lists every issue as a question",
                     items and len(q) == len(items), f"{len(q)} of {len(items)} issues end in a question mark"))
    named = [i for i in items if re.search(r"\bIn (the )?\*", i) or re.search(r"\bIn the\b", i)]
    lead = re.search(r"\bIn (the )?\*[^*]+\*", issues)
    res.append(check("I: issues are formulated in the case or incident, not in the abstract",
                     items and (len(named) == len(items) or (lead and len(named) >= 1)),
                     f"{len(named)} of {len(items)} issues name the case or incident"))

    # --- Law
    subs = re.findall(r"^##\s+(.*)$", law, re.M)
    res.append(check("L: a Law section with a subsection per body of law", len(subs) >= 2, f"subsections: {subs}"))
    res.append(check("L: starts from the Federal Constitution (Art. 10)",
                     re.search(r"Art(icle|\.)\s*10", law), "Art. 10 in Law section" if re.search(r"Art(icle|\.)\s*10", law) else "no Art. 10 in Law section"))
    # one dated status phrase in the Law section is enough for a single-statute case
    status = re.findall(r"in force|into force|amended|repealed|revised|proposed|since \d{1,2} \w+ \d{4}|as it stood|at the time|then read", law, re.I)
    res.append(check("L: status of the statutes is flagged (in force / amended / repealed, with date)",
                     len(status) >= 1, f"{len(status)} status phrases, e.g. {sorted(set(s.lower() for s in status))[:4]}"))

    # --- Application
    asubs = re.findall(r"^##\s+(.*)$", app, re.M)
    bw, aw = words(body), words(app)
    share = round(100 * aw / bw) if bw else 0
    res.append(check("A: Application is about half the body (at least 40%)", share >= 40,
                     f"Application {aw} of {bw} body words = {share}%"))
    bullets = len(re.findall(r"^\s*[-*]\s+\S", app, re.M))
    res.append(check("A: written in paragraphs, not bullet points", bullets == 0, f"{bullets} bullet lines in Application"))
    if is_case:
        ro = (re.search(r"ratio", body, re.I), re.search(r"obiter", body, re.I))
        res.append(check("A: ratio decidendi and obiter dicta identified", all(ro),
                         f"ratio {'found' if ro[0] else 'missing'}, obiter {'found' if ro[1] else 'missing'}"))
        ev = [s for s in asubs if re.search(r"evaluat", s, re.I)]
        rs = [s for s in asubs if re.search(r"reason", s, re.I)]
        res.append(check("A: the court's reasoning is described separately from the evaluation",
                         ev and rs, f"Application subsections: {asubs}"))
    cases = sorted(set(c.strip("*") for c in CASE.findall(app)))
    cmp_words = re.findall(r"distinguish\w*|analog\w*|similar\w*|unlike|by contrast|compar\w+|in contrast", app, re.I)
    res.append(check("A: relatable cases compared (at least three cases named, with comparison language)",
                     len(cases) >= 3 and len(cmp_words) >= 2,
                     f"{len(cases)} case names in Application; comparison words: {len(cmp_words)}"))
    theories = [t for t, pat in THEORIES.items() if re.search(pat, app, re.I)]
    misfit = re.search(r"fits? (poorly|imperfectly|less well|badly|only)|fit is (incomplete|imperfect|partial|poor)|does not fit|limits? of|misfit|less (apt|helpful)|strain", app, re.I)
    res.append(check("A: a theoretical lens is applied, with where it fits poorly", theories and misfit,
                     f"lenses: {theories}; misfit phrase: {'yes' if misfit else 'none found'}"))
    jur = [j for j, pat in JURISDICTIONS.items() if re.search(pat, app)]
    res.append(check("A: comparison with two or three other jurisdictions", len(jur) >= 2, f"jurisdictions in Application: {jur}"))

    # --- Conclusion
    n_issues = len(items)
    answered = set(re.findall(r"\bIssue (\d)|\b[Oo]n the (first|second|third|fourth|fifth)\b|\b(first|second|third|fourth|fifth) (?:issue|question)", concl, re.I))
    res.append(check("C: Conclusion answers each issue in order",
                     n_issues and len(answered) >= n_issues, f"{len(answered)} issue references in Conclusion for {n_issues} issues"))
    verdict = re.findall(r"(fully|largely|partly|partially) agree\w*|\bdisagree\w*", concl, re.I)
    vm = re.search(r"(fully|largely|partly|partially) agree\w*|\bdisagree\w*", concl, re.I)
    res.append(check("C: a graded verdict (fully / largely / partly agree, or disagree)", vm,
                     f"verdict phrase: {vm.group(0) if vm else 'none'}"))
    # in the Conclusion cases usually appear by italic short name (*Sivarasa*)
    ccases = sorted(set(c.strip("*") for c in CASE.findall(concl)) |
                    set(re.findall(r"(?<!\*)\*([A-Z][A-Za-z' ]{2,40})\*(?!\*)", concl)))
    res.append(check("C: the verdict names Malaysian authorities", len(ccases) >= 1, f"cases named in Conclusion: {ccases}"))
    earlier = body.replace(concl, "")
    new = [c for c in ccases if c not in earlier and c.split(" v")[0].split()[-1] not in earlier]
    res.append(check("C: textbook ILAC rule, no authority appears for the first time in the Conclusion "
                     "(the skill allows earlier Malaysian cases there)", not new,
                     f"first seen in Conclusion: {new}" if new else "every case in the Conclusion was introduced earlier"))

    # --- Verification
    pins = len(re.findall(r"\(paras?\.\s*\d", body)) + len(re.findall(r"\bat paras?\.\s*\d|\bpara\.\s*\d+\)", body))
    need = 10 if is_case else 3
    res.append(check(f"V: paragraph pinpoints on statements about judgments (at least {need})", pins >= need, f"{pins} pinpoints"))
    wn = [k for k in ("Status:", "Verified on", "Still to verify") if k in notes]
    res.append(check("V: working notes carry Status, Verified on and Still to verify, and stay out of the report",
                     len(wn) == 3, f"found in notes: {wn}"))
    ref_lines = [l for l in refs.splitlines() if l.strip()]
    ital = [l[:60] for l in ref_lines if re.search(r"\bv\.? ", l.split(",")[0]) and l.lstrip().startswith("*")]
    res.append(check("V: case names are plain (not italic) in the reference list", ref_lines and not ital,
                     f"{len(ref_lines)} references; italic case names: {ital or 'none'}"))
    orphans = []
    for l in ref_lines:
        key = re.split(r"[,(.]", l.strip().lstrip("*"))[0].strip()
        short = key.split(" v")[0].split(" bin ")[0].split(" & ")[0]
        probe = short.split()[-1] if " v" not in key and len(short.split()) > 3 else short
        if probe and probe not in body and short.split()[0] not in body:
            orphans.append(key[:40])
    res.append(check("V: every reference is cited in the text", not orphans, f"not found in text: {orphans or 'none'}"))
    marks = len(re.findall(r"\[[^\]]*verify[^\]]*\]", body, re.I))
    res.append(check("V: unverified points are marked rather than asserted", True,
                     f"{marks} '[... verify]' marks in the report text (informational)"))

    # --- Format
    docx = sorted(out.glob("*.docx"))
    ok_name = [d.name for d in docx if re.fullmatch(r"COM741_ILAC_[A-Za-z0-9]+_rev\d+\.docx", d.name)]
    res.append(check("F: Word file named COM741_ILAC_<ShortCase>_rev<N>.docx", ok_name, f"docx files: {[d.name for d in docx]}"))
    if docx:
        p = subprocess.run([sys.executable, check_format, str(docx[0])], capture_output=True, text=True)
        res.append(check("F: the skill's check_format.py passes on the Word file (re-run independently)",
                         p.returncode == 0, " ".join(p.stdout.split())[:300]))
    else:
        res.append(check("F: the skill's check_format.py passes on the Word file (re-run independently)", False, "no docx"))
    tables = re.findall(r"^\*\*Table (\d+)\*\*\s*$", body, re.M)
    refd = [n for n in tables if len(re.findall(rf"Table {n}\b", body)) >= 2]
    res.append(check("F: tables are numbered, titled and referred to in the text",
                     len(tables) == len(refd), f"tables: {tables}; referred to: {refd}"))

    # --- Task-specific
    if is_case:
        th = re.search(r"This (report|analysis|paper) argues", intro)
        res.append(check("Task: the Introduction opens with the case and states a thesis", th,
                         "thesis sentence found" if th else "no 'This report argues' sentence"))
        res.append(check("Task: about 3,000 words of body text (2,700 to 3,300)", 2700 <= bw <= 3300, f"{bw} body words"))
    if eval_name.startswith("incident-report"):
        ca = re.search(r"confirmed", facts, re.I) and re.search(r"alleg|reported|unconfirmed|not confirmed", facts, re.I)
        res.append(check("Task: timeline separates confirmed from alleged facts", ca, "both terms present" if ca else "missing"))
        st = re.search(r"(as (at|of)|checked)[^.\n]{0,40}(20\d\d)", facts + notes, re.I)
        res.append(check("Task: current status given with the date checked", st, st.group(0) if st else "no dated status"))
        am = re.search(r"grossly offensive", body) and re.search(r"2025", body)
        res.append(check("Task: the 2025 amendment to s. 233 is covered", am, "'grossly offensive' and 2025 present" if am else "missing"))
        hq = re.search(r"Heidy Quah|\*Quah\*", body) and re.search(r"2026", body)
        res.append(check("Task: the Federal Court's 2026 ruling on s. 233 is covered", hq, "Heidy Quah (2026) present" if hq else "missing"))
        res.append(check("Task: default length, 3,500 to 5,000 words of body text", 3500 <= bw <= 5000, f"{bw} body words"))
    if eval_name.startswith("scenario"):
        res.append(check("Task: within the brief's 1,500-word maximum", bw <= 1500, f"{bw} body words"))
        res.append(check("Task: the brief's single theoretical framework rule is followed", len(theories) == 1, f"lenses found: {theories}"))
        both = re.search(r"^##.*influencer", app, re.M | re.I) and re.search(r"^##.*(TikTok|platform)", app, re.M | re.I)
        res.append(check("Task: influencer and platform analysed separately", both, f"Application subsections: {asubs}"))
        osa = re.search(r"Online Safety Act", body) and re.search(r"in force", body)
        res.append(check("Task: the Online Safety Act 2025 is treated as in force", osa, "present" if osa else "missing"))

    extra = run_dir / "judgements.json"
    if extra.exists():
        res.extend(json.loads(extra.read_text()))
    passed = sum(r["passed"] for r in res)
    summary = {"passed": passed, "failed": len(res) - passed, "total": len(res), "pass_rate": round(passed / len(res), 2)}
    stats = {"body_words": bw, "application_words": aw, "application_share_pct": share,
             "issues": n_issues, "pinpoints": pins, "references": len(ref_lines)}
    (run_dir / "grading.json").write_text(json.dumps({"expectations": res, "summary": summary, "stats": stats}, indent=2, ensure_ascii=False) + "\n")
    return res, summary, stats


def main():
    it, check_format = Path(sys.argv[1]), sys.argv[2]
    for ev in sorted(it.glob("eval-*")):
        for run in sorted(ev.glob("with_skill/run-*")):
            if not (run / "outputs" / "draft.md").exists():
                print(f"{ev.name}: no draft.md yet")
                continue
            res, summary, stats = grade(run, ev.name[5:], check_format)
            print(f"\n{ev.name}: {summary['passed']}/{summary['total']}  {stats}")
            for r in res:
                print(("  PASS " if r["passed"] else "  FAIL ") + r["text"] + "  [" + r["evidence"] + "]")


if __name__ == "__main__":
    main()
