---
name: "chapter-discussion-checker"
description: "Check that a thesis Chapter 4 or 5 discussion links back to Chapter 2: new sources, unsupported findings and studies never revisited. Use for discussion, findings or Bab 4/5 requests."
---

# Chapter 4-5 discussion checker

## The rule being checked
The lecturer's rule: literature discussed in Chapter 2 comes back in Chapter 4 or 5, and no new literature first appears there. Supervisors differ on small exceptions (a method source, an unexpected finding), so flag rather than delete, and follow the supervisor.

## 1. Get the inputs
Chapter 2, Chapter 4 and/or 5, research questions or objectives, and the reference list if available. Say which chapter is missing and check only what you can. For a review-based thesis (the review is the study), also get the list of included papers: those are the data, so citing them in Chapter 4 is not "new" even if Chapter 2 mentions them only briefly or not at all. List them separately.

## 2. Compare citations
Extract the text (pandoc for .docx, pdftotext for .pdf), save each chapter as a .txt, then run for APA-style citations:

```python
import re
NAME = r"[A-Z][A-Za-z'’\-]+"
CONN = r"(?:\s+(?:et al\.?|dan rakan-rakan|(?:&|and|dan)\s+" + NAME + r"))?"
YEAR = r"(?:19|20)\d{2}[a-z]?"
def cites(text):
    found = set()
    for m in re.finditer(r"(" + NAME + r")" + CONN + r"(?:,\s*|\s*\()(" + YEAR + r")", text):
        found.add((m[1], m[2]))
    return found
ch2 = cites(open("ch2.txt").read())
later = cites(open("ch45.txt").read())
print("Only in Ch4/5:", sorted(later - ch2))
print("Never revisited:", sorted(ch2 - later))
```

The script is a first pass. Read both chapters and confirm each hit: it can miss organisation authors, multi-word names and second works in "(Lee, 2019, 2021)", and can pick up dates that aren't citations. For numbered styles, match by reference number by hand.

## 3. Check each finding
For every finding or theme, record:
- which research question it answers
- which Chapter 2 studies speak to it
- the relation: supports, contradicts, extends, or not addressed
- whether the text explains why (sample, setting, method, time), not just "consistent with X"

Also flag: results repeated without interpretation, new results appearing in the discussion, claims stronger than the data, and theory from Chapter 2 that never returns.

Not every Chapter 2 source must come back: definitions and background are fine. A study that speaks directly to a finding and is left out is the serious gap, above all if it disagrees.

## 4. Report
Reply in the user's language:
1. Verdict in two lines.
2. Table: Finding | RQ | Chapter 2 studies | Relation | Gap.
3. New sources in Ch4/5, each with the fix: add to Chapter 2, or remove.
4. Unrevisited studies that matter, and where they fit.
5. Suggested sentences for the biggest gaps, marked as drafts.

Never invent a study, a finding or what a source says. If you haven't read a source, say the link rests only on how Chapter 2 describes it. The user writes the final text.