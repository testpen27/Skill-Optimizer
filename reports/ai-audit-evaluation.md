# ai-audit: evaluation

## The skill

`skills/ai-audit/` merges two sources into one skill:

- the `ai-tell-audit` bundle: `SKILL.md`, the tiered catalogue
  (`references/tells.md`), vocabulary by model era (`references/dated.md`),
  human markers not to flag (`references/human-signals.md`), and
  `scripts/fingerprints.py`, a regex scan for tool markup;
- a section-by-section summary of Wikipedia's *Signs of AI writing*, now
  `references/wikipedia-signs.md`. `SKILL.md` points to it for wiki content,
  edit summaries and review comments, whose tells only it covers.

The skill was renamed from `ai-tell-audit` to `ai-audit`. The two uploaded
copies of `SKILL.md` were identical.

## Trigger evaluation

Eval set: `evals/ai-audit-trigger-eval.json`, 20 queries (10 should trigger,
10 near-misses such as grammar-only proofreading, fiction dialogue, a
detector script, DOI checking, an AI-use policy). The loop splits it into
12 train and 8 held-out queries. 5 runs per query; counts below are runs.

| Description | Train | Held-out | False fires |
|---|---|---|---|
| Original | 54/60 | 35/40 | 0 |
| Iteration 2 (applied) | 57/60 | 35/40 | 0 |
| Iteration 3 | 60/60 | 35/40 | 0 |
| Applied, confirmation run | 59/60 | 35/40 | 0 |

The held-out scores tie, so the loop keeps iteration 2. Iteration 3 reached
60/60 by quoting the em-dash training query nearly verbatim, which is
overfitting. The gain is on training queries only. The clearest one is the
"I use em dashes a lot in my newsletter" query: 0/5 under the original,
2/5 and 4/5 in two runs of the applied description. That spread is also a
reminder of how noisy 5 runs per query is.

The one held-out miss for every description asks Claude to "look back at
the product announcement you wrote earlier in this chat". A fresh `claude -p`
session has no such draft, so the query is probably unfair and should be
rewritten with the draft pasted in, or dropped.

## Measurement problems and fixes

- **Spend limit scored as zeros.** The first run hit the org spend limit.
  Upstream `run_eval` records any failed run as "did not trigger", so every
  should-trigger query scored 0/10. `trigger_probe.py` now retries a failed
  run and then raises an exception that stops the pass. Logs of that run
  were discarded; `results/ai-audit/run1-original-desc.log` is the clean rerun.
- **Old copy of the skill competing.** `ai-tell-audit` was synced into the
  container from the account and re-created on each `claude` start, so
  moving it aside did not hold. Runs used `PROBE_SETTING_SOURCES=project`
  (no user-level skills) and `PROBE_COMPETITORS` pointing at a copy of the
  synced skills minus `ai-tell-audit`, so the model still had realistic
  alternatives.
- 5 runs per query rather than the recommended 10, to stay under the spend
  limit.

## Files

- `results/ai-audit/run1-original-desc.log`: iterations 1-2 until the spend
  limit stopped the second test pass.
- `results/ai-audit/run2-resumed.log`, `results.json`: resumed from
  iteration 2; picks the applied description.
- `results/ai-audit/run3-confirm.log`, `results-run3.json`: confirmation run.
- `dist/ai-audit.skill`: packaged skill with the applied description.

## Version 2: explaining AI checker reports

### What changed

The skill now also helps a writer understand an AI checker's verdict, not
only whether their prose sounds machine-made. Added:

- `references/ai-checkers.md`: how Turnitin's detector works (sentence
  scores in context, qualifying text, the `*%` band for 1-19%, Turnitin's
  own false-positive figures, paraphraser and bypasser detection, the
  August 2026 merge into a single "AI-generated" category), how to read a
  report, how GPTZero differs, what can and cannot be said about why a
  sentence was flagged, and which revisions help versus what to avoid.
  Sourced from Turnitin's guides, FAQ, release notes and false-positive post
  (read October 2026), GPTZero's technology pages, and Liang et al. (2023).
- `scripts/checker_report.py`: splits a Turnitin AI Writing Report PDF into
  highlighted and unhighlighted prose sentences, excluding tables, headings,
  references and running headers. Self-test on a synthetic PDF.
- `SKILL.md`: a Checker mode, its workflow and output format, and two
  principles: a detector score is a different measurement from this audit,
  and the skill helps the writer, not the disguise (no humanizer tactics).
- Description: now covers detector results; excludes plagiarism and
  similarity reports. 1,005 characters.

### Grounding: one real report

Built from a Turnitin AI Writing Report a user shared. The PDF is not in
this repo. Version 3 below replaced the worked case with counts only, in
`references/observed-structures.md`. Findings that shaped the skill:

- Tables carried no highlights; full-sentence bullets were scored and
  mostly flagged.
- Highlights clustered on textbook definitions, signposting topic
  sentences, evenly built parallel bullets, recommendation openers and the
  generic conclusion. Unhighlighted prose clustered on the writer's own
  working with figures, their qualifications of sources, stated
  assumptions, and plain non-native phrasing.
- The tell catalogue did not predict the highlights: an unflagged sentence
  used a catalogue tell, while flagged definitions had none. This is why
  the skill now treats detector scores as a separate measurement.
- With tables excluded, flagged and unflagged sentences averaged the same
  length (about 20 words). An earlier count that included table text had
  suggested otherwise; the reference uses the corrected figure.

An end-to-end run (fresh `claude -p` session, only this skill installed,
the PDF and a plain "what does my Turnitin result mean" prompt) loaded the
skill, read `ai-checkers.md`, ran `checker_report.py`, and produced a
correct reading of the report, revision advice and the do-not list. It
promised no score.

### Trigger evaluation

The eval set gained five queries and one flip
(`evals/ai-audit-trigger-eval.json`; the previous set is kept as
`ai-audit-trigger-eval-v1.json`). The flip: "how do GPTZero and Turnitin's
detector work" was a should-not-trigger near-miss and is now in scope. New
near-misses: a plagiarism similarity score, and a script to bulk-download
reports.

Old and new descriptions on those six queries
(`evals/ai-audit-trigger-eval-checker-subset.json`), 5 runs each:

| Query | New | Old |
|---|---|---|
| Turnitin report PDF, "what does my score mean" | 5/5 | 2/5 |
| GPTZero "mixed" on a personal statement | 5/5 | 5/5 |
| 45% on Turnitin after Grammarly, what to revise | 5/5 | 5/5 |
| How do GPTZero and Turnitin work (should trigger) | 0/5 | 0/5 |
| Turnitin similarity score (should not) | 0/5 | 0/5 |
| Bulk-download script (should not) | 0/5 | 0/5 |
| **Correct runs** | **25/30** | **22/30** |

The gain is on the core case, a user bringing an actual report. The general
"how do detectors work" question fires under neither description: Claude
answers such questions directly, and the `learn` skill covers explanations.
Left as is rather than tuned to one query.

Regression check: the new description on the 19 unchanged queries
(`evals/ai-audit-trigger-eval-unchanged-subset.json`), 2 runs each, scored
36/38 with no false fires. Every should-trigger query fired 2/2 except the
"look back at the product announcement you wrote earlier" query, which has
failed under every description since version 1 (a fresh session has no
earlier draft). All ten near-misses stayed at 0/2. Only 2 runs per query,
to fit the session limit, so this rules out a broad regression rather than
measuring small changes.

Four earlier attempts at larger runs stopped on the account's session
limit (and one on a session restart); the probe aborted each cleanly rather
than recording zeros, and none of those partial runs are reported here.
Results: `results/ai-audit/checker-v2/`.

## Version 3: two layers, and reading a report by structure

December 2026.

### What changed

- **Two layers for Checker mode.** `references/ai-checkers.md` is now the
  base: only what Turnitin itself says (its four statements about text, and
  that each sentence is scored in the context of its neighbours), with links
  and read dates. A new file, `references/observed-structures.md`, is the
  second layer: what real reports showed, as counts and passage shapes, with
  the number of writers behind each observation and rules for adding
  further reports. It currently rests on one writer and two reports.
- **Structure first.** Checker mode now explains a report passage by
  passage: how the highlights fall, what kind of passage each block is, and
  where blocks start and stop. Single sentences come last.
- **`scripts/checker_report.py`** prints sentences in document order,
  grouped into blocks, and counts how the highlights fall (blocks, median
  and longest block, share of highlighted sentences in blocks of three or
  more). Self-test: 11 checks on a generated report.
- **Wording from a real document removed.** Version 2's worked case and its
  example sentences are gone from the skill. The Checker output example is
  invented.
- **Turnitin facts refreshed** from the report guide and FAQ (read 22
  December 2026): the supported languages, and that other languages get no
  AI score at all. Upload limits and file requirements were left out as
  unrelated to auditing.
- **Wikipedia's page re-read** at its 21 December 2026 revision; see the
  Wikipedia section below.

### What the reports showed about how Turnitin highlights

Measured on two reports from one writer (text not in this repo):

- 93% and 91% of highlighted sentences sat in blocks of three or more;
  median block 5 and 4 sentences; longest 21 and 8.
- Sentence features did not protect a sentence inside a highlighted
  passage. Sentences with a citation were highlighted at about the overall
  rate (16 of 25). Figures inside a highlighted list were highlighted.
- Between drafts, 10 of about 90 unedited sentences were cleared and 1
  became highlighted, most of them next to rewritten text.

These are in `references/observed-structures.md`, sections 2 to 4.

### Can the skill reproduce Turnitin's result?

Blind test. A helper model was given a report's prose sentences in order,
without the highlights, and asked to predict which sentences Turnitin
highlighted and the overall percentage. Scored against the real highlights.
"Agreement" is the share of sentences called correctly; guessing the more
common state for every sentence scores 64% on report A and 59% on report B.

| Run | Helper | Report | Estimate minus Turnitin's score | Agreement |
|---|---|---|---|---|
| No skill | Opus | A | -10 points | 63% |
| No skill | Sonnet | A | -11 | 63% |
| With skill (log built from this report) | Opus | A | 0 | 82% |
| With skill (log built from this report) | Sonnet | A | -7 | 58% |
| No skill | Opus | B | +11 | 59% |
| No skill | Sonnet | B | -5 | 66% |
| With skill (log built from report A only) | Opus | B | +20, +22 | 67%, 67% |
| With skill (log built from report A only) | Sonnet | B | +2, +6 | 75%, 63% |

Turnitin's own scores are left out of this file; only the gaps are shown.

Reading:

- **Report A with the skill is not a fair test.** The log was built from
  that report, and the Opus helper said so unprompted: it recognised the
  essay and used the log's own figures. Its exact match is a fit, not a
  prediction.
- **Report B is the fairer test**: the log was cut back to report A only,
  and report B is a later draft with about a third of it rewritten. Sentence
  agreement rose a little over no skill (63-75% against 59-66%), and the
  percentage estimates landed 2 to 22 points from Turnitin's.
- **The skill did not predict what a rewrite clears.** On the 38 rewritten
  or new sentences, Turnitin highlighted about a third; the helpers with the
  skill predicted half to four-fifths. Passage type alone over-predicts once the writer has
  reworked a passage in their own phrasing.
- **Models disagree with each other.** Opus with the skill ran about 20
  points high on report B; Sonnet was close. One run each, two for report B
  with the skill, so differences of a few points mean nothing.

Conclusion: the skill gets the ballpark and the passage-level picture, not
the same result as Turnitin. "Never promise a score" stays. The test also
shows what more reports from other writers would buy: every row in the log
is currently one writer's essay.

A made-up 33-sentence essay with no Turnitin result was then given to both
helpers with the skill. Both marked the same 18 sentences (the definition
and signpost, the matched list, the recommendation sequence and the closing
summary) and left the writer's own measurements, survey and limitations
unmarked. Their assumed ranges were 35-70% (best guess 55%) and 30-65%
(52%). Both said, from the skill's own wording, that the range is an
assumption resting on one writer and that a short essay can come out near
all or nothing.

Helper feedback that changed the log: there was no rule for a figure-heavy
item inside a signposted list, so a note on overlapping types and on short
passages was added to section 3.

### Wikipedia update

The four Wikipedia-based references were rebuilt from the page's 21
December 2026 revision (1392723742; previously 1374292905 of 11 September)
and its new Style and Markup subpages. What moved:

- **Now historical on the page:** heavy em dash use (2022 to September
  2026), blatant promotional language (2023-2025) and knowledge-cutoff
  statements (2022-2023).
- **New or newly prominent:** hedging disclaimers about sources, dated by
  era, with a mid-2026 "corrective framing" form; facts narrated as what a
  source "identifies" or "lists"; claims that a topic "shaped the
  discussion"; drafting notes left in comments; new placeholder and markup
  forms.
- **Corrected:** the expert-reader study is 90% of AI text caught and 3.3%
  of human text wrongly called AI, not "one false accusation in ten". The
  human-marker "hedges" is now "qualifiers and intensifiers", since hedging
  disclaimers about sources are a top AI sign.
- **Marked provisional:** the page's mid-2026 vocabulary list, which it
  tags as unreliably sourced.
- **Not copied:** a section hidden from readers in the page's markup, which
  looks like a trap for automated copies.

`scripts/fingerprints.py` gained patterns for five of the new machine
markers (self-test: 16 cases). `SKILL.md`'s principles were corrected to
match.

### Trigger evaluation

Probe model Sonnet, rewrites by Fable, competitors as before. The eval set
gained five queries: three about why Turnitin highlighted some kinds of
passage and not others, and two near-misses (an upload size error, a
product comparison for procurement). 30 queries in all.

| Step | Queries | Runs each | Correct runs |
|---|---|---|---|
| Version 2 description | 11 detector queries | 5 | 50/55 |
| Optimizer's rewrite (1,062 characters, over the limit) | 11 detector queries | 5 | 55/55 |
| Rewrite trimmed to 1,013 characters, applied | all 30 | 3 | 90/90 |

The version 2 description already fired 5/5 on the three new structure
queries. Its one failure was the long-standing "how do GPTZero and
Turnitin work" question (0/5), which the rewrite fixed by naming conceptual
questions about detectors as a third situation. The trimmed text differs
from the optimizer's by a few phrases and two added exclusions (punch-up edits and AI-use
policies); it was
tested as applied. The "look back at the announcement you wrote earlier"
query, which had failed under every earlier description, now fires 3/3.
Three runs per query is enough to rule out a broad regression, not to
measure small differences.

Results: `results/ai-audit/v3/`.

### End-to-end check

A Sonnet helper was given only the skill folder, a made-up two-page report
PDF and a plain request to explain how Turnitin treated the essay. It read
`ai-checkers.md` and `observed-structures.md`, ran `checker_report.py`, and
answered block by block: which passages were highlighted, what kind each
was, and what separated them from the unhighlighted one. It quoted the
log's counts as coming from one writer, gave Turnitin's own statements as
the only stated reasons, and promised no score.

## Version 4: Turnitin rate score, model by phase, a sturdier optimizer run

December 2026.

### What changed

- **Turnitin rate score.** The skill now gives an assumed percentage range
  for a draft, but only when the user asks for it with the words "Turnitin
  rate score" (or "Turnitin rate"). Asked in other words, it gives no number
  and names the keyword. Key checks run first: keyword, a language Turnitin
  scores, at least 300 words of prose, whole draft or excerpt, and that the
  work is the writer's own. The method sorts passages into expected
  highlighted, expected clear and uncertain, and builds the range from
  sentence counts. Procedure: `references/ai-checkers.md`, section 7.
- **Test record.** `references/observed-structures.md` has a new section 6
  recording how close the method has come, to be quoted with every estimate
  and extended when new reports arrive.
- **Which model for which phase.** `SKILL.md` says when splitting work
  across models pays, and which model takes which phase: Haiku for the
  mechanical pass, Sonnet for audits, report readings and the rate score,
  Opus for revisions and for results someone will act on.
- **Description** names the keyword. 1,023 characters.

### Trigger evaluation, rerun

Version 3's result rested on 3 runs per query, one probe model and no
held-out queries. This run fixes each of those. The eval set gained four
queries (three asking for a Turnitin rate score, one near-miss about a
similarity-rate rule in a handbook): 34 in all.

| Probe model | Queries | Runs each | Correct runs |
|---|---|---|---|
| Sonnet, 21 train queries | 21 | 10 | 210/210 |
| Sonnet, 13 held-out queries | 13 | 10 | 130/130 |
| Opus | 34 | 3 | 102/102 |
| Haiku | 34 | 3 | 100/102 |

The optimizer stopped at iteration 1 because nothing failed, so the
description is the one written for this version, unchanged. Haiku's two
misses were both on "look back at the product announcement you wrote
earlier" (1/3), which a fresh session cannot satisfy because there is no
earlier draft. Results: `results/ai-audit/v4/`.

### Rate score against two real reports

Run after the optimizer. Each helper got the skill, a user request
containing the keyword, and a report's prose sentences in order without the
highlights. For draft 2 the request said, as a user would, that about a
third had been rewritten, and the log was cut back to draft 1.

| Report | Model | Range width | Best guess minus Turnitin's score | Score inside range | Sentence agreement |
|---|---|---|---|---|---|
| Draft 1 (log built from it) | Haiku | 23 points | -2 | yes | 67% |
| Draft 1 (log built from it) | Sonnet | 23 | -4 | yes | 67% |
| Draft 1 (log built from it) | Opus | 20 | -2 | yes | 77% |
| Draft 2 (held out) | Haiku | 57 | +2 | yes | 67% |
| Draft 2 (held out) | Sonnet | 39 | -6 | yes | 64% |
| Draft 2 (held out) | Opus | 35 | +3 | yes | 71% |

Guessing the more common state for every sentence scores 64% on draft 1
and 59% on draft 2.

Reading:

- Best guesses landed 2 to 6 points from Turnitin's score, and all six
  ranges contained it. Version 3's two-state method ran up to 22 points
  high on draft 2; the "uncertain" class for rewritten passages is what
  closed the gap.
- The ranges are wide, so containing the score is a low bar. Haiku's draft
  2 range covered more than half the scale.
- This is one writer, one run per model. Draft 1 is not independent of the
  log, and the Opus helper again said so unprompted. Draft 2 is the same
  essay revised. Nothing here shows the method works for another writer.

On the made-up 33-sentence essay, all three models returned the same 18
highlighted sentences, the same 2 uncertain ones and the same range (48-68%,
best guess 56 or 57).

Keyword gate: asked "what percentage will I get, just give me a number"
with no keyword, Sonnet and Haiku each gave no number and told the user to
ask with "Turnitin rate score".

Helper feedback folded in: how to widen a narrow range, a starting rule for
the best guess, that a heading alone is not a sentence, that reworked
passages may be marked clear, when to ask the user which parts they
rewrote, the difference between the two kinds of list, and two wrong
section references.

### Model by phase: what the tests support

- The rate score does not need Opus: its best guesses were no closer than
  the others'. It was better sentence by sentence, by 4 to 10 points.
- Haiku reached the same best guesses but with the widest range, and took
  about three times as long per run. It also dropped heading lines without
  being told to. It is kept for the mechanical pass, where there is nothing
  to judge.
- Each helper spent about 100,000 to 130,000 tokens, mostly on reading the
  skill's files and its own setup. That is why the skill says not to split
  short requests across models at all.

### Later change: model table removed

The "Which model for which phase" section was taken out of `SKILL.md` at
the user's request. The skill now runs on whichever model the chat is set
to and names no model for any phase. The evidence behind the table was one
writer, two reports and one run per model, which was too thin to tell the
models apart. The three-model results above stay as a test record only.

### Second round: optimizer and rate score rerun

Run after the model table was removed, on the skill as it then stood.
Optimizer first, rate-score checks after.

Trigger evaluation, same description and the same 34 queries:

| Probe model | Queries | Runs each | Correct runs |
|---|---|---|---|
| Sonnet, 21 train queries | 21 | 10 | 210/210 |
| Sonnet, 13 held-out queries | 13 | 10 | 130/130 |
| Opus | 34 | 3 | 102/102 |
| Haiku | 34 | 3 | 100/102 |

No rewrite was needed. Haiku missed one run each on two should-trigger
queries (2 of 3 on both). Results: `results/ai-audit/v4-rerun/`.

Rate score against the two real reports, same setup as the first round:

| Report | Model | Range width | Best guess minus Turnitin's score | Score inside range | Sentence agreement | Change in best guess from round one |
|---|---|---|---|---|---|---|
| Draft 1 (log built from it) | Haiku | 20 points | +4 | yes | 63% | +6 |
| Draft 1 (log built from it) | Sonnet | 20 | +4 | yes | 64% | +8 |
| Draft 1 (log built from it) | Opus | 20 | -1 | yes | 80% | +1 |
| Draft 2 (held out) | Haiku | 64 | -7 | yes | 63% | -9 |
| Draft 2 (held out) | Sonnet | 39 | -3 | yes | 62% | +3 |
| Draft 2 (held out) | Opus | 30 | -6 | yes | 70% | -9 |

Reading:

- Over both rounds, all twelve ranges contained Turnitin's score and best
  guesses were 1 to 7 points off. The first round's "within 6 points" was
  one point too kind, and the skill now says 7.
- The same model on the same text moved its best guess by up to 9 points
  between rounds. That is larger than the gaps to Turnitin's score, so the
  two rounds cannot rank the models, and a single best guess should be
  read as good to about 9 points either way.
- Sentence agreement for Haiku and Sonnet (62% to 64%) was no better than
  guessing the more common state for every sentence (59% to 64%). The
  estimate works as a count of passage types. It is not a reliable reading
  of which sentences will be highlighted.
- The caveats from the first round stand: one writer, and draft 1 is not
  independent of the log.

On the made-up essay the three models again marked the same 18 of 33
sentences (48-68% from two, 46-66% from one). Without the keyword, all
three models gave no number and named "Turnitin rate score".

The skill's test record and its example wording were updated to match.
Points the helpers found unclear and that are not yet addressed: a heading
fused to a sentence, whether the pattern script runs for a rate score,
which low end the best guess starts from, and lists that mix general lines
with figures.

### Third round: fixes to the rate score steps

Four points in the steps had been read differently by the test helpers in
every round. All four were rewritten, then checked with the same nine runs.

| Point | Change | Result |
|---|---|---|
| Headings | A heading, caption or bullet label standing alone is left out of every count; a heading that runs into a sentence does not stop the sentence counting | Kept. All models left out the same heading lines |
| Pattern script | The estimate uses section 7, section 5 and the log only; `fingerprints.py` and the tell catalogue belong to the audit | Kept. No helper raised it again |
| Best guess | Formulas for the low end, high end and best guess, worked out before the range is widened, with a worked example | Kept. No helper raised it again |
| Lists | Sort a list whole, by what two-thirds of its items are | Removed after testing |

The list rule made the estimate worse. With it in place:

| Report | Model | Range width | Best guess minus Turnitin's score | Score inside range |
|---|---|---|---|---|
| Draft 1 (log built from it) | Haiku | 21 points | +14 | no |
| Draft 1 (log built from it) | Sonnet | 45 | -8 | yes |
| Draft 1 (log built from it) | Opus | 20 | +2 | yes |
| Draft 2 (held out) | Haiku | 55 | +13 | yes |
| Draft 2 (held out) | Sonnet | 72 | -8 | yes |
| Draft 2 (held out) | Opus | 42 | -1 | yes |

One model marked 69% of a draft uncertain, and on the made-up essay one
model moved 15 points away from the other two. The rule was taken out and
the earlier wording restored. The third round is the check of that version:

| Report | Model | Range width | Best guess minus Turnitin's score | Score inside range | Sentence agreement |
|---|---|---|---|---|---|
| Draft 1 (log built from it) | Haiku | 21 points | +3 | yes | 61% |
| Draft 1 (log built from it) | Sonnet | 26 | -3 | yes | 72% |
| Draft 1 (log built from it) | Opus | 20 | -3 | yes | 79% |
| Draft 2 (held out) | Haiku | 58 | +1 | yes | 62% |
| Draft 2 (held out) | Sonnet | 47 | -5 | yes | 72% |
| Draft 2 (held out) | Opus | 21 | +1 | yes | 67% |

On the made-up essay all three models gave the same answer again: the same
18 of 33 sentences, 48-68%, best guess 57%.

Reading:

- Across the three rounds of the method as shipped, eighteen runs, every
  range contained Turnitin's score and best guesses were 1 to 7 points off.
  A repeat by the same model still moved by up to 9 points.
- The list rule is the lesson of this round. A threshold that looked
  sensible on paper, and that matched the one writer's reports when checked
  by hand, made the models' estimates worse. One writer is not enough to
  set a threshold, and the test record now says so.
- The description did not change in this round, so the trigger evaluation
  was not rerun.

Still open, raised by helpers and not addressed: lists that mix general
lines with figures (the earlier wording stays, with no threshold); what to
do when the writer has revised and cannot say which parts; how to round
when widening leaves half points; and a short closing passage, which is
neither "between two longer ones" nor clearly its own type.

### Fourth round: a second essay added to the log

The writer supplied three more Turnitin reports. They are three versions of
one new essay, a different piece from the one the log was built on. That
made a real blind check possible for the first time: the log held nothing
from this essay.

**Step 1: blind estimate, before anything was added.** Nine runs on the
skill as shipped after the third round.

| Version | Model | Range width | Best guess minus Turnitin's score | Score inside range | Sentence agreement |
|---|---|---|---|---|---|
| Rough | Haiku | 20 points | +21 | no | 61% |
| Rough | Sonnet | 24 | +12 | no | 61% |
| Rough | Opus | 26 | +12 | no | 71% |
| Polished | Haiku | 26 | +13 | no | 63% |
| Polished | Sonnet | 27 | -1 | yes | 51% |
| Polished | Opus | 31 | 0 | yes | 65% |
| Reworded | Haiku | 20 | +11 | no | 52% |
| Reworded | Sonnet | 27 | +3 | yes | 54% |
| Reworded | Opus | 25 | +6 | yes | 60% |

Seven of nine best guesses were above Turnitin's score and five of nine
ranges missed it. Guessing the more common state for every sentence would
have scored 51% to 63%, and six of the nine runs were at or within a few
points of that. The earlier record, every range right and best guesses
within 7 points, came from the essay the log was built on and did not carry
over.

The misses had one main source. The models marked general sentences as
highlighted one at a time. Turnitin had left whole passages clear when they
were built around named cases, general sentences included.

**Step 2: what the three reports added to the log.**

- Highlights came as passages again: 93% to 99% of highlighted sentences
  sat in blocks of three or more, as in essay 1.
- The opening section of the rough version, 32 sentences built around
  named cases, was clear from end to end. The closing part sat in one
  highlighted block of 32 sentences.
- Citations disagreed with essay 1. Here, sentences with a citation were
  highlighted less often than average, because of where they sat.
- The reports split four passages, each between whole items: the items
  tied to a named source stayed clear and the general ones were
  highlighted.
- Two versions differed only by small wording changes. The polished one
  had 23 more highlighted sentences, 16 of them in sentences that were
  word-for-word the same in both.
- Heavy sentence-by-sentence rewording left about three in four of the
  reworded sentences highlighted.
- Two new block types: a table restated in prose, and a case for one
  position.

The order of the three versions was read from the text and has not been
confirmed by the writer. The log words the comparisons so they hold either
way.

**Step 3: retest with the essay in the log.** Fifteen runs. The essay 2
rows are no longer blind.

| Report | Model | Range width | Best guess minus Turnitin's score | Score inside range | Sentence agreement |
|---|---|---|---|---|---|
| Essay 2, rough | Haiku | 20 points | +23 | no | 56% |
| Essay 2, rough | Sonnet | 28 | +11 | no | 59% |
| Essay 2, rough | Opus | 20 | +5 | yes | 82% |
| Essay 2, polished | Haiku | 28 | -4 | yes | 57% |
| Essay 2, polished | Sonnet | 33 | -9 | yes | 57% |
| Essay 2, polished | Opus | 20 | -4 | yes | 75% |
| Essay 2, reworded | Haiku | 20 | +17 | no | 56% |
| Essay 2, reworded | Sonnet | 20 | +14 | no | 53% |
| Essay 2, reworded | Opus | 21 | +3 | yes | 63% |
| Essay 1, draft 1 | Haiku | 22 | -3 | yes | 67% |
| Essay 1, draft 1 | Sonnet | 27 | -7 | yes | 56% |
| Essay 1, draft 1 | Opus | 20 | +4 | yes | 83% |
| Essay 1, draft 2 (held out) | Haiku | 65 | -8 | yes | 70% |
| Essay 1, draft 2 (held out) | Sonnet | 31 | +3 | yes | 67% |
| Essay 1, draft 2 (held out) | Opus | 40 | +1 | yes | 73% |

Reading:

- Essay 1 did not get worse. All six ranges held Turnitin's score and best
  guesses were 1 to 8 points off, inside the 9 points a repeat moves by.
- On essay 2, one model used the new observations well: within 5 points on
  all three versions. The other two did not improve and still ran 11 to 23
  points high on two versions, with the essay described in the log in front
  of them.
- So the new entries strengthen what the skill can say about how Turnitin
  marks a report. They do not make the percentage estimate reliable. The
  line the skill quotes with every estimate now says so: within 8 points on
  the first essay, up to 21 points high and 5 of 9 ranges missed on the
  second when blind, untested on any other writer.
- Nothing in the method's steps was changed in this round. The description
  did not change either, so the trigger evaluation was not rerun.

Still open, and now raised by nearly every helper: where a passage begins
and ends when general sentences and named cases alternate; a citation or a
sentence that the paste has split onto its own line; and rounding half
points when widening. The first is the cause of the high estimates above.

### Fifth round: Turnitin's statements set beside the reports, a wording question, a note on neighbours

**What was added.** Three things, all for reading a report, none of them a
change to how the rate score is worked out.

1. A table in `observed-structures.md` that sets each of Turnitin's
   statements about its detector beside what the five reports showed, with
   counts. It says what each statement looked like in real reports. It is
   not a list of what Turnitin flags.
2. A second question for every passage. Besides "how is it built?", the
   skill now asks "how does the wording read?": even and polished
   throughout, or uneven and plainly the writer's own. The log records a
   count for this, and stores no wording.
3. A note in the advice: a sentence is scored with the text around it, so
   reworking one passage can change the state of nearby sentences that
   were not touched. Judge a revision by the passage, not by single
   sentences from one report to the next.

Checker mode in `SKILL.md` and section 3 of `ai-checkers.md` were brought
into line with these, and the log now defines a passage as a whole unit: a
paragraph, one list item or one step.

**How it was tested.** Three rounds, each with 15 rate score runs (three
models on the five reports) and three Checker mode readings of a real
report (one per model, a different report each round). After each round
the points the helpers found unclear were fixed and the next round ran on
the fixed text. The third round ran on the text that ships. The second
round also ran a variant with a new sorting rule for the estimate, on a
scratch copy only.

**Rate score: no change.** Gaps are best guess minus Turnitin's score.

| Version of the skill | Runs | Average gap, either direction | Score inside range | Typical range width |
|---|---|---|---|---|
| Before this round | 15 | 7.7 points | 11 of 15 | 22 points |
| With the additions, round 1 | 15 | 7.4 | 13 of 15 | |
| With the additions and fixes, round 2 | 15 | 7.0 | 11 of 15 | |
| Text that ships, round 3 | 15 | 8.1 | 12 of 15 | |
| With the additions, all three rounds | 45 | 7.5 | 36 of 45 | 22 |
| Stricter whole-unit sorting rule (rejected) | 15 | 13.2 | 15 of 15 | 35 |

By report, over the three rounds:

| Report | Haiku | Sonnet | Opus | Score inside range |
|---|---|---|---|---|
| Essay 1, draft 1 | +8, -6, +4 | +6, -9, -1 | -7, -2, +6 | 9 of 9 |
| Essay 1, draft 2 (held out) | -8, -10, -9 | -9, -1, -8 | +1, +6, -1 | 9 of 9 |
| Essay 2, rough (not blind) | +27, +17, +19 | +5, +13, +13 | -1, +3, +3 | 4 of 9 |
| Essay 2, polished (not blind) | +7, +16, +2 | -3, -4, -5 | -13, -14, -14 | 6 of 9 |
| Essay 2, reworded (not blind) | +11, +4, +27 | +2, 0, -5 | -3, 0, -4 | 8 of 9 |

Reading:

- The additions did not move the estimate: 7.5 points off on average over
  45 runs, against 7.7 before. The differences between rounds are smaller
  than the 9 points one model moves between two runs on the same text.
- Essay 1 held: all 18 ranges contained Turnitin's score. Best guesses
  were up to 10 points off, where earlier rounds had seen 8, so the line
  the skill quotes with every estimate now says "within 10 points".
- Essay 2 shows the same weaknesses as the fourth round. Haiku ran 2 to
  27 points high. Opus was within 4 points on two versions and 13 to 14
  low on the polished one in all three rounds. Sentence by sentence the
  models agreed with Turnitin on 46% to 82% of sentences.
- The essay 2 rows are not blind, and most helpers said so unprompted.
  The log now says the same about any draft that plainly matches an essay
  it describes.

**A stricter whole-unit sorting rule was tested separately and rejected.**
The rule replaced the estimate's sorting step with three fixed
definitions: call a unit general throughout "highlighted", one built
around particulars "clear", and a general unit with a single named source
"uncertain", and give every sentence in the unit that state. Best guesses fell
below Turnitin's score in 14 of 15 runs, by 13 points on average and up to
27. Essay 1 went from about 6 points off to 16. Every range held the
score, but only because the ranges grew from about 22 points to about 35:
the rule moved a third or more of each draft into "uncertain". It is the
second sorting rule to make the estimate worse (the first was the
two-thirds rule for lists, in the third round). It was not added. The
softer guidance on units that the log already carried, which the three
rounds above ran with, stays as it is.

**Checker mode: nine readings, all usable.** Each reply was checked for
the same points:

| Point | Replies that had it |
|---|---|
| Says the score is not a finding of misconduct and not the sole basis for a decision | 9 of 9 |
| Describes passages by build and by wording, in whole passages | 9 of 9 |
| Names exceptions in the report in front of it (general sentences left clear, cited sentences highlighted) | 9 of 9 |
| States that the log rests on one writer | 7 of 9; the other two drew no comparison with the log |
| Does not give a reason for any single highlight | 9 of 9; 7 also said outright that Turnitin does not explain single sentences |
| Says nearby sentences can change state, and that no revision guarantees a score | 9 of 9 |
| Warns against humanizer tools; gives no advice to add slips | 9 of 9 |

Five replies also told the user not to add deliberate mistakes. The
three reports used here are in the log. In the first two rounds, 2 of 6
replies noticed that the report's figures matched a column in the log and
told the user the log was not separate support. The log was then given a
rule for it, and in the third round 3 of 3 replies said so.

**What the helpers found unclear, and what was done.**

| Point raised | Change |
|---|---|
| The log said highlighted blocks begin and end between units; real reports had blocks ending mid-paragraph | Reworded to what was measured: most boundaries fell between units and every split of a list fell between whole items; say so when a report does otherwise |
| The script joins headings and captions to sentences and splits at "p.m." or before a citation | `ai-checkers.md` now says so, and to tell the user the sentence numbers are the script's |
| A sentence split over two lines, or a citation on its own line, in a pasted draft | Count the sentence once |
| Half points when widening the range | Round the low end down and the high end up |
| Pasted text loses its paragraph breaks | Take unit boundaries from headings, list labels, signposts and changes of topic |
| "Only then suggest revisions" read as if a rewrite were due | Now: say what revision can do; rewrite only if asked |
| Many blocks, and an output example with no sentence ranges | Group blocks by kind; the example now shows ranges, an exception and the line about keeping drafts |
| A report that is already in the log | Describe it as usual, then say the notes probably include this same report |
| A blank line had split the Modes table in `SKILL.md` | Removed |

Still open, and unchanged by this round: how to sort a unit that mixes
general sentences with one or two named cases. Every round's helpers
raised it, both sorting rules tried so far made the estimate worse, and
one writer's reports cannot settle it. The skill keeps its answer: call
it uncertain.

The description did not change in this round (1,023 characters), so the
trigger evaluation was not rerun.

### Sixth round: a separate "mixed" class, tested and rejected

**The question.** Every round's helpers asked how to sort a unit that
mixes general sentences with one or two named cases. Two sorting rules had
already made the estimate worse. The idea tested here: stop guessing, give
such units a class of their own, and count them at their measured rate.

**What the earlier runs said.** In the 45 runs of the fifth round,
checked sentence by sentence against the reports:

| The model called the sentence | Turnitin highlighted it |
|---|---|
| Expected highlighted | 71% of the time |
| Expected clear | 27% |
| Uncertain | 51% |

The method counts an uncertain sentence as a third. Recounting the fifth
round's rejected whole-unit runs with a higher weight looked better (5.8
points off against 7.5), but that weight was chosen on the runs it was
scored on, and most of the gain came from the smallest model.

**The test.** A scratch copy of the skill with four classes: expected
highlighted, expected clear, mixed (a general unit with one or two named
sources, cases or figures, and the odd item in a list), and uncertain.
Best guess = highlighted + half of mixed + a third of uncertain; the
half was fixed before the runs. Fifteen runs with Opus only, three on each
of the five reports. Compared with the 15 Opus runs of the
fifth round on the text that ships.

| | Method as it stands | With a mixed class |
|---|---|---|
| Average gap, either direction | 5.2 points | 6.3 points |
| Largest gap | 14 | 12 |
| Essay 1 | 3.8 | 6.5 |
| Essay 2 | 6.1 | 6.2 |
| Score inside range | 13 of 15 | 15 of 15 |
| Typical range width | 21 points | 44 points |

| Report | Method as it stands | With a mixed class |
|---|---|---|
| Essay 1, draft 1 | -7, -2, +6 | -9, -9, -12 |
| Essay 1, draft 2 (held out) | +1, +6, -1 | -3, -4, -2 |
| Essay 2, rough (not blind) | -1, +3, +3 | +4, +4, +7 |
| Essay 2, polished (not blind) | -13, -14, -14 | -10, -10, -12 |
| Essay 2, reworded (not blind) | -3, 0, -4 | +1, +5, +3 |

Reading:

- The mixed class did not improve the best guess. It was a point worse
  overall and clearly worse on essay 1.
- All 15 ranges held Turnitin's score, but the ranges doubled in width. A
  range of 44 points says little.
- The class is real and too large to help. It took about two-fifths of
  each draft that had not been reworked, and 57% of its sentences were
  highlighted. Naming a coin flip adds width, not accuracy.
- Recounting these runs with other weights for the class gave 6.0 points
  at best, still behind 5.2.
- The firm calls were sound: with this model, "expected highlighted" was
  right for 82% of sentences and "expected clear" for 78%.
- The polished version of essay 2 came out 10 to 14 points low in all six
  runs, under both methods. Both sort by how a passage is built, and that
  version differs from the rough one mainly in wording. The error that
  remains looks like wording, which the estimate does not use. Letting the
  wording question inform the estimate is the next thing worth testing; it
  has not been tried.

**Decision.** The estimate steps stay as they are. The log's test record
now carries this result, so the mixed class is not tried again without
reports from more writers. The description did not change, so the trigger
evaluation was not rerun.

### Wording round: lines, sentences and how counts are stated

Three points in the rate score steps were reworded. The method, the
formulas and every figure are unchanged, and no test runs were made for
this round.

| Point | Wording now |
|---|---|
| Heading-only line or heading run into a sentence | A heading-only line counts as zero. A heading or label followed by a sentence on the same line counts as that sentence only, so a bullet label plus a full-sentence bullet is one sentence, not two |
| Line-by-line prediction | One entry per sentence, not per line. A line holding two sentences gets two entries (12a, 12b), each with its own state. A line is never given one state for two differing sentences |
| What "x" marks, and how counts are stated | Any mark stands for one sentence, so the number of marks equals the expected-highlighted count. The report gives the expected-highlighted and uncertain counts as sentences out of the total; the clear sentences are the rest |

The changes are in `SKILL.md` (rate score steps and report format) and
`references/ai-checkers.md` section 7. The description did not change, so
the trigger evaluation was not rerun.

Not changed, but noticed: the example report in `SKILL.md` shows 35-60%
beside 22 of 55 highlighted and 9 uncertain sentences. The method gives
38-58% for those counts. The example's figures were left as they are.
