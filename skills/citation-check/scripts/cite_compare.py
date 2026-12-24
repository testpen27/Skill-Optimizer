#!/usr/bin/env python3
"""Compare author-date citations between a literature review and a later
section (findings, discussion, or a draft of either).

Usage:
    python3 cite_compare.py LITREVIEW.txt LATER.txt [--json]

Prints four lists:
  ALLOWED        every study cited in the literature review
  OUTSIDE        cited in the later section, absent from the review
  NOT REVISITED  cited in the review, absent from the later section
  POSSIBLE SAME  pairs with the same year and a shared name word, which may be
                 one study cited two ways (a spelling slip, "et al." against
                 the full author list, a Malay name cited by a different part)

It is a first pass. It reads author-date styles (APA, Harvard) in English and
Malay. It does not read numbered styles such as [3] or superscripts: for those
it says so and the matching has to be done from the reference list.
"""
import json
import re
import sys

YEAR = r"(?:(?:19|20)\d{2}[a-z]?|n\.d\.|t\.t\.)"
PARTICLES = {"bin", "binti", "bt", "b.", "a/l", "a/p", "van", "von", "de", "der",
             "den", "del", "della", "di", "da", "la", "le", "al", "el", "ibn",
             "of", "for", "the", "on", "and"}
LEAD_IN = {"see", "also", "e.g.", "eg", "cf.", "cf", "i.e.", "lihat", "juga",
           "contohnya", "seperti", "in", "by", "as", "from", "per", "and", "dan",
           "oleh", "menurut", "according", "to", "however", "similarly",
           "likewise", "moreover", "furthermore", "although", "while", "whereas",
           "unlike", "like", "both", "kajian", "dapatan", "study", "studies",
           "namun", "walau", "bagaimanapun", "selain", "itu", "manakala",
           "sebaliknya", "thus", "hence", "then", "since", "because", "when",
           "where", "but", "yet", "for", "with", "the", "a", "an", "later",
           "earlier", "more", "recently", "indeed", "notably", "here", "berbeza",
           "dengan", "selari", "seperti", "kerana", "apabila", "malah"}
CONNECTORS = r"(?:\s+et\s+al\.?|\s+dan\s+rakan-rakan|\s+dan\s+rakan|\s+and\s+colleagues)"
WORD = r"[A-Z][\w'’\-]*\.?"
UNIT = (r"(?:" + WORD + r")(?:\s+(?:" + WORD +
        r"|bin|binti|bt|van|von|de|der|den|del|della|di|da|la|le|al|of|for|the|on))*")
# "Lee", "Lee and Tan", or the APA list "Ahmad, Chong, and Lim"
NAME_SEQ = (r"(?:" + UNIT + r"(?:,\s+" + UNIT + r")+,?\s+(?:and|&|dan)\s+" + UNIT +
            r"|" + UNIT + r"(?:\s+(?:and|&|dan)\s+" + UNIT + r")?)")
PLACE_PREPS = {"in", "at", "from", "across", "within", "throughout", "di",
               "dari", "ke", "near", "around"}
SECONDARY = r"\b(?:as cited in|cited in|as quoted in|dipetik dalam|dipetik daripada|dalam)\b"


def norm_author(raw):
    """Lowercased first author with lead-in words and co-authors stripped."""
    s = raw.strip().strip(",;:")
    s = re.sub(r"\s+", " ", s)
    s = re.split(r" & | and | dan | et al|\bet al\b", s)[0].strip()
    s = re.sub(r"\b(?:e\.g\.|i\.e\.|cf\.),?", " ", s)
    # Drop lead-in words ("However, Lee"), then keep the first author only.
    words = s.split(" ")
    while words and words[0].lower().strip(".,") in LEAD_IN:
        words = words[1:]
    s = " ".join(words).split(",")[0].strip(" .,'’")
    s = re.sub(r"[’']s$", "", s)
    return s.lower()


def sentence_at(text, pos):
    ends = [m.end() for m in re.finditer(r"(?<!\bal)(?<!\be\.g)(?<!\bi\.e)[.!?]['’\")]?\s+(?=[A-Z(])|\n", text)]
    start = max([e for e in ends if e <= pos], default=0)
    end = min([e for e in ends if e > pos + 1], default=len(text))
    return re.sub(r"\s+", " ", text[start:end]).strip()[:300]


def extract(text):
    """Return {(author, year): [context sentences]}."""
    found = {}

    def add(author_raw, year, pos):
        a = norm_author(author_raw)
        ALL_NAMES.setdefault((a, year.lower()), set()).update(tokens(author_raw.lower()))
        if not a or not re.search(r"[a-z]", a):
            return
        if a in LEAD_IN or a in {"table", "figure", "jadual", "rajah", "chapter", "bab", "section"}:
            return
        found.setdefault((a, year.lower()), [])
        ctx = sentence_at(text, pos)
        if ctx not in found[(a, year.lower())]:
            found[(a, year.lower())].append(ctx)

    # Parenthetical: (Lee, 2019; Tan & Wong, 2020a, 2020b, p. 4)
    for m in re.finditer(r"\(([^()]*?" + YEAR + r"[^()]*?)\)", text):
        inner = m.group(1)
        last_author = None
        for seg in re.split(r";|" + SECONDARY, inner):
            years = re.findall(YEAR, seg)
            if not years:
                continue
            author_part = re.split(YEAR, seg, maxsplit=1)[0]
            if re.search(r"[A-Za-z]{2}", author_part) and re.search(r"[A-Z]", author_part):
                last_author = author_part
            if last_author is None:
                continue  # a bare "(2019)" is handled by the narrative pass
            for y in years:
                add(last_author, y, m.start())

    # Narrative: Lee (2019), Lee and Tan (2019, 2021), Lee et al. (2019)
    narrative = re.compile(
        r"(" + NAME_SEQ + r")" + CONNECTORS + r"?(?:[’']s)?\s*\(\s*((?:" + YEAR +
        r")(?:\s*,\s*(?:" + YEAR + r"))*)[^()]*\)")
    for m in narrative.finditer(text):
        author = m.group(1)
        before = text[max(0, m.start() - 12):m.start()].split()
        for y in re.findall(YEAR, m.group(2)):
            add(author, y, m.start())
            if "," in author:
                # "Ahmad, Chong and Lim (2018)" is a list of authors, but
                # "in Peru, Duarte and Villaseca (2018)" starts with a place.
                # Keep the second reading as an alternative; compare() picks.
                key = (norm_author(author), y.lower())
                alt = (norm_author(author.split(",", 1)[1]), y.lower())
                place = bool(before) and before[-1].lower() in PLACE_PREPS
                LIST_ALTS.setdefault(id(found), {})[key] = (alt, place)
    return found


ALL_NAMES = {}  # (first author, year) -> every name word in the citation
LIST_ALTS = {}  # per extraction: list-form key -> (alternative key, place hint)


def settle_lists(mine, other):
    """Resolve "X, Y and Z (Year)": author list, or a place before the authors?"""
    for key, (alt, place) in LIST_ALTS.get(id(mine), {}).items():
        if key not in mine:
            continue
        known = alt in other or alt in mine
        if (known and key not in other) or (place and key not in other):
            mine.setdefault(alt, [])
            mine[alt] += [c for c in mine.pop(key) if c not in mine[alt]]
            ALL_NAMES.setdefault(alt, set()).update(ALL_NAMES.get(key, set()))


def tokens(author):
    return {t for t in re.split(r"[\s,&.]+", author)
            if len(t) >= 3 and t not in PARTICLES and t not in LEAD_IN and t != "et"}


def similar(a, b):
    if tokens(a) & tokens(b):
        return True
    # acronym against full name: WHO / World Health Organization
    for short, long in ((a, b), (b, a)):
        initials = "".join(w[0] for w in long.split() if w not in PARTICLES)
        if len(short) >= 2 and " " not in short and short == initials:
            return True
    # one-letter spelling slips: Rahman / Rahmen
    if abs(len(a) - len(b)) <= 1 and len(a) >= 5:
        diff = sum(1 for x, y in zip(a, b) if x != y) + abs(len(a) - len(b))
        return diff <= 1
    return False


def compare(review_text, later_text):
    review, later = extract(review_text), extract(later_text)
    settle_lists(review, later)
    settle_lists(later, review)
    outside = sorted(set(later) - set(review))
    unrevisited = sorted(set(review) - set(later))
    possible = []
    for (a, y) in outside:
        for (b, z) in sorted(review):
            if a == b and y != z:
                possible.append({"later": [a, y], "review": [b, z],
                                 "why": "same author, different year"})
            elif y == z and a != b and (similar(a, b) or
                                        ALL_NAMES.get((a, y), set()) & ALL_NAMES.get((b, z), set())):
                possible.append({"later": [a, y], "review": [b, z],
                                 "why": "same year, similar name"})
    return {
        "allowed": [{"author": a, "year": y, "context": review[(a, y)][:2]} for a, y in sorted(review)],
        "outside": [{"author": a, "year": y, "context": later[(a, y)][:2]} for a, y in outside],
        "not_revisited": [{"author": a, "year": y, "context": review[(a, y)][:1]} for a, y in unrevisited],
        "possible_same": possible,
        "numbered_style": bool(len(re.findall(r"\[\d+(?:[,\-–]\s*\d+)*\]", later_text)) >= 3
                               and not later),
    }


def main():
    args = [a for a in sys.argv[1:] if a != "--json"]
    if len(args) != 2:
        sys.exit(__doc__)
    review_text = open(args[0], encoding="utf-8", errors="replace").read()
    later_text = open(args[1], encoding="utf-8", errors="replace").read()
    out = compare(review_text, later_text)
    if "--json" in sys.argv:
        print(json.dumps(out, indent=2, ensure_ascii=False))
        return
    if out["numbered_style"]:
        print("No author-date citations found, but numbered citations such as [3] are "
              "present. Match them through the reference list by hand.")
        return
    print(f"ALLOWED ({len(out['allowed'])}): studies cited in the literature review")
    for r in out["allowed"]:
        print(f"  {r['author']} {r['year']}")
    print(f"\nOUTSIDE ({len(out['outside'])}): cited later, absent from the review")
    for r in out["outside"]:
        print(f"  {r['author']} {r['year']}  <- {r['context'][0]}")
    print(f"\nNOT REVISITED ({len(out['not_revisited'])}): in the review, absent later")
    for r in out["not_revisited"]:
        print(f"  {r['author']} {r['year']}  <- {r['context'][0]}")
    print(f"\nPOSSIBLE SAME ({len(out['possible_same'])}): confirm by reading both passages")
    for p in out["possible_same"]:
        print(f"  later {p['later'][0]} {p['later'][1]}  ~  review {p['review'][0]} {p['review'][1]}  ({p['why']})")


if __name__ == "__main__":
    main()
