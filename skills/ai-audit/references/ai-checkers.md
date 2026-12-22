# AI checkers: what they measure and how to read their reports

Read this whenever the user brings a detector result (a Turnitin AI Writing
Report, a GPTZero scan, a percentage someone quoted at them), or asks how
AI checkers work, why their text was flagged, or what a score means.

Facts about Turnitin below come from Turnitin's own pages, last read on
22 December 2026 unless noted:

- [Using the AI Writing Report](https://guides.turnitin.com/hc/en-us/articles/22774058814093-Using-the-AI-Writing-Report)
- [AI writing detection capabilities FAQs](https://guides.turnitin.com/hc/en-us/articles/28477544839821-Turnitin-s-AI-writing-detection-capabilities-FAQs)
- [File requirements for an AI Writing Report](https://guides.turnitin.com/hc/en-us/articles/28234943089933-File-requirements-for-an-AI-Writing-Report)
- The release notes and the blog post on sentence-level false positives
  (read October 2026)

Detectors change often; when a detail matters to a decision, say what date
it is from, and check the page again if you can.

## Contents

1. A detector is a different instrument from this audit
2. How Turnitin's AI detection works
3. Reading a Turnitin AI Writing Report
4. Other checkers
5. Why a passage gets flagged: what can and cannot be said
6. What the user can do, and what not to do
7. What one real report showed, by structure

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
  contains "delve". In the report behind section 7, a sentence with a
  negative parallelism went unflagged while definitions with no tells at all
  were flagged.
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
  the excluded bullets as "short non-sentence structures"; bullets written
  as full sentences were highlighted in the report studied for section 7.
  This is why the percentage and the amount of highlighted text can disagree.
- **File limits**: 300 to 30,000 words (the 300 must be long-form prose),
  under 100 MB, and `.docx`, `.pdf`, `.txt` or `.rtf`. In documents of only
  a few hundred words the result is close to all or nothing, because there
  is one scoring segment and no overlap.
- **Languages**: English, Spanish, Japanese, Arabic, German, Dutch, Turkish,
  French and Greek. The report guide's own list leaves out French and Greek;
  the file requirements page and the FAQ include them. Any other language,
  Malay and Indonesian included, gets no AI report at all, which is not the
  same as a 0% result.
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
- **Model coverage**: the FAQ lists the language models the English detector
  covers, and Turnitin keeps adding to it. A model missing from the list has
  not been shown to go undetected.
- **The AI check does not store the paper.** There is no separate repository
  for AI detection. Whether a submission is kept for *similarity* matching is
  the institution's setting. A draft kept there can match the final version
  in the similarity report, so a user checking drafts should ask whoever
  runs the check how it is set.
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

It prints the score and every prose sentence, split into highlighted and
not highlighted, with tables, headings and references removed. It reads the
report's own highlights; it does not re-score anything. Its sentence count
will differ slightly from Turnitin's, so quote Turnitin's percentage, not a
recount. If the user pasted text or a screenshot instead, work from what
they marked.

Then read it in this order:

1. **The state.** Only two of these are scores:

   | Shown | Means | What to do |
   |---|---|---|
   | 20-100% | Share of evaluated sentences labelled AI | Read the highlights |
   | 0% | No evaluated sentence labelled AI | Nothing to read; not proof of authorship |
   | `*%` | 1-19%, number and highlights withheld as less reliable | Don't guess the number |
   | `--` | Not processed: file requirements not met, or submitted before AI detection was available | Check the limits in section 2, then resubmit |
   | "Not enabled at time of submission" | The account had AI detection off | Resubmit |
   | Loading | Still processing; can take several minutes | Wait |
   | `!` | Turnitin failed to process it | Retry, then ask the Turnitin administrator |

2. **Where the highlights cluster.** By section and by sentence function:
   definitions, topic sentences, list items, examples with data, the
   writer's own evaluation, the conclusion. Clusters say more than the
   number.
3. **What the unflagged sentences have that the flagged ones lack.** This
   comparison, on the user's own text, is the most useful thing to show
   them. See section 5 for what tends to separate the two.
4. **What the score can and cannot establish** (section 2). Say it once,
   plainly, then move on to the text.

### Comparing two drafts

With reports for an earlier and a later draft, run:

```
python scripts/checker_report.py OLD.pdf --compare NEW.pdf
```

It sorts sentences into rewritten, untouched, removed and added, each split
by whether it was highlighted. Read it in this order:

1. **What was removed that was never flagged.** The script lists this first.
   Deleting it cannot have cleared a flag on it, and it is often the
   writer's own evidence or reasoning. Recommend putting it back.
2. **What was removed that was flagged.** The score falls when flagged text
   is deleted, whether or not the piece improved. Check that the argument
   still stands, that no conclusion or required section has gone, and that
   nothing elsewhere still refers to the missing text.
3. **What was rewritten and cleared, against what was rewritten and stayed
   flagged.** This shows the writer which of their own changes worked.
4. **Untouched sentences that changed state.** Each sentence is scored in
   context, so editing its neighbours can move it either way.

Two conditions for a fair comparison: use the same file format for both
drafts, as Turnitin advises, because the text is extracted differently from
each; and remember that a score changes only when a file is resubmitted, so
a gap of months may also include a model update. If either report shows
`*%`, its highlights are hidden and only the wording can be compared.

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

## 5. Why a passage gets flagged: what can and cannot be said

The detector does not explain itself, and Turnitin says individual
predictions "may not always be explainable in simple feature-by-feature
terms." So never tell a user *the* reason a sentence was flagged. What can
be said is what the flagged sentences in *their* report have in common, and
what the documented false-positive risks are.

Turnitin does say two things about the text itself, and they are the ground
to reason from:

- AI text picks the next word "in a consistent and highly probable fashion",
  while human writing "tends to be inconsistent and idiosyncratic".
- False positives can come from "content without a lot of structural
  variation, text that literally repeats itself, or text that has been
  paraphrased without developing new ideas".

So look at how a flagged sentence is built, not at its topic. The slots in
brackets stand for any content. Turnitin names the risk in the last column;
matching a sentence shape to it is this skill's reading, not Turnitin's.

| Structure | Shape | Risk it matches |
|---|---|---|
| Standard definition | [Term] is a [category] that [textbook features] | Paraphrased without new ideas; probable wording |
| Source summary | [Author] states that [finding], with nothing done with it | Paraphrased without new ideas |
| Signpost | [Answer or method] is covered in [number] [reasons, parts, areas] | Probable wording |
| Matched run | [Label]: [claim]. [Explanation]. Repeated at the same length for every item | Little structural variation |
| Stock recommendation | [Actor] should [general action] to [general benefit] | Probable wording |
| Restating close | Overall, [the points already made, one level more general] | Repeats itself |

Structures closer to what Turnitin calls idiosyncratic:

| Structure | Shape |
|---|---|
| Working with a figure | [Figure] compared, combined or limited by [another figure or a doubt] |
| Qualified source | [Source] says [finding], but [why it may not hold in this case] |
| Stated assumption | [What the writer takes as given here], because [reason] |
| Tied judgement | [Verdict] for [this case], given [a detail only this case has] |
| The writer's own phrasing | Uneven, plain or non-native wording that is still clear |

Use the shapes to describe the user's sentences, never as templates to fill
in. A piece rewritten to one shape has little structural variation again.
Correcting real errors is fine, and Turnitin says grammar-only fixes are
mostly not flagged, but smoothing a clumsy, genuine sentence into generic
prose moves it toward what detectors flag.

Two caveats to state when it matters:

- **Highlights work at segment level.** A sentence with an obvious human
  error can still be highlighted when the sentences around it are flagged;
  context feeds each score.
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
- **Deleting your own analysis to lower the score.** Removing flagged text
  shrinks the count without improving anything, and evidence, a caveat or a
  conclusion that goes missing costs marks. Rewrite it with more of your own
  reasoning, or keep it and accept the flag. Cut only what adds nothing.
- **Iterating against free detectors until they all say human.** See
  section 4.
- **Promising a target score.** No revision can guarantee one, and the
  number moves when Turnitin updates its model and the work is resubmitted.

If the work is genuinely the user's and they expect to be questioned, the
evidence that helps is process evidence: drafts, version history (Word or
Google Docs), notes, the sources they read, and being able to explain their
own choices in a conversation. Turnitin and most institutions treat the
score as a reason for that conversation, not as a verdict.

## 7. What one real report showed, by structure

Structural observations from one Turnitin report studied while building this
skill. Nothing from the document itself is reproduced: no wording, topic or
identifying detail.

| Structure | Highlighted? |
|---|---|
| Tables | No, consistent with Turnitin excluding them |
| Bullets written as full, evenly built sentences | Mostly |
| Standard definitions, signposts, stock recommendations, restating close | Mostly |
| Paragraphs working through figures, stated assumptions | Mostly not |
| Plain, non-native phrasing | Mostly not, but one sentence with a clear slip was highlighted along with its neighbours |

- **Tells did not predict flags.** One unflagged sentence used a negative
  parallelism, which is in `tells.md`; flagged definitions contained no tell.
- **Sentence length did not separate the two groups.** Both averaged about 20
  words.
- **Figures separated them only modestly**: 27% of highlighted sentences
  contained a figure other than a citation year, against 42% of the rest.

One report is a description, not a law. Use it as a list of things to look
for in the user's own report, and drop any that their report contradicts.
