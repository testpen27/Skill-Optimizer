# Observed structures: what real Turnitin reports showed

This is the second layer of the Checker guidance. The first layer, section 5
of `ai-checkers.md`, holds what Turnitin itself says and changes only when
Turnitin changes its pages. This file holds what was *observed* in real
reports: how the highlights fell, and on what kinds of passage. It is
evidence, not Turnitin's rules, and it is meant to grow.

**Evidence so far: 1 writer, 2 reports.** Both reports are drafts of one
long-form academic essay in English, checked in October 2026, each about 125
prose sentences. Roughly two-thirds of the sentences were highlighted in the
first draft and two-fifths in the second. Everything below describes that
one writer. Say so whenever you use it.

## Contents

1. How to use this file
2. How the highlights fall
3. Block types
4. What changed between two drafts
5. Adding a report
6. Test record
7. Log

---

## 1. How to use this file

Read a report in blocks before you read it in sentences. A block is a run of
consecutive sentences that share a state, highlighted or not;
`checker_report.py` prints them in document order.

1. For each block, say what kind of passage it is: what the writer is doing
   there and how the sentences are built. Use the types in section 3 where
   they fit. Where none fits, describe the block in plain words and do not
   force a match.
2. Compare the user's blocks with the observations here, and state the
   evidence count every time: "in the one writer studied so far".
3. Where the user's report disagrees with this file, the user's report wins
   for their document. Tell them it disagrees; that is useful to know.
4. Never give a block type as *the* reason Turnitin highlighted a passage.
   Turnitin does not explain individual predictions. A type describes the
   passage; the link to Turnitin's stated risks is this skill's reading.

A pattern may be called *consistent* only when three or more writers agree
on it. Until then it is "seen in N of M writers".

## 2. How the highlights fall

Measured on the two reports, tables and references excluded.

| Observation | Draft 1 | Draft 2 |
|---|---|---|
| Highlighted sentences sitting in blocks of 3 or more | 93% | 91% |
| Highlighted blocks, median length | 5 sentences | 4 sentences |
| Longest highlighted block | 21 sentences | 8 sentences |
| Highlighted sentences standing alone | 4 | 5 |

- **Highlights came as passages, not as scattered sentences.** Nine in ten
  highlighted sentences sat in a block of three or more. This fits
  Turnitin's statement that each sentence is scored "in context with the
  surrounding text".
- **Blocks followed units of the argument.** A block usually began where a
  list, a recommendation or a summary began, and ended where the writer
  turned to particulars.
- **Inside a block, sentence features did not protect a sentence.** In draft
  1, sentences carrying a citation were highlighted at about the same rate
  as sentences overall (16 of 25). Sentences working with specific figures were
  highlighted when they sat inside a highlighted list, and left alone when
  they sat inside an unhighlighted passage. A sentence with a clear
  grammatical slip was highlighted along with its neighbours.
- **The reverse held too.** Short, plain connecting sentences stayed
  unhighlighted inside unhighlighted passages.
- **Tables were not highlighted.** This matches Turnitin's exclusions.
- **Bullets written as full sentences were highlighted**: 5 of 6 bullet
  openers in draft 1.
- **Tells did not predict highlights.** An unhighlighted sentence used a
  negative parallelism from `tells.md`; highlighted definitions used none.
- **Sentence length did not separate the groups.** Both averaged about 20
  words.

What follows for reading a report: ask why a *passage* is highlighted, and
where it starts and stops, before asking about any one sentence in it.

## 3. Block types

The shapes show how a passage is built. Bracketed slots stand for any
content. "Seen" counts blocks of that type in draft 1; a block counts as
highlighted when most of its sentences were.

**Mostly highlighted in the writer studied**

| Block type | Shape | Turnitin risk it may match | Highlighted / seen |
|---|---|---|---|
| Definition, then signpost | [Term] is [standard definition]. [This case] is covered in [number] [reasons, criteria, parts]. | Paraphrase without new ideas; probable wording | 3 / 3 |
| Signposted list of matched items | [Label]. [Two or three sentences of general explanation]. Repeated at similar length for each item. | Little structural variation | 3 / 4 |
| Recommendation sequence | First, [actor] should [action]. [Its benefit]. Second, [actor] should [action]. | Probable wording; little structural variation | 1 / 1 |
| Parallel survey of options | [Option A] fits [well] because [reason]. [Option B] fits [partly] because [reason]. | Little structural variation | 1 / 2 |
| Requirement list | [Actor] needs or must fund [a list of general requirements]. | Probable wording | 2 / 2 |
| General consequences | [A group] faces or must [a general implication], with no particular case attached. | Paraphrase without new ideas | 2 / 2 |
| Closing summary | Across [all parts], [one common theme]. [Each part restated in a clause]. | Repeats itself | 1 / 1 |

**Mostly not highlighted in the writer studied**

| Block type | Shape | Highlighted / seen |
|---|---|---|
| Opening exposition applied to a named case | How [a mechanism] works, stepped through with [one named case], in the writer's own plain phrasing | 0 / 1 |
| Worked comparison of figures | [Several figures or estimates] set against each other, with [a doubt about the writer's own evidence] | 0 / 1 |
| List whose items carry particulars | Second, [a specific fact with its figure]. Third, [another]. Items differ in length and content. | 0 / 1 |
| Stated assumptions | [What the writer takes as given for this case], set out before the analysis | 0 / 1 |
| Particulars of an event | [Conditions, dates and named parties], listed with specifics | 0 / 1 |

Two cautions about this table:

- **The same type went both ways.** One list of matched items was not
  highlighted: the one whose items each carried a specific fact (it is
  counted in both tables). One survey of options was highlighted and a
  shorter one was not. One figure-heavy passage *was* highlighted: it sat
  inside a signposted list. The split is closer to "general explanation
  against particulars worked through" than to any one sentence shape.
- **When types overlap, the enclosing passage decided.** A list of general
  explanations with one or two figure-heavy items was highlighted as a
  whole, in both lists where that came up. The list that stayed clear was
  different in kind: every item was a particular fact. Do not split a list
  item by item unless the report itself does, and when a list sits between
  the two cases, call it uncertain.
- **Short passages are the least certain.** Stretches of one to three
  sentences between two longer blocks went either way.
- **Every count is out of a handful of blocks from one writer.** "1 / 1"
  means it happened once.

## 4. What changed between two drafts

The writer revised about a third of the essay and resubmitted it.

- **A signposted list rewritten as connected prose partly cleared.** The
  bullets and labels went, the writer's own linking phrases and one new
  source came in. The later part of the passage cleared. The opening stayed
  highlighted: the definition, the signposts and the first items.
- **A rewritten section cleared almost entirely**, except its standard
  definition.
- **Untouched passages mostly kept their state.** The recommendation
  sequence, the parallel survey, the risk list and the requirement list
  were not revised and stayed highlighted.
- **Some untouched sentences changed state anyway.** Of about 90 sentences
  the writer did not edit, 10 were cleared and 1 became highlighted. Most
  sat beside rewritten text; one definition-and-signpost opener cleared with
  no edit to itself. A highlight is not a fixed property of a sentence.
- **Deleted text left the count.** The writer deleted a dozen sentences,
  ten of them highlighted, including the closing summary. The percentage
  fell for that reason too, with nothing about the remaining text changed.

## 5. Adding a report

When the user offers a report to strengthen this file:

1. Work on it outside the skill folder. The report, its text, its score and
   anything naming the writer, course or institution never go into this file
   or the repository. Only counts and structure descriptions do.
2. Run `checker_report.py` and type each block as in section 1, before
   looking at how the existing rows would predict it.
3. Update the "Evidence so far" line. Two drafts of one piece count as one
   writer. Note the month of the report: Turnitin updates its model, and an
   observation may not survive an update.
4. For each block type seen, add the new counts beside the old ones, per
   writer. Add a row for a new type. Describe it by shape only, with no
   topic words from the document.
5. When a report contradicts a row, change the counts and say so in the
   log. Do not delete the row.
6. Recompute section 2's measures for the new report and add a column.

## 6. Test record

How close the Turnitin rate score method (`ai-checkers.md`, section 7) has
come when checked against real reports. Quote the summary line at the end
of this section with every estimate. Add a row whenever a new report allows a blind check: estimate
first, from the text alone, then compare.

| Checked | Report | Models | Best guess minus Turnitin's score | Score inside the range |
|---|---|---|---|---|
| December 2026 | Draft 1 (this log was built from it) | Haiku, Sonnet, Opus | -2, -4, -2 points | 3 of 3 |
| December 2026 | Draft 2 (log cut back to draft 1 for the check) | Haiku, Sonnet, Opus | +2, -6, +3 points | 3 of 3 |
| December 2026, second round | Draft 1 (this log was built from it) | Haiku, Sonnet, Opus | +4, +4, -1 points | 3 of 3 |
| December 2026, second round | Draft 2 (log cut back to draft 1 for the check) | Haiku, Sonnet, Opus | -7, -3, -6 points | 3 of 3 |
| December 2026, third round | Draft 1 (this log was built from it) | Haiku, Sonnet, Opus | +3, -3, -3 points | 3 of 3 |
| December 2026, third round | Draft 2 (log cut back to draft 1 for the check) | Haiku, Sonnet, Opus | +1, -5, +1 points | 3 of 3 |

How to read this record:

- It is one writer, three runs per model. The draft 1 rows are not
  independent, and one model said so unprompted in every round: it
  recognised the essay from this log.
- The later rounds repeated the first on the same text. The same model on
  the same draft gave a best guess up to 9 points away from its own
  earlier answer. Read any single best guess as good to about 9 points either way,
  before counting the method's own error.
- For draft 2 the models were told, as a user would say, that about a third
  had been rewritten. Their ranges were 21 to 64 points wide, so "inside
  the range" was not hard to achieve.
- Sentence by sentence, the models agreed with Turnitin on 61% to 80% of
  sentences. Guessing the more common state for every sentence would score
  59% to 64%, and in several runs a model did no better than that. The estimate is a count of passage types, not a reading of
  which sentences will be highlighted.
- A stricter rule for lists was tried between the second and third rounds:
  sort a list whole, by what two-thirds of its items are. It made the
  estimates worse. Best guesses went up to 14 points off, one range missed
  Turnitin's score, and one model marked over two-thirds of a draft
  uncertain. The rule was taken out before the third round. Do not add a
  threshold for lists until reports from more writers support one.
- An earlier version of the method had no "uncertain" class. On draft 2 it
  ran up to 22 points high, because it marked rewritten passages by type.

Say it this way with an estimate: best guesses have landed within 7 points
on the one writer checked so far, the same check repeated moved by up to 9
points, and the method is untested on anyone else.

## 7. Log

| Added | Writers | Reports | Notes |
|---|---|---|---|
| December 2026 | 1 | 2 | First entries: two drafts of one essay, checked October 2026 |
