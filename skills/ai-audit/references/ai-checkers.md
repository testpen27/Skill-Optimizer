# AI checkers: what they measure and how to read their reports

Read this whenever the user brings a detector result (a Turnitin AI Writing
Report, a GPTZero scan, a percentage someone quoted at them), or asks how
AI checkers work, why their text was flagged, or what a score means.

Facts about Turnitin below come from Turnitin's own pages:

- [Using the AI Writing Report](https://guides.turnitin.com/hc/en-us/articles/22774058814093-Using-the-AI-Writing-Report)
  and [AI writing detection capabilities FAQs](https://guides.turnitin.com/hc/en-us/articles/28477544839821-Turnitin-s-AI-writing-detection-capabilities-FAQs),
  last read 22 December 2026
- the release notes and the blog post on sentence-level false positives,
  read October 2026

Detectors change often; when a detail matters to a decision, say what date
it is from.

This file is the base layer: what Turnitin says. What real reports showed is
kept apart, in `observed-structures.md`.

## Contents

1. A detector is a different instrument from this audit
2. How Turnitin's AI detection works
3. Reading a Turnitin AI Writing Report
4. Other checkers
5. Why a passage gets flagged: what Turnitin says
6. What the user can do, and what not to do
7. Turnitin rate score: an assumed range for a draft

---

## 1. A detector is a different instrument from this audit

This skill's catalogue (`tells.md`) lists *surface* patterns a human reader
notices: puffery, "not just X but Y", "serves as", stock vocabulary. AI
detectors do not work from a list like that. Turnitin says its model "is
not explicitly programmed to evaluate specific signals such as burstiness,
perplexity, or other individual metrics"; it is a transformer classifier
trained on AI-generated and authentic academic writing, and it scores how
predictable each sentence's word choices are in the context of the text
around it. GPTZero likewise moved from perplexity-and-burstiness scoring to
an end-to-end deep-learning classifier in 2023.

Consequences to tell the user plainly:

- **Removing the tells does not reliably lower a detector score.** A text
  can be free of every pattern in `tells.md` and still be flagged, because
  fluent, generic, evenly built prose is predictable whether or not it
  contains "delve". In the reports logged in `observed-structures.md`, a
  sentence with a negative parallelism went unflagged while definitions with
  no tells at all were flagged.
- **A clean audit is not a forecast of a detector score**, and a high score
  is not a list of tells to fix. Never promise a score.
- The two do overlap: generic significance claims, summary conclusions and
  definitional filler are both tells *and* highly predictable text. That
  overlap is where revising for the reader and revising for the detector
  point the same way.

## 2. How Turnitin's AI detection works

- **Unit of scoring: the sentence, in context.** Each sentence gets a score
  from 0 to 1 based on the sentence and the text around it. Sentences above
  a threshold are labelled AI; the rest human. An October 2026 model update
  targeted accuracy at transitions between human and AI text.
- **The percentage** is the share of *evaluated* sentences labelled AI. It
  is not a probability that the document is AI-written, and it is not the
  share of all words in the file.
- **What is evaluated ("qualifying text")**: prose sentences in long-form
  writing. Removed before scoring: lists of short non-sentence items,
  headers, references, data tables, formulas and code. Turnitin describes
  the excluded bullets as "short non-sentence structures", so a bullet
  written as a full sentence can be evaluated. This is why the percentage
  and the amount of highlighted text can disagree.
- **Languages**: English, Spanish, Japanese, Arabic, German, Dutch, Turkish,
  French and Greek. An essay in any other language, Malay and Indonesian
  included, gets no AI score at all, which is not the same as 0%.
- **Minimum length**: at least 300 words of qualifying prose, or no score.
  In documents of only a few hundred words the result is close to all or
  nothing, because there is one scoring segment and no overlap.
- **Low scores are hidden.** Since July 2024, 1-19% shows as `*%` with no
  highlights, because Turnitin found false positives more frequent there.
  0% and 20-100% are shown.
- **Accuracy claims (Turnitin's own)**: under 1% of fully human documents
  flagged, for documents scoring over 20%; about 4% of individual sentences
  falsely flagged, more often in documents that mix human and AI text, and
  54% of those false-positive sentences sit right next to actual AI text.
  To keep false positives low it deliberately misses some AI text: "if we
  identify that 50% of a document is likely written by an AI tool, it could
  contain as much as 65% AI writing."
- **Turnitin's own list of false-positive risks**: "content without a lot of
  structural variation, text that literally repeats itself, or text that has
  been paraphrased without developing new ideas."
- **Paraphrasers and humanizers are detected, not hidden.** Detection of
  AI-paraphrased text arrived in 2023-24, of "bypasser"/humanizer tools in
  August 2025. Since August 2026 both are folded into one "AI-generated"
  category with one highlight colour; older reports showed a separate purple
  category for AI-paraphrased text. English only.
- **Grammar checkers**: Turnitin says ordinary spelling and grammar fixes
  from Grammarly and similar tools were mostly not flagged in its tests, but
  text from their *generative* features (rewrite, paraphrase, draft,
  summarise) "will likely be flagged".
- **Training data** included second-language writers and less common
  subjects, to reduce bias. Independent research is less reassuring about
  detectors in general: Liang et al. (2023, *Patterns*) found seven popular
  detectors flagged over half of non-native speakers' TOEFL essays as AI
  (average false positive rate 61%). That study predates Turnitin's current
  model and did not test it; cite it as a reason for caution, not as a
  measured Turnitin error rate.
- **Turnitin makes no misconduct finding.** Its report says the score
  "should not be used as the sole basis for adverse actions against a
  student". The similarity (plagiarism) score is a separate, independent
  measurement.
- Students normally cannot see the AI report; an instructor can download it
  as a PDF and share it. A report in a student's hands has usually been
  shared on purpose, often as a "review this before final submission" step.

## 3. Reading a Turnitin AI Writing Report

With the PDF, run:

```
python scripts/checker_report.py REPORT.pdf
```

It prints the score and every prose sentence in document order, grouped into
blocks: runs of consecutive sentences that are all highlighted or all not.
Tables, headings and references are removed. It also counts how the
highlights fall: how many blocks, how long, and how many highlighted
sentences stand alone. It reads the report's own highlights; it does not
re-score anything. Its sentence count
will differ slightly from Turnitin's, so quote Turnitin's percentage, not a
recount. It can also join a heading or caption to the sentence after it,
and split a sentence at an abbreviation such as "p.m." or before a
citation. Read those lines as the sentence they belong to, and tell the
user the sentence numbers are the script's, not Turnitin's. If the user pasted text or a screenshot instead, work from what
they marked.

Then read it in this order:

1. **The state.** `--` (not processed: too short, wrong format, unsupported
   language), `*%` (1-19%, deliberately unreported), 0%, or 20-100%.
2. **How the highlights fall.** Blocks or scattered sentences? Turnitin
   scores each sentence in the context of its neighbours, so start from the
   passage. Give the block count and the share of highlighted sentences
   that sit in blocks of three or more.
3. **What kind of passage each block is.** Ask two things of each
   highlighted block. How is it built: a definition and a signpost, a list
   of matched items, a recommendation, a summary? And how does the wording
   read: even and polished throughout, or uneven and plainly the writer's
   own? Then ask the same of the unhighlighted blocks.
   `observed-structures.md` has the block types seen so far, a table
   setting Turnitin's statements beside what reports showed, and how to
   use both. Where a block starts and stops is itself information: note
   what changes at each boundary.
4. **What the unhighlighted blocks have that the highlighted ones lack.**
   This comparison, on the user's own text, is the most useful thing to show
   them. Read single sentences last, and only where one stands apart from
   its block.
5. **What the score can and cannot establish** (section 2). Say it once,
   plainly, then move on to the text.

## 4. Other checkers

- **GPTZero**: sentence-level highlighting plus a document classification
  that includes "mixed" human/AI. Deep-learning classifier since 2023; its
  public explanations still talk about perplexity and burstiness, which
  describe the intuition rather than the model.
- **Scores are not comparable across tools.** Each detector has its own
  training data, threshold and definition of what it scores. A 30% on one
  and 70% on another is normal, not a contradiction to resolve.
- Free online checkers frequently disagree with each other and with
  Turnitin. Running a text through several of them and "fixing" until all
  say human is chasing noise, and some of those sites keep the text.

## 5. Why a passage gets flagged: what Turnitin says

The detector does not explain itself, and Turnitin says individual
predictions "may not always be explainable in simple feature-by-feature
terms." So never tell a user *the* reason a sentence was flagged.

Turnitin does say four things about the text itself. They are the base to
reason from:

1. **Probable wording.** AI text picks the next word "in a consistent and
   highly probable fashion", while human writing "tends to be inconsistent
   and idiosyncratic". The classifier is trained on that difference.
2. **Little structural variation.** False positives can come from "content
   without a lot of structural variation".
3. **Repetition.** They can also come from "text that literally repeats
   itself".
4. **Paraphrase without new ideas.** And from text "that has been
   paraphrased without developing new ideas".

And one thing about how it scores: each sentence is scored "in context with
the surrounding text". A highlight is a judgement about a sentence where it
sits, so the same sentence can be highlighted in one draft and clear in the
next.

These five points are all Turnitin offers. It publishes no list of sentence
types or passage types that get flagged, so anything more specific is
observation. That second layer is `observed-structures.md`: how highlights
fell in real reports, the block types seen, and how many writers each rests
on. Use the two layers in order:

- Explain a report from this section first. It applies to every report.
- Then bring in the observations, with their evidence count, as things to
  look for in the user's own report.
- Never present an observation as Turnitin's rule.

Two caveats to state when it matters:

- **Highlights work at passage level.** A sentence with an obvious human
  error can still be highlighted when the sentences around it are, and a
  sentence with a specific figure gets no exemption.
- **One report is one sample.** Patterns from a single document are
  hypotheses about that document, not laws of the detector.

## 6. What the user can do, and what not to do

**Be honest about the aim.** This skill helps a writer understand the report
and make the writing more specific and more their own. It does not help
disguise AI-generated text as human-written. If the user generated or
rewrote the text with AI, the fix is their institution's AI-use policy:
disclose as required, or redo the work. Say this once, without lecturing,
and keep helping with what is legitimate. If they say the work is their
own, believe them and help on that basis.

Revisions that improve the writing *and* address what the detector keys on:

- Work passage by passage, not sentence by sentence. Swapping words inside a
  highlighted block leaves the block as it was.
- Expect the neighbours to move. A sentence is scored in the context of the
  text around it, so reworking one passage can change the state of nearby
  sentences that were not touched, in either direction. It happened in
  every draft comparison in `observed-structures.md`. Do not chase single
  sentences from one report to the next; judge a revision by the passage.
- Replace a restated textbook definition with the definition applied to the
  case, in the writer's words, or cut it if the marker knows the term.
- Turn generic topic sentences into the claim itself.
- Add the writer's own reasoning where the text only reports: why this
  figure matters here, what it does not show, what they would check next.
- Break uniform structures where the content is not actually parallel.
- Cut or rewrite the generic conclusion so it says something specific to
  this piece.
- Keep the writer's voice, including the plain constructions in
  `human-signals.md`. Do not polish everything into uniform academic prose.
  In the one writer logged, a version with smoother wording had more
  highlights than a rougher version built the same way. That is a reason
  to leave the writer's own phrasing alone. It is not a reason to add
  slips, which the list below rules out.

Every rule in SKILL.md's rewriting section still applies: subtract and
sharpen, never inject, never invent specifics.

What not to do, and why:

- **Humanizer, paraphraser and "bypass" tools.** Turnitin detects them and
  counts their output as AI-generated, and using one is itself an integrity
  breach under most policies.
- **Synonym swapping, inserted typos, odd spacing or hidden characters.**
  They make the text worse, and character tricks are easy to spot by eye.
- **Moving prose into tables or bullet fragments to shrink the evaluated
  text.** It changes what is scored, not who wrote it, and markers notice.
- **Iterating against free detectors until they all say human.** See
  section 4.
- **Promising a target score.** No revision can guarantee one, and the
  number moves when Turnitin updates its model and the work is resubmitted.

If the work is genuinely the user's and they expect to be questioned, the
evidence that helps is process evidence: drafts, version history (Word or
Google Docs), notes, the sources they read, and being able to explain their
own choices in a conversation. Turnitin and most institutions treat the
score as a reason for that conversation, not as a verdict.

## 7. Turnitin rate score: an assumed range for a draft

A user may ask what Turnitin would say about a draft that has no report
yet. The skill answers only when asked with the words "Turnitin rate score"
(or "Turnitin rate"). That keyword is deliberate: a percentage from this
skill is an assumption, and the user should have to ask for one knowingly.
Asked in any other words, give no number and tell them the keyword.

**Key checks, before any number:**

| Check | If it fails |
|---|---|
| The user used the keyword | No number. Offer the passage reading instead, and name the keyword |
| The draft is in a language Turnitin scores (section 2) | Turnitin would give no AI score at all. Say so and stop |
| At least 300 words of prose, after setting aside tables, headings, references, code and short non-sentence bullets | Turnitin would not process it. Say so and stop |
| It is the whole draft | Give the range for the excerpt only, and say the full document may differ |
| The work is the writer's own, as far as they say | If they say it is AI-generated, the estimate is beside the point: section 6 applies |

**What the estimate uses.** This section, section 5 and
`observed-structures.md`, and nothing else. The pattern script
(`fingerprints.py`) and the tell catalogue belong to the audit, which
answers a different question. Run them only if the user also asks for an
audit.

**Method.** Turnitin's percentage is the share of evaluated prose sentences
it predicts as AI-generated, so estimate in sentences:

1. List the prose sentences Turnitin would evaluate and count them. Call
   the count N. The unit is the sentence, never the line, bullet or
   paragraph: one line can hold no sentence, one, or several.
   - **A heading-only line counts as zero.** A heading, table caption or
     bullet label with nothing after it on its line is not a sentence.
     Leave it out of every count.
   - **A heading or label followed by a sentence on the same line counts
     as that sentence only.** Pasted text often runs them together
     ("Risks. The first risk is..."). The heading or label is not a
     sentence of its own, whatever punctuation ends it. Ignore its words
     and count what follows.
   - **A bullet label plus a full-sentence bullet is therefore one
     sentence, not two.** "Cost. Panels are cheaper than in 2015." counts
     once. If two full sentences follow the label, the line counts as two.
   - A bullet written as a full sentence counts, with or without a label.
     A label followed only by a fragment ("Cost: lower than in 2015") is a
     short non-sentence bullet and counts as zero.
   - A sentence that the paste has cut short counts.
   - Where the paste has split one sentence over two lines, or left a
     citation on a line of its own, count the sentence once.
2. Read the draft as passages: whole units, as section 1 of
   `observed-structures.md` defines them. For each, decide what kind of
   passage it is, using Turnitin's statements in section 5 first and the
   block types in `observed-structures.md` second.
3. Sort each passage: expected highlighted, expected clear, or uncertain.
   Uncertain covers short passages (one to three sentences) between two
   longer ones, types the log has seen go both ways, and anything the log
   has not seen.
4. A passage the writer has reworked in their own phrasing is expected
   clear or uncertain, never expected highlighted. In testing, passage type
   alone over-predicted highlights on rewritten text by a wide margin. If
   the user has revised the draft and has not said which parts, ask; if
   they cannot say, judge from the phrasing and mark doubtful cases
   uncertain.
5. Work out three figures from the counts, where H is the number of
   expected-highlighted sentences and U the number of uncertain ones. A
   sentence takes the state of the passage it sits in. N, H and U are all
   sentence counts from step 1, so a line holding two sentences adds two:
   - low end = H / N
   - high end = (H + U) / N
   - best guess = (H + U / 3) / N

   Round each to a whole percentage. Then, if the range is narrower than 20
   points, widen it evenly on both sides to 20, staying between 0 and 100.
   If that leaves half points, round the low end down and the high end up.
   The best guess is worked out before the widening and does not move.
   Example: N = 50, H = 20, U = 6 gives 40% to 52%, best guess 44%; the
   range is 12 points wide, so it becomes 36% to 56%. The third of the
   uncertain sentences is a starting rule, not a measured one.
6. If the whole range sits under 20%, add that Turnitin shows `*%` there
   and no number.

**How to state the counts.** In the report, give H and U as sentences out
of N: "22 of 55 sentences" expected highlighted, "9 of 55 sentences"
uncertain. The expected-clear sentences are the rest, N minus H minus U,
and need no count of their own. Never give a count in lines, bullets or
paragraphs.

**What to say with the estimate, every time:**

- It is an assumption, not a Turnitin result, and Turnitin's model changes.
- What it rests on: the number of writers in `observed-structures.md`.
- How far off the method has been: see "Test record" in that file.
- A short draft can come out near all or nothing (section 2).
- It says nothing about who wrote the text.

**What not to do with the estimate:** do not promise that a revision
reaches a number, do not re-estimate after every small edit to steer the
draft toward the detector, and do not give the estimate to someone judging
another person's work as if it were evidence.

**A line-by-line list.** The report has no such list, and the estimate
does not need one. Give one only if the user asks for a line-by-line or
sentence-by-sentence prediction, and build it this way:

- One entry per counted sentence, in document order, each with one state:
  expected highlighted, expected clear or uncertain. The list has exactly
  N entries.
- A line that holds two sentences gets two entries, even when both have
  the same state. If the lines are numbered, keep the number and add a
  letter: 12a, 12b. This is how to show a line whose sentences differ,
  which happens where one passage ends and the next begins on the same
  line. Never give such a line one state, and never call it "mixed".
- A heading-only line gets no entry. If the user wants every line shown,
  write "not counted" beside it.
- Any mark belongs to a sentence, not to a line. If "x" marks expected
  highlighted, a line with two expected-highlighted sentences carries two
  marks, and a line with one of each carries one, on the entry it belongs
  to. The number of marks equals H, and the uncertain entries number U.
- Say with the list that the method sorts passages, and that sentence by
  sentence it has in several test runs done no better than guessing one
  state for every sentence (see "Test record" in
  `observed-structures.md`).
