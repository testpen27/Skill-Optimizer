#!/usr/bin/env python3
"""Check a resume content file (or any text file) for personal details that should not
be in it.

    python3 pii_scan.py resume-content.md
    python3 pii_scan.py resume-content.md --allow email,phone

It reports the kind of detail and the line number only. It never prints the value it
found, so its output is safe to show in a chat or a log. Exit code 0 means nothing was
found, 1 means something was.

A content file written in token mode should pass with no findings: contact details are
`{{tokens}}` there, and the real values live only in the private contact file. Do not
point this script at the private contact file; there is nothing to learn from that.

Standard library only. No network access. Pattern matching is a safety net, not proof:
it misses details written in unusual ways and occasionally flags an ordinary number.
"""

from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

CHECKS: list[tuple[str, str, re.Pattern]] = [
    ("email", "email address",
     re.compile(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}")),
    ("national_id", "national identity number (MyKad / NRIC format)",
     re.compile(r"(?<!\d)\d{6}-?\d{2}-?\d{4}(?!\d)")),
    ("national_id", "national identity number (US SSN format)",
     re.compile(r"(?<!\d)\d{3}-\d{2}-\d{4}(?!\d)")),
    ("phone", "phone number",
     re.compile(r"(?<![\w.])\+?\(?\d{1,4}\)?(?:[\s.-]?\(?\d{2,4}\)?){2,4}(?![\w.])")),
    ("id_label", "identity document label (IC, NRIC, passport, SSN)",
     re.compile(r"\b(?:IC|NRIC|MyKad|passport|SSN|social security|national id)"
                r"\s*(?:no\.?|number|#)?\s*[:：]", re.I)),
    ("birth", "date of birth or age",
     re.compile(r"\b(?:date of birth|d\.?o\.?b\.?|born on|tarikh lahir|umur|age)\s*[:：]",
                re.I)),
    ("protected", "marital status, religion, race, gender or nationality line",
     re.compile(r"\b(?:marital status|status perkahwinan|religion|agama|race|bangsa|"
                r"gender|jantina|sex|nationality|warganegara)\s*[:：]", re.I)),
    ("address", "street address",
     re.compile(r"\b(?:no\.?\s*\d+[A-Za-z]?,?\s+)?(?:jalan|jln|lorong|persiaran|lebuh|"
                r"taman)\s+[A-Za-z0-9]", re.I)),
    ("address", "street address",
     re.compile(r"\b\d{1,5}[A-Za-z]?\s+(?:[A-Z][a-z]+\s){1,3}"
                r"(?:Street|St\.|Road|Rd\.|Avenue|Ave\.|Lane|Drive|Boulevard)\b")),
    ("money_private", "salary or bank detail",
     re.compile(r"\b(?:current salary|expected salary|gaji|bank account|"
                r"account no\.?|iban)\s*[:：]", re.I)),
]

# Lines that look like dates or DOIs produce digit runs that are not phone numbers.
DATE_LIKE = re.compile(r"(?:19|20)\d{2}\s*[–-]\s*(?:(?:19|20)\d{2}|Present)|"
                       r"(?<!\d)(?:19|20)\d{2}-\d{2}-\d{2}(?!\d)|"
                       r"\b\d{1,3}\(\d{1,3}\)|doi\.org|\bpp?\.\s*\d", re.I)


def scan(text: str, allow: set[str]) -> list[tuple[int, str]]:
    findings: list[tuple[int, str]] = []
    for number, line in enumerate(text.splitlines(), start=1):
        seen_here: set[str] = set()
        for kind, label, pattern in CHECKS:
            if kind in allow or label in seen_here:
                continue
            match = pattern.search(line)
            if not match:
                continue
            if kind == "phone":
                digits = re.sub(r"\D", "", match.group(0))
                if len(digits) < 8 or len(digits) > 15 or DATE_LIKE.search(line):
                    continue
            seen_here.add(label)
            findings.append((number, label))
    return findings


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("files", nargs="+")
    parser.add_argument("--allow", default="",
                        help="comma-separated kinds to skip: email, phone, national_id, "
                             "id_label, birth, protected, address, money_private")
    args = parser.parse_args()
    allow = {a.strip() for a in args.allow.split(",") if a.strip()}

    total = 0
    for name in args.files:
        path = Path(name)
        if "private" in path.name.lower():
            print(f"{path}: skipped. This looks like the private contact file; it is "
                  "meant to hold contact details and should not be scanned or opened.")
            continue
        findings = scan(path.read_text(encoding="utf-8", errors="replace"), allow)
        total += len(findings)
        if not findings:
            print(f"{path}: no personal details found.")
        for number, label in findings:
            print(f"{path}: line {number}: {label}")
    if total:
        print(f"\n{total} finding(s). Replace contact details with tokens such as "
              "{{email}}, and remove anything the resume does not need.")
    return 1 if total else 0


if __name__ == "__main__":
    sys.exit(main())
