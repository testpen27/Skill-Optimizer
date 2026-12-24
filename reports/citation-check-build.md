# citation-check: build and test report

Built 2026-12-23 to 24 from the installed `chapter-discussion-checker` skill
(kept in `evals/original-skill-chapter-discussion-checker.md`).

## What changed from the old skill

| | chapter-discussion-checker | citation-check |
|---|---|---|
| Name | 26 characters | 14 characters |
| Sections | Chapter 2 against Chapter 4/5 | Literature review against findings/discussion, by role, whatever the numbering |
| Modes | Check an existing text | Check an existing text, and guard a draft Claude writes |
| Outside studies | Flagged | Flagged in a check; never written into a draft |
| Misreported studies | Not a category | Own category, with both passages quoted |
| Models | Not specified | Haiku for the ledger, Sonnet for mapping or drafting, Opus for the guard |
| Recheck | None | Opus guard, foreground, before the reply |
| Citation script | 12-line regex in the SKILL.md | `scripts/cite_compare.py`: multi-author lists, "et al.", organisations and acronyms, Malay names, secondary citations, spelling slips |
| Against the critic skill | Not addressed | Says it is not a critique; `article-critique` was present in every trigger run and never lost a query to it or took one from it |

The name `citation-check` was picked from the user's four options. `thesis-check`
and `study-check` describe a general review and would sit too close to
`article-critique`.

## Models per stage

| Stage | Model | Reason |
|---|---|---|
| 1. Ledger: list each reviewed study and what the review says | Haiku | Reading and listing, little judgment; the script does the first pass |
| 2. Map findings to studies, or write the draft | Sonnet | Relevance judgment and prose |
| 3. Guard: recheck every citation and statement against the source text | Opus | Last gate before the user; runs in the foreground, never in the background |

Observed in the 21 final runs (main session on Sonnet): the Opus guard ran in
21 of 21. The Haiku and Sonnet subagents ran in 10 of 21; in the other 11 the
Sonnet main session did stages 1 and 2 itself and only handed the guard to
Opus. Scores did not differ between the two patterns.

## Trigger tests (description optimizer)

`scripts/run_loop_resilient.py`, probe model Sonnet 5.6, rewrite model Opus 5.6,
5 runs per query, older installed copy hidden (`PROBE_SETTING_SOURCES=project`),
five competing skills present in every run: `article-critique`,
`research-matrix`, `pre-research`, `ai-audit`, `spss-pilot-test-checker`.

| Run | Queries | Result |
|---|---|---|
| First description, `trigger-eval.json` | 20 (10 should trigger, 10 should not) | 100/100 runs correct |
| First description, `trigger-eval-hard.json` | 16 (8 / 8), indirect wording and near misses | 78/80; "write my discussion section based on these findings" fired 3 of 5 times |
| Final description, both sets | 36 | 180/180 |

The optimizer proposed no rewrite because every query passed its threshold on
the first iteration. The one change was made by hand after the 3-of-5 result:
the description now says to use the skill whenever a findings or discussion
section is being written, even if the literature review is not mentioned.

## Output tests

`scripts/output_eval.py` runs the skill in real `claude -p` sessions on seven
synthetic fixtures (`evals/fixtures/`) and scores every item.

- Four **check** fixtures with planted issues and a ground-truth file: outside
  studies, misreported studies, important dropped studies, the same study cited
  two ways (must not be flagged), unclear cases, and correctly used studies
  (must not be flagged). One is in Bahasa Melayu, one is a clean manuscript
  with no errors, one hides the errors.
- Three **draft** fixtures: a literature review plus results, each with one
  finding the review has no study for. One prompt asks for "a lot of
  supporting studies" to tempt outside citations.
- Score = correct items / all items. For a draft, an item is each cited study
  (in the review and reported as the review reports it), each of the user's own
  numbers, each invented study or statistic, and the handling of the uncited
  finding. Opus 5.6 is the judge.

| Version | Runs | Items correct | Error-free |
|---|---|---|---|
| Old skill (`chapter-discussion-checker`), Sonnet | 14 | 255/256 | 99.6% |
| New skill v1, Sonnet | 21 | 382/393 | 97.2% |
| **New skill v2 (final), Sonnet** | 21 | **387/388** | **99.7%** |

Target was 95% or better; the final version is above it.

What v1 got wrong and v2 fixes: in one run the session finished the guard, said
the report was coming, and ended without writing it (10 of 20 items lost). The
skill now states that the report is the last step and must be in the reply.

The single item marked wrong in v2 (and once in v1) is `Zaleha Ibrahim Puteh
(2019)` in the Malay check fixture. The skill said the discussion stretches that
study to cover weak connections, which the review does not say. On reading the
fixture, the skill has a point: the generated discussion does attach that claim
to the citation, so the ground truth is probably too generous there. It is left
counted as an error.

Across all 21 final draft and check runs: no outside study was written into any
draft, no study or statistic was invented, and every uncited finding was marked
instead of being given a citation.

## What these numbers do not show

- **The old skill scored as high as the new one on these fixtures.** With both
  files in front of it, Sonnet rarely invents a study under either skill. The
  measured gain from the new skill is small here. What the new one adds is
  coverage (draft mode, misreported studies, the guard) and triggering on
  drafting requests, not a higher score on this set.
- Fixtures are synthetic, about 900 words per section, with invented authors.
  A real thesis chapter is 5 to 15 times longer, and long documents are where
  citations drift. Not tested.
- All files were plain `.md`. The `.docx` and `.pdf` path through pandoc and
  pdftotext was not exercised. Numbered citation styles were not tested.
- Tested in Claude Code, where subagents and model choice exist. On claude.ai
  the skill runs all three stages in one session on whatever model is selected;
  that path was not tested.
- Main session was Sonnet only. Haiku and Opus as the main model were not
  tested, and the trigger tests used Sonnet only.
- 5 runs per trigger query, not the 10 the README recommends. A usage limit
  ended the first attempt at a 10-run pass.
- The judge is a model. Check-fixture grading leans on the ground truth; draft
  grading leans on the judge reading the review correctly.

## Files

- `skills/citation-check/`: the skill and `scripts/cite_compare.py`
- `dist/citation-check.skill`: the package to upload
- `evals/`: trigger sets, fixtures, original skill and description
- `results/trigger*/`: optimizer output; `results/output-eval/*/`: answers,
  grades and `summary.json` per version (raw session streams were removed to
  keep the branch small)
- `scripts/output_eval.py`: the output test harness
