---
name: citation-check
description: "Keep the findings and discussion of a thesis or paper tied to its own literature review. Use whenever writing, drafting or redoing a findings or discussion section or chapter (dapatan, perbincangan, Bab 4 or 5) for someone's thesis or manuscript, even if they don't mention the literature review, so no outside or invented study gets cited. Also use to check an existing discussion against the literature review (sorotan literatur, kajian lepas, RRL): sources cited later but never reviewed, studies reported differently from the review, and reviewed studies that never return. Not for critiquing a paper's quality, formatting references, or writing the literature review itself."
---

# Citation check

## What this guards

The literature review is the closed list of studies a thesis or paper may lean on. Three things go wrong after it:

1. **Outside study**: the findings or discussion cite a study the review never mentions.
2. **Misreported study**: a study is in the review, but the later text says something about it the review does not say.
3. **Dropped study**: a study the review presents as speaking directly to a finding never comes back.

The first two are how a draft ends up with studies nobody read. This skill finds them in text that exists (**check**) and keeps them out of text you write (**draft**).

Go by the role of a section, not its number. The literature review may be Chapter 2, a section of a journal paper, or "Sorotan Literatur". Findings and discussion may be one chapter, two, or part of a conclusion.

This is not a critique. Say nothing on method quality, argument strength or writing style unless asked; another skill does that.

## Stages and models

| Stage | Job | Model | Why this model |
|---|---|---|---|
| 1. Ledger | List every study in the review and what the review says about it | Haiku | Reading and listing; high volume, little judgment |
| 2. Map or draft | Tie findings to ledger studies, or write the draft from the ledger | Sonnet | Needs judgment on relevance and clear prose |
| 3. Guard | Recheck the stage 2 output against the source text, line by line | Opus | The last gate; a miss here reaches the user |

When you can start subagents and choose their model, give each stage to a subagent on the model above and pass it the file paths, not your summary. The guard never runs in the background: start it, wait for its answer, fix what it found, and only then reply. The guard gets the review text, the later text and the stage 2 output, with no word on what you expect it to find.

When you cannot choose models or start subagents, do the three stages yourself in this order. The guard is still its own pass: reread the review text itself, not your ledger and not your memory of it.

## Stage 1: the ledger

Inputs: the literature review, the findings and/or discussion (or the results to draft from), and the research questions. The reference list helps. If the review is missing, stop and ask for it: without it there is nothing to check against. Say what else is missing and check only what you can.

Get plain text (pandoc for .docx, pdftotext for .pdf), then run the bundled script:

```bash
python3 scripts/cite_compare.py review.txt later.txt
```

It lists the studies allowed, those cited later but outside the review, those not revisited, and pairs that may be one study cited two ways. It reads author-date styles in English and Malay. For numbered styles, match through the reference list by hand.

The script is a first pass. Read both texts and confirm every hit, then write the ledger:

| Study | What the review says about it | Where |
|---|---|---|
| Lee (2019) | Trust predicted e-wallet use among 312 Malaysian undergraduates | Section 2.3, para 2 |

Keep the middle column close to the review's own words. It is the only description of that study you may use later.

Matching rules:
- One study cited two ways is one study: "Ahmad et al. (2018)" and "Ahmad, Chong and Lim (2018)"; an organisation and its acronym; a Malay name cited by a different part of the name; an obvious spelling slip. Report the inconsistency as a small fix, not as an outside study.
- Same author with a different year is a different study until the reference list shows otherwise. Flag it and ask.
- "As cited in" counts for the study that was read. The original needs its own place in the review.
- In a review-based study (systematic or scoping review), the included papers are the data. Citing them in the findings is not outside. List them separately.

## Stage 2, check: map an existing text

For every citation in the findings and discussion, give one status:

- **In the review, consistent**
- **In the review, misreported**: quote both passages
- **Outside the review**
- **Unclear**: possibly the same study as a ledger entry; say what would settle it

For every finding or theme, record the research question it answers, the ledger studies that speak to it, the relation (supports, contradicts, extends, not addressed), and whether the text explains why rather than stopping at "consistent with X".

Then list dropped studies. Not every review source must return: definitions and background can stay behind. A study the review presents as bearing on a finding and that never returns is the gap that matters, most of all when it disagrees with the finding.

## Stage 2, draft: write from the ledger

- Cite only ledger studies. A study you know from elsewhere stays out, however well known and however well it fits.
- Say about a study only what the ledger says. Do not add a sample size, country, year, method or result the review does not give.
- When no ledger study speaks to a finding, write the finding without a citation and mark it `[no study in the literature review addresses this]`. Do not name a candidate source from memory. Describe the kind of study to look for, so the user can find one, read it and add it to the review first.
- Report the user's own results exactly as given. Do not round, strengthen or extend them.
- State each relation and its reason: supports, contradicts or extends, and what in the sample, setting, method or time could explain it. Mark a reason the review does not support as your suggestion.

## Stage 3: the guard

Run this on the finished stage 2 output before the user sees it.

1. **Every citation in the output**: find it in the review text. Run `cite_compare.py` with the output as the later file when you can. Anything outside is removed from a draft, or confirmed as a flag in a check.
2. **Every statement about a study**: reread the review passage. Direction of the result, who was studied, where and how must match, with no detail added.
3. **Every "outside" flag**: search the review again for the surname, a spelling variant and the acronym. A study the review does cite must not be called outside.
4. **Every "dropped" flag**: search the later text the same way.
5. **The user's own results**: numbers and directions match what the user gave.

Fix each failure, then recheck the parts you changed. A draft goes out only when checks 1, 2 and 5 pass with nothing left to fix. If something cannot be settled from the texts given, say so in the report instead of guessing.

The guard is not the last step; the report is. The user has seen nothing so far: not the ledger, not the stage 2 output, not any working file. Once the guard has answered, your next message is the full report below, written out in the reply. Never end on a note that the check is done or that the report is coming.

## Report

Reply in the user's language.

**Check:**
1. Verdict in two lines.
2. Outside studies, each with where it appears and the fix: add it to the review, or remove it.
3. Misreported studies, each with both passages side by side.
4. Dropped studies that matter, and the finding each belongs with.
5. Table: Finding | RQ | Review studies | Relation | Gap.
6. Citation inconsistencies and unclear cases.
7. Guard line.

**Draft:**
1. The draft.
2. Findings with no study in the review, and the kind of source to look for.
3. Guard line.

The guard line reads: `Guard: N citations checked, N in the review, N statements matched to the review, N corrected before sending.`

Supervisors differ on small exceptions, such as a method source or a study brought in for an unexpected finding. Flag, give the fix, and let the user and supervisor decide. The user writes the final text.
