# Observed structures: what real Turnitin reports showed

This is the second layer of the Checker guidance. The first layer, section 5
of `ai-checkers.md`, holds what Turnitin itself says and changes only when
Turnitin changes its pages. This file holds what was *observed* in real
reports: how the highlights fell, and on what kinds of passage. It is
evidence, not Turnitin's rules, and it is meant to grow.

**Evidence so far: 1 writer, 2 essays, 5 reports.** All five are on
long-form academic essays in English by the same writer.

- **Essay 1:** two drafts, checked in October 2026, each about 125 prose
  sentences. Roughly two-thirds of the sentences were highlighted in the
  first draft and two-fifths in the second.
- **Essay 2:** three versions, checked on one day in December 2026, each
  about 170 to 180 prose sentences. Between half and two-thirds of the
  sentences were highlighted, depending on the version. They are called
  the rough, the polished and the reworded version here. That is the
  likely order of writing, read from the text; the writer has not
  confirmed it, so the comparisons in section 4 are worded to hold either
  way.

Everything below describes that one writer. Say so whenever you use it.
Where the two essays disagree, both results are given.

## Contents

1. How to use this file
2. How the highlights fall
3. Block types
4. What changed between drafts
5. Adding a report
6. Test record
7. Log

---

## 1. How to use this file

Read a report in blocks before you read it in sentences. A block is a run of
consecutive sentences that share a state, highlighted or not;
`checker_report.py` prints them in document order.

1. For each block, answer two questions.
   - **How is it built?** What the writer is doing there and how the
     sentences are put together. Use the types in section 3 where they
     fit. Where none fits, describe the block in plain words and do not
     force a match.
   - **How does the wording read?** Even and polished from start to
     finish, or uneven and plainly the writer's own: sentences of
     irregular build, unusual word choices, the odd slip. Section 4 shows
     why this is a separate question: two versions built the same way
     differed in highlights when only the wording differed.
2. Compare the user's blocks with the observations here, and state the
   evidence count every time: "in the one writer studied so far".
3. Where the user's report disagrees with this file, the user's report wins
   for their document. Tell them it disagrees; that is useful to know.
4. Never give a block type, or the wording, as *the* reason Turnitin
   highlighted a passage. Turnitin does not explain individual
   predictions. The two questions describe the passage; the link to
   Turnitin's stated risks is this skill's reading.

A pattern may be called *consistent* only when three or more writers agree
on it. Until then it is "seen in N of M writers".

**What a passage is.** One whole unit of the argument: a paragraph, one
item of a list, or one step of a recommendation. Describe and sort by
whole units, and do not go sentence by sentence inside one. In the reports
studied, most block boundaries fell between units, and every split of a
list fell between whole items. Some blocks did begin or end mid-paragraph,
more often in the polished and reworded versions of essay 2. When a
user's report does that, say so and describe the block as it stands.
Pasted text often loses its paragraph breaks. Then take the unit
boundaries from the content: headings, list labels, signposts such as
"First" and "Second", and changes of topic.

**When the report is already in this log.** If a user's report matches a
column of the table in section 2 (same share in blocks, median, longest
block), it is probably one of the reports logged here. Describe the
report as usual. Then tell the user, in plain words, that the notes you
compare against probably include this same report, so they add nothing to
what the report itself shows. The same holds for a draft that plainly
matches an essay described here: an estimate for it is not a blind one.

### Turnitin's statements, and what they looked like

Turnitin gives five statements about the text and no examples
(`ai-checkers.md`, section 5). This table sets each statement beside what
the five reports showed. The left column is Turnitin's. The other two are
observation from one writer, and the pairing is this skill's reading.

| Turnitin says | What it looked like in the reports | Count |
|---|---|---|
| Each sentence is scored "in context with the surrounding text" | Highlights came as blocks, not as single sentences | 91% to 99% of highlighted sentences sat in blocks of 3 or more, in 5 of 5 reports |
| The same | Sentences nobody touched changed state when text near them changed | 40 sentences across 3 comparisons, in both directions |
| AI wording is "consistent and highly probable"; human writing is "inconsistent and idiosyncratic" | Two versions built the same way: the one with smoother wording had more highlights | 23 more highlighted sentences, 16 of them word-for-word the same in both |
| "Content without a lot of structural variation" | Lists whose items are built alike and run to similar length | 6 of 7 such lists highlighted |
| "Text that literally repeats itself" | A table restated in prose; a closing summary that restates each part | 2 of 2 |
| "Paraphrased without developing new ideas" | A standard definition followed by a signpost; general consequences with no case attached | 4 of 4, and 2 of 2 |

Use it to show a user what to look for in their own report. It is not a
list of what Turnitin flags: every row had exceptions or rests on a
handful of passages, and sections 2 to 4 give them.

## 2. How the highlights fall

Measured on the five reports, tables and references excluded.

| Observation | Essay 1, draft 1 | Essay 1, draft 2 | Essay 2, rough | Essay 2, polished | Essay 2, reworded |
|---|---|---|---|---|---|
| Highlighted sentences sitting in blocks of 3 or more | 93% | 91% | 93% | 99% | 94% |
| Highlighted blocks, median length | 5 sentences | 4 | 4 | 11 | 10 |
| Longest highlighted block | 21 sentences | 8 | 32 | 32 | 20 |
| Highlighted sentences standing alone | 4 | 5 | 4 | 1 | 2 |

- **Highlights came as passages, not as scattered sentences.** In all five
  reports, at least nine in ten highlighted sentences sat in a block of
  three or more. This fits Turnitin's statement that each sentence is
  scored "in context with the surrounding text".
- **Blocks followed units of the argument.** A block usually began where a
  list, a recommendation or a summary began, and ended where the writer
  turned to particulars.
- **Inside a block, sentence features did not protect a sentence.** In
  essay 1, sentences carrying a citation were highlighted at about the same
  rate as sentences overall (16 of 25). Sentences working with specific
  figures were highlighted when they sat inside a highlighted list, and
  left alone when they sat inside an unhighlighted passage. A sentence with
  a clear grammatical slip was highlighted along with its neighbours. In
  essay 2, named organisations and cited figures inside the closing block
  were highlighted with everything around them.
- **The reverse held too, and essay 2 showed it at scale.** Short, plain
  connecting sentences stayed unhighlighted inside unhighlighted passages
  in essay 1. In essay 2's rough version the opening section, 32 sentences
  built around named cases and their figures, was clear from end to end.
  About half of those sentences were general statements with no name or
  figure in them. They stayed clear with the passage.
- **Citations: the two essays disagree.** In essay 2, sentences carrying a
  citation were highlighted less often than sentences overall in all three
  versions (7 of 27 in the rough version, against about half overall).
  Most of them sat in passages that worked through particulars, which were
  clear as passages. Read it as a fact about where the citations sat, not
  as protection.
- **The end of the document carried the most highlights.** The last fifth
  was the most highlighted fifth in 4 of the 5 reports, and the last
  sentence was highlighted in all 5. In two versions of essay 2 the last
  section and a half sat in one block of 32 sentences. Both essays put
  their recommendations and summaries there, so this may be the passage
  type and not the position.
- **The opening carried the fewest in essay 2**: 2 of the first 34
  sentences in the rough version. Essay 1 did not show this. Its opening
  was over half highlighted.
- **Tables were not highlighted.** This matches Turnitin's exclusions. A
  table restated in prose was highlighted (section 3).
- **Bullets written as full sentences were highlighted**: 5 of 6 bullet
  openers in essay 1, draft 1. Essay 2 had no bullets.
- **Tells did not predict highlights.** An unhighlighted sentence used a
  negative parallelism from `tells.md`; highlighted definitions used none.
- **Sentence length did not separate the groups.** Both averaged about 20
  words in essay 1 and about 26 in essay 2.

What follows for reading a report: ask why a *passage* is highlighted, and
where it starts and stops, before asking about any one sentence in it.

## 3. Block types

The shapes show how a passage is built. Bracketed slots stand for any
content. "Seen" counts passages of that type in the first report studied
on each essay (essay 1, draft 1; essay 2, rough version). A passage counts
as highlighted when most of its sentences were. A dash means the type did
not come up in that essay.

**Mostly highlighted in the writer studied**

| Block type | Shape | Turnitin risk it may match | Essay 1: highlighted / seen | Essay 2: highlighted / seen |
|---|---|---|---|---|
| Definition, then signpost | [Term] is [standard definition]. [This case] is covered in [number] [reasons, criteria, parts]. | Paraphrase without new ideas; probable wording | 3 / 3 | 1 / 1 |
| Signposted list of matched items | [Label]. [Two or three sentences of general explanation]. Repeated at similar length for each item. | Little structural variation | 3 / 4 | 3 / 3, one of them split |
| Recommendation sequence | First, [actor] should [action]. [Its benefit]. Second, [actor] should [action]. | Probable wording; little structural variation | 1 / 1 | 3 / 6, and the other 3 were split |
| Parallel survey of options | [Option A] fits [well] because [reason]. [Option B] fits [partly] because [reason]. | Little structural variation | 1 / 2 | 0 / 1 |
| Requirement list | [Actor] needs or must fund [a list of general requirements]. | Probable wording | 2 / 2 | - |
| General consequences | [A group] faces or must [a general implication], with no particular case attached. | Paraphrase without new ideas | 2 / 2 | - |
| Closing summary | Across [all parts], [one common theme]. [Each part restated in a clause]. | Repeats itself | 1 / 1 | - |
| Table restated in prose | [Item] receives [amount] ([share]), [item] receives [amount]. The last column shows [what the table already shows]. | Little structural variation; repeats itself | - | 1 / 1 |
| Case for one position | [This] is the most important [issue], because [general reasoning that links the other parts]. | Paraphrase without new ideas | - | 1 / 1 |

**Mostly not highlighted in the writer studied**

| Block type | Shape | Essay 1: highlighted / seen | Essay 2: highlighted / seen |
|---|---|---|---|
| Opening exposition applied to a named case | How [a mechanism] works, stepped through with [one named case], in the writer's own plain phrasing | 0 / 1 | - |
| Worked comparison of figures | [Several figures or estimates] set against each other, with [a doubt about the writer's own evidence] | 0 / 1 | - |
| List whose items carry particulars | Second, [a specific fact with its figure]. Third, [another]. Items differ in length and content. | 0 / 1 | 0 / 3, one of them split |
| Stated assumptions | [What the writer takes as given for this case], set out before the analysis | 0 / 1 | - |
| Particulars of an event | [Conditions, dates and named parties], listed with specifics | 0 / 1 | - |

How essay 2's split passages divided:

- **A matched list, split.** Three items of similar length. The first
  opened with a cited figure and stayed clear. The other two were general
  explanation throughout and were highlighted.
- **A list carrying particulars, split.** Four items. Three were tied to a
  named programme, body or report and stayed clear. The one item argued
  from general reasoning alone was highlighted.
- **Two recommendation sequences, split the same way.** The steps tied to
  a named source or case stayed clear. The general "should" statements
  that followed were highlighted.
- **One recommendation passage alternated** in runs of one to four
  sentences. It fits no rule here.
- **The survey of options that stayed clear** worked each option through a
  named organisation and its figures. The one highlighted in essay 1 gave
  each option a general reason.

Cautions about this table:

- **The same type went both ways.** One list of matched items was not
  highlighted: the one whose items each carried a specific fact (it is
  counted in both tables). One survey of options was highlighted and a
  shorter one was not. One figure-heavy passage *was* highlighted: it sat
  inside a signposted list. The split is closer to "general explanation
  against particulars worked through" than to any one sentence shape.
- **Inside one unit, the unit decided.** A unit is a paragraph, one list
  item or one step (section 1). A figure-heavy sentence inside a general
  item was highlighted with the item (essay 1). A general sentence inside
  an item built around a named case stayed clear with the item (essay 2).
  So never mark one sentence against the unit it sits in.
- **Passages that alternate general sentences with named cases were mostly
  clear.** Essay 2's opening section moved back and forth between a named
  case with its figures and a general statement about it. Of its first 30
  sentences, 0, 3 and 8 were highlighted in the three versions.
- **A list whose items are all alike went as a whole**: all general,
  highlighted; all particular facts, clear.
- **A list whose items differ went both ways.** In essay 1, two lists of
  general items with one or two figure-heavy items were highlighted
  whole. In essay 2, four lists or sequences were split between items,
  with the named-source items clear. So when one or two items differ in
  kind from the rest, sort the rest by their type and call the odd items
  uncertain. A split of a list, where a report drew one, fell between
  whole items.
- **Phrasing mattered as well as type.** In essay 2, passages changed
  state between versions when only their wording was polished (section 4).
  A type describes how a passage is built. It does not capture how
  predictable its wording is, and Turnitin names both.
- **Short passages are the least certain.** Stretches of one to three
  sentences between two longer blocks went either way.
- **Every count is out of a handful of blocks from one writer.** "1 / 1"
  means it happened once.

## 4. What changed between drafts

### Essay 1: two drafts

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

### Essay 2: three versions

**Rough against polished: small wording changes, more highlights.** The
two versions matched except for 36 sentences with a small edit each
(grammar, tighter wording, a stock linking phrase present or absent) and 6
sentences found only in the rough one. Nothing was restructured.

- Of the 36 sentences that differed in wording, 7 were clear in the rough
  version and highlighted in the polished one. None went the other way.
- Of the sentences that were word-for-word the same, 16 were clear in the
  rough version and highlighted in the polished one. One went the other
  way. Most sat beside a sentence that differed.
- One sentence differed by a single comma. It and two identical
  neighbours were clear in one version and highlighted in the other.
- In all, the polished version had 23 more highlighted sentences.

The rougher wording was the less highlighted. This fits Turnitin's
statement that it looks for consistently probable wording: the passages
that were clear only in the rough version carried the writer's own uneven
phrasing, slips included. It does not mean a slip protects a sentence. In
essay 1 a sentence with a slip was highlighted with its neighbours.

**Polished against reworded: heavy rewording, and the highlights moved.**
Most of the highlighted text differed between these two: 90 sentences
reworded, and 29 sentences in the polished version standing where the
reworded one has 42 others.

- Of 74 sentences highlighted in the polished version and reworded in the
  other, 54 were still highlighted there and 20 were clear.
- Of the 42 sentences found only in the reworded version, 25 were
  highlighted.
- 16 sentences clear in the polished version were highlighted in the
  reworded one. Eleven of them were word-for-word the same.
- The reworded version had fewer highlights than the polished one and more
  than the rough one.

Rewording sentence by sentence, with the passages built the same way, left
about three in four of those sentences highlighted. Compare essay 1, where
rebuilding a list as connected prose cleared most of it.

**Across both essays.** Sentences that were not touched changed state in
every comparison: 11 in essay 1, 17 and 12 in essay 2's two. In essay 1
they mostly cleared. In essay 2 they mostly went the other way. A change
to a passage changes the reading of the sentences around it, and the
direction cannot be assumed.

## 5. Adding a report

When the user offers a report to strengthen this file:

1. Work on it outside the skill folder. The report, its text, its score and
   anything naming the writer, course or institution never go into this file
   or the repository. Only counts and structure descriptions do.
2. Run `checker_report.py` and type each block as in section 1, before
   looking at how the existing rows would predict it.
3. Update the "Evidence so far" line. Two drafts of one piece count as one
   writer, and so do two pieces by the same person. Note the month of the report: Turnitin updates its model, and an
   observation may not survive an update.
4. For each block type seen, add the new counts beside the old ones, per
   writer. Add a row for a new type. Describe it by shape only, with no
   topic words from the document.
5. When a report contradicts a row, change the counts and say so in the
   log. Do not delete the row.
6. Recompute section 2's measures for the new report and add a column.
7. Update the counts in section 1's table of Turnitin's statements, and for
   each block note how the wording reads as well as how it is built.

## 6. Test record

How close the Turnitin rate score method (`ai-checkers.md`, section 7) has
come when checked against real reports. Quote the summary line at the end
of this section with every estimate. Add a row whenever a new report allows a blind check: estimate
first, from the text alone, then compare.

| Checked | Report | Models | Best guess minus Turnitin's score | Score inside the range |
|---|---|---|---|---|
| December 2026 | Essay 1, draft 1 (this log was built from it) | Haiku, Sonnet, Opus | -2, -4, -2 points | 3 of 3 |
| December 2026 | Essay 1, draft 2 (log cut back to draft 1 for the check) | Haiku, Sonnet, Opus | +2, -6, +3 points | 3 of 3 |
| December 2026, second round | Essay 1, draft 1 (this log was built from it) | Haiku, Sonnet, Opus | +4, +4, -1 points | 3 of 3 |
| December 2026, second round | Essay 1, draft 2 (log cut back to draft 1 for the check) | Haiku, Sonnet, Opus | -7, -3, -6 points | 3 of 3 |
| December 2026, third round | Essay 1, draft 1 (this log was built from it) | Haiku, Sonnet, Opus | +3, -3, -3 points | 3 of 3 |
| December 2026, third round | Essay 1, draft 2 (log cut back to draft 1 for the check) | Haiku, Sonnet, Opus | +1, -5, +1 points | 3 of 3 |
| December 2026, blind | Essay 2, rough version (nothing from essay 2 was in this log) | Haiku, Sonnet, Opus | +21, +12, +12 points | 0 of 3 |
| December 2026, blind | Essay 2, polished version (same) | Haiku, Sonnet, Opus | +13, -1, 0 points | 2 of 3 |
| December 2026, blind | Essay 2, reworded version (same) | Haiku, Sonnet, Opus | +11, +3, +6 points | 2 of 3 |
| December 2026, after essay 2 was added | Essay 1, draft 1 | Haiku, Sonnet, Opus | -3, -7, +4 points | 3 of 3 |
| December 2026, after essay 2 was added | Essay 1, draft 2 (log without that draft) | Haiku, Sonnet, Opus | -8, +3, +1 points | 3 of 3 |
| December 2026, after essay 2 was added, not blind | Essay 2, rough version | Haiku, Sonnet, Opus | +23, +11, +5 points | 1 of 3 |
| December 2026, after essay 2 was added, not blind | Essay 2, polished version | Haiku, Sonnet, Opus | -4, -9, -4 points | 3 of 3 |
| December 2026, after essay 2 was added, not blind | Essay 2, reworded version | Haiku, Sonnet, Opus | +17, +14, +3 points | 1 of 3 |
| December 2026, three rounds after the wording question was added | Essay 1, draft 1 | Haiku, Sonnet, Opus, three runs each | Haiku +8, -6, +4; Sonnet +6, -9, -1; Opus -7, -2, +6 | 9 of 9 |
| December 2026, three rounds after the wording question was added | Essay 1, draft 2 (log without that draft) | Haiku, Sonnet, Opus, three runs each | Haiku -8, -10, -9; Sonnet -9, -1, -8; Opus +1, +6, -1 | 9 of 9 |
| December 2026, three rounds after the wording question was added, not blind | Essay 2, rough version | Haiku, Sonnet, Opus, three runs each | Haiku +27, +17, +19; Sonnet +5, +13, +13; Opus -1, +3, +3 | 4 of 9 |
| December 2026, three rounds after the wording question was added, not blind | Essay 2, polished version | Haiku, Sonnet, Opus, three runs each | Haiku +7, +16, +2; Sonnet -3, -4, -5; Opus -13, -14, -14 | 6 of 9 |
| December 2026, three rounds after the wording question was added, not blind | Essay 2, reworded version | Haiku, Sonnet, Opus, three runs each | Haiku +11, +4, +27; Sonnet +2, 0, -5; Opus -3, 0, -4 | 8 of 9 |

How to read this record:

- **The essay 2 blind rows are the only real test of prediction so far.**
  The log held nothing from that essay when they were run. Seven of the
  nine best guesses were above Turnitin's score, by up to 21 points, and
  the range held the score in 4 of 9 runs. The method ran high on text it
  had not seen.
- **Where it ran high.** The models marked general sentences as
  highlighted one at a time, inside passages that were built around named
  cases. Turnitin left those passages clear as wholes. The miss was
  largest on the rough version, whose wording was the least polished.
  Sections 2 to 4 now record both findings.
- **Adding essay 2 to this log did not fix it for every model.** With the
  essay described here, one model came within 5 points on all three
  versions. The other two still ran 11 to 23 points high on the rough and
  reworded versions. A description of the passages was not enough for
  them: they still sorted sentence by sentence where Turnitin had treated
  the passage as one. Read a high estimate on a draft built around named
  cases with that in mind.
- **Essay 1 did not get worse** when essay 2 was added: six runs, all
  inside the range, best guesses 1 to 8 points off.
- **The wording question, the statements table and the whole-unit
  definition did not change the estimates.** They were added for reading
  a report, and 45 runs over three rounds checked that they did no harm
  to the estimate: best guesses averaged 7.5 points off, against 7.7 in
  the 15 runs before, and the range held Turnitin's score in 36 of 45
  runs, against 11 of 15. On essay 1 all 18 ranges held the score and
  best guesses were up to 10 points off. On essay 2 the same pattern as
  before showed: one model ran 2 to 27 points high, and another ran 13 to
  14 points low on the polished version every time.
- **A stricter whole-unit rule for the estimate was tried in the second
  of those rounds, and rejected.** It replaced the sorting step with
  three fixed definitions: a unit general throughout is highlighted, a
  unit built around particulars is clear, and a general unit with one
  named source is uncertain. Best guesses fell below Turnitin's score in
  14 of 15 runs, by 13 points on average and up to 27, and essay 1 went
  from about 6 points off to 16. Ranges grew from about 22 points to
  about 35. The guidance on units in sections 1 and 3 stays as it is. Do
  not harden it into fixed definitions like these.
- **A separate "mixed" class was tried after that, and rejected.** A
  general unit with one or two named cases got its own class, counted as
  a half in the best guess, because sentences marked uncertain in the 45
  runs above had been highlighted 51% of the time. Fifteen runs with one
  model: best guesses averaged 6.3 points off, against 5.2 for the same
  model on the method as it stands, and essay 1 went from 3.8 to 6.5.
  Every range held the score, but only because ranges doubled, from
  about 21 points to about 44. The class took about two-fifths of each
  draft that had not been reworked, and 57% of its sentences were
  highlighted: close to a coin flip, so naming it added width and no
  accuracy. No other weight for the class did better than the method as
  it stands. Do not add a mixed class unless reports from more writers
  show which way such units go.
- **What the firm calls are worth.** In the 45 runs on the method as it
  stands, sentences Opus called "expected highlighted" were highlighted
  about 80% of the time, and those it called "expected clear" about 22%.
  Across all three models the figures were 71% and 27%.
- **The polished version of essay 2 came out 10 to 14 points low in all
  six Opus runs of these two rounds, three with the mixed class and three
  without.** An earlier round had it 4 points low. The method sorts by how a
  passage is built, and that version differs from the rough one mainly in
  wording (section 4). The error that remains looks like wording, which
  the estimate does not use.
- **Sentence by sentence on essay 2**, the models agreed with Turnitin on
  51% to 71% of sentences when blind and 53% to 82% afterwards. Guessing
  the more common state throughout would score 51% to 63%.
- The essay 1 rows are one essay, three runs per model. The draft 1 rows
  are not independent, and one model said so unprompted in every round: it
  recognised the essay from this log.
- The later rounds repeated the first on the same text. The same model on
  the same draft gave a best guess up to 9 points away from its own
  earlier answer. Read any single best guess as good to about 9 points either way,
  before counting the method's own error.
- For draft 2 the models were told, as a user would say, that about a third
  had been rewritten. Their ranges were 21 to 65 points wide, so "inside
  the range" was not hard to achieve.
- Sentence by sentence on essay 1, the models agreed with Turnitin on 56% to 83% of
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

Say it this way with an estimate: on the essay this log was first built
from, best guesses landed within 10 points. On a second essay by the same
writer, checked before it was added here, they ran high by up to 21
points and the range missed Turnitin's score in 5 of 9 runs. The method
is untested on any other writer.

## 7. Log

| Added | Writers | Reports | Notes |
|---|---|---|---|
| December 2026 | 1 | 2 | First entries: two drafts of one essay, checked October 2026 |
| December 2026 | 1 | 5 | Second essay by the same writer, three versions, checked December 2026. Disagrees with essay 1 on citations (highlighted less than average here) and on untouched sentences (here they mostly became highlighted). Its reports split one matched list, one list of particulars and two recommendation sequences, each between whole items. New rows: table restated in prose, case for one position. New finding: wording alone moved highlights |
