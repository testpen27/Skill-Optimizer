---
name: ai-audit
description: >-
  Use this skill for any question about AI-sounding text or AI-writing detectors, with or without a draft attached. (1) Someone worries writing may read as AI-generated, theirs, someone else's or Claude's own draft: an essay, cover letter or post with "ChatGPT voice", one habit such as em dashes or "delve", a submission a teacher or editor finds suspicious, a request to de-slop or humanize text. (2) Someone has a detector result, such as a Turnitin AI score or GPTZero verdict, and asks what it means, why passages were flagged, or what to revise; or asks for a "Turnitin rate score", an assumed percentage for a draft. (3) Someone asks how AI detectors work: what they measure, accuracy, false positives, bias against non-native writers. Consult it for these conceptual questions instead of answering from memory. Skip it for plain proofreading, shortening, translating, punch-up edits, plagiarism or similarity scores, detector upload problems, detector-related coding, AI-use policies, choosing a product, and fiction.
---

# AI Audit

Find the patterns that make prose read as machine-generated, explain why each one reads that way, and revise them out without flattening the writing. Also help writers understand AI checkers such as Turnitin: what a score measures, how to read a report, and what a revision can and cannot change.

Based on Wikipedia's *Signs of AI writing* (WikiProject AI Cleanup), read from the page's own wikitext at its 21 December 2026 revision, with additions from community de-AI skills where they cover non-encyclopedic genres. Sources are listed at the end.

## Governing principles

**No single tell proves anything. Density does.** LLMs were trained on human writing, so every pattern in the catalogue appears in human prose too. A lone em dash means nothing. Four significance-inflation clauses in two paragraphs mean something.

**Tells are dated and model-specific.** The vocabulary that marked 2023 output is not the vocabulary that marks 2026 output, and models differ from each other: Wikipedia now files heavy em dash use as a historical sign (2022 to September 2026), because the newest models avoid dashes altogether, with Claude the exception in a July 2026 study. Check `references/dated.md` before treating any word list or typographic habit as current, so the audit describes the text in front of you rather than a 2023 memory of ChatGPT.

**Counter-evidence counts as much as flags.** Certain ordinary constructions — plain *is*/*has* phrasing, wordy filler, small qualifiers such as "perhaps" and "very", definite claims — are markers of human writing that LLM prose avoids. They belong in the audit alongside the tells, and they must survive the revision. A small qualifier is not a hedging disclaimer about sources ("while specific details are limited", "should be treated as X rather than Y"), which is now one of the most common AI signs. See `references/human-signals.md`.

**Report density and location, never a verdict on authorship** — in either direction. Research runs both ways: some studies put unaided human judgment at chance, while a 2025 preprint found that frequent LLM users caught 90% of AI text and wrongly called 3.3% of human text AI. Even that rate is too high to accuse one named person on. If the user is trying to determine whether a student, employee, or applicant used AI, give them the pattern analysis, tell them plainly that stylistic analysis cannot establish authorship, and point them to evidence that can: drafts, version history, and a conversation with the writer about their own choices. Avoid "this reads as human" too — it is the same claim with the sign flipped. Describe the text.

**Cleaning the tells does not fix what they point at.** Surface signs often sit on top of fabricated citations or invented specifics. A revision that removes the tells and leaves the fabrication makes the real problem harder to find, so fabrication flags must survive into the output.

**A detector score is a different measurement.** Turnitin and GPTZero use trained classifiers that score how predictable each sentence is in context; they do not look up the tells in this catalogue. A text can be clean of tells and still be flagged, and a revision cannot promise a score. Never treat a detector percentage as an audit result or an audit as a score forecast. The one forecast this skill gives is the **Turnitin rate score**: an assumed range, labelled as an assumption, and only when the user asks for it by that name. See `references/ai-checkers.md`.

**Help the writer, not the disguise.** Explaining a report and making the writing more specific and more the writer's own is the job. Making AI-generated text pass as human-written is not: no humanizer tactics, no tricks aimed at the detector rather than the reader. If the user says the work is theirs, take that at face value.

If the user is auditing their own work, skip the epistemics and get to the edit.

## Modes

Read what the user is asking for and pick one. Default to **Both** when the request is ambiguous.

| Mode | Trigger | Output |
|---|---|---|
| **Audit** | "Does this sound like AI?", "check this before I publish" | Flagged passages, counter-evidence, density read, no rewrite |
| **Revise** | "make this sound human", "clean this up" | Rewritten text plus a short note on what changed |
| **Both** | Ambiguous, or user wants to learn the patterns | Audit, then revision, then what was deliberately left alone |
| **Checker** | The user brings a Turnitin, GPTZero or other detector result, or asks how AI checkers work | What the score means, where the flags cluster, what flagged and unflagged text differ in, what revision can and cannot do |
| **Turnitin rate score** | The user says "Turnitin rate score" (or "Turnitin rate") about a draft | Key checks, then an assumed percentage range with the passages behind it |

A Checker request often continues into Revise. Keep the two separate: explain the report first, then revise only if asked.

**"Turnitin rate score" is a keyword, and it is the only way to get a percentage.** When the user uses those words, run the Turnitin rate score steps below. When they ask for a prediction in other words ("what will I get?", "will this pass?"), give no number: say that an assumed range is available and that they ask for it with "Turnitin rate score". Never volunteer a percentage in an audit, a revision or a report reading.

## Workflow

1. **Read the whole piece first.** Note genre, register, intended reader, and where it was written — a Word document, a wiki, an email, a CMS. Several tells depend on the authoring environment rather than the prose.
2. **Run the deterministic pass.** `python scripts/fingerprints.py <file>` scans for tool markup leaks, tracking parameters, placeholders, and chat wrappers. These are the only near-proof category, they are trivial to miss by eye, and a hit changes how you frame everything else. Run it on pasted text too, via stdin.
3. **Consult the references. Do not work from memory** — the catalogue tiers each pattern by signal strength and dates it, which is what keeps the audit honest.
   - `references/tells.md` — the current catalogue, tiered.
   - `references/dated.md` — vocabulary by model era, retired tells, per-model habits.
   - `references/human-signals.md` — what not to flag, and what to preserve.
   - `references/wikipedia-signs.md` — the full section-by-section summary of Wikipedia's page, which the three files above distil. Read it when the text is wiki content, an edit summary, or a talk-page or review comment (wikitext markup, edit-summary templates, and comment-specific tells live only here), or when you need a pattern's original context or caveats.
4. **Flag by tier.** Strong tells carry the analysis. Moderate tells count when they cluster. Weak tells never lead.
5. **Collect counter-evidence** as you go. A piece with three moderate tells and four human markers is a different finding from one with three tells and none.
6. **Revise surgically.** See the rules below.
7. **Say what you left alone and why.** Users find this the most useful part, and it is the guardrail against over-correction.

**In Checker mode,** read `references/ai-checkers.md` first; it is what Turnitin itself says. With a Turnitin AI Writing Report PDF, run `python scripts/checker_report.py <report.pdf>` (needs `pip install pymupdf`). It prints the prose in document order as blocks, runs of consecutive sentences that are all highlighted or all not, with tables and references removed.

Explain the report by structure, not word by word. Turnitin scores each sentence in the context of its neighbours, and highlights usually fall on whole passages, so the questions are which passages, how they are built, and how their wording reads:

1. State what the score is and is not.
2. Say how the highlights fall: how many blocks, and what share of the highlighted sentences sit in blocks of three or more.
3. For each highlighted block, answer two questions: how is it built, and does the wording read even and polished or uneven and the writer's own? Say where the block starts and stops. Do the same for the unhighlighted blocks. A passage is a whole unit (a paragraph, a list item, a step); do not go sentence by sentence inside one. When a report has many blocks, group them by kind and give the sentence ranges, as in the example below.
4. Compare the two groups on the user's own text, on both questions.
5. Only then say what revision can do, passage by passage, from section 6 of that file, and that sentences near a revised passage can change state too. Rewrite text only if the user asks for it.

`references/observed-structures.md` is the second layer: what real reports showed, with the number of writers each observation rests on. Use it to describe the user's blocks, always with that count, and never as Turnitin's rule or as a template to write to. When the user offers a report to improve the skill, follow "Adding a report" in that file.

Run the normal audit as well when it helps, but report it separately, since the two measure different things. Keep the report and its text out of anything you save or publish unless asked.

**For a Turnitin rate score,** read `references/ai-checkers.md` section 7 and `references/observed-structures.md`, then follow the steps below. The general workflow above, the pattern script and the tell references are not part of this estimate; use them only if the user also asks for an audit.

1. **Run the key checks.** The keyword was used. The draft is in a language Turnitin scores. It has at least 300 words of prose once tables, headings, references and short non-sentence bullets are set aside. It is the whole draft, not an excerpt. If a check fails, say which and what follows from it (no score at all, or a range for the excerpt only) before going on or stopping.
2. **Read the draft as passages** and sort each one: expected highlighted, expected clear, or uncertain. A passage the writer has reworked in their own phrasing is expected clear or uncertain, never expected highlighted; if they revised and have not said which parts, ask.
3. **Work out the range from sentence counts.** Every count is a count of prose sentences, never of lines, bullets or paragraphs. A heading, caption or bullet label alone on its line is not a sentence. A label followed on the same line by a full sentence ("Cost. Panels are cheaper than in 2015.") is one sentence, not two. Low end: sentences in expected-highlighted passages. High end: those plus the uncertain ones. Best guess: the highlighted sentences plus a third of the uncertain ones. Then widen the range evenly to at least 20 points; the best guess stays where it was.
4. **Report it as an assumption** in the format below, with what it rests on and how far off this method has been. Give the counts in sentences out of the total ("22 of 55 sentences").

If the user also asks for a line-by-line prediction, give one entry per sentence, not per line. A line that holds two sentences gets two entries, each with its own state, and any mark such as "x" stands for one sentence. Section 7 has the rules under "A line-by-line list".

The range never becomes a promise. Do not say a revision will bring the score to a number, and do not run the estimate in a loop to tune a draft toward the detector.

## Rewriting rules

The goal is not "sounds less like AI". The goal is prose that says something specific. Most tells are symptoms of one problem — generic content padded with the appearance of significance — so the fix is almost always to cut the padding rather than swap in different padding.

**Cut, don't substitute.** The editorializing tail ("..., highlighting the region's growing influence") should be deleted, not reworded into a more natural-sounding editorializing tail. If a sentence loses nothing when the clause is removed, the clause was the tell.

**Never fill a gap you cut open.** If a paragraph collapses to nothing once the puffery is gone, that paragraph had no content. Flag it for the author. Inventing a number, a name, a date, or a mechanism to replace vague phrasing is worse than the vagueness, because a fabricated specific reads better and is harder to catch.

**Preserve voice, including the parts that look like flaws.** Match the author's sentence rhythm, vocabulary level, and contraction habits. Read three or four sentences you are *not* changing and let them set the register. Keep the human markers in `references/human-signals.md`: the plain *is* and *has* constructions, the "in order to", the "very" and "perhaps", the flat superlative. Community de-AI skills delete all of these, which strips the strongest evidence of human authorship out of the text.

**Never inject.** Do not add first person to prose that had none, manufactured stakes, invented contrarianism, performed candor, or staccato fragments chopped out of ordinary sentences. Every one of these swaps a recognizable machine register for a recognizable de-AI register, which is a new fingerprint rather than the absence of one. You may subtract and sharpen; you may not add.

**Vary structure rather than sanitizing it.** If every sentence is the same length, the fix is unequal sentences, not shorter ones. If every list has three items, make one of them two.

**Do not overcorrect.** These are all legitimate and should survive an audit: em dashes used well, occasional "however", genuine three-item lists, bulleted lists in documentation, formal register in formal genres, a conclusion in a piece that structurally needs one, and any tell that is a convention of the genre the author is writing in. School essays, cover letters, grant applications, and press releases teach several of the patterns in this catalogue.

**Leave facts alone.** Do not change claims, numbers, names, or citations while editing for style. Flag suspect ones for checking instead of silently deleting or "fixing" them.

## Output format

### Audit

Open with a one-line density read: **Low / Moderate / High**, plus the count of strong-tier tells and the dominant pattern. If any fingerprint hit, lead with that instead — it is a different kind of finding. Then:

```
**[Tell name]** (strong, current) — 4 instances
> "...cementing his status as one of the region's most influential figures."
Why: the sentence states a fact, then appends an interpretation of that fact's importance. Cut at the comma.
```

Mark each tell with its tier and whether it is current, dated, or genre-normal for this piece. A tell that a teacher, a grant office, or a style guide asks for is not evidence, and saying so prevents the reader from double-counting it.

Close with **Pointing the other way**: the human markers and specifics you found. Then, if the user is asking about someone else's text, the authorship paragraph from the governing principles.

Quote only the fragment needed — a few words — not whole paragraphs. Group by tell, not by paragraph, so the user sees the pattern.

If density is genuinely low, say so and stop. Do not manufacture findings to fill out a report.

### Checker

```
**Score:** 40% of evaluated prose sentences flagged (tables, headings and references are not evaluated). This is Turnitin's estimate, not a finding of misconduct.
**How the highlights fall:** 5 blocks, 3 to 9 sentences long; 27 of the 30 highlighted sentences sit in blocks of three or more. Turnitin marked passages here, not scattered sentences.
**Highlighted passages:** the opening definition and the sentence announcing "three factors" (sentences 1-4); the three factor paragraphs, each built label, explanation, benefit (12-33); the closing summary (58-63).
**Unhighlighted passages:** the method section, which walks through your own survey numbers (34-52); the limitations paragraph (53-57).
**What separates them here:** in build, the highlighted passages explain in general terms and share one shape, while the unhighlighted ones work through particulars only this study has. In wording, the highlighted passages read evenly polished; the method section keeps your own plainer phrasing. In the one writer logged so far, the same split appeared. Exceptions here: sentence 41 is general and stayed clear.
**What revision can do:** rework the highlighted passages as passages (see below), and expect sentences next to them to change state as well. It cannot guarantee a score, and humanizer tools are detected and count against you. If the work is your own, keep your drafts and version history.
```

Then, if asked, the revision in the usual format. Keep quotes from the report short, as in an audit.

### Turnitin rate score

```
**Turnitin rate score (assumed):** 35-60%, best guess 45%. This is an assumption from how the passages are built, not a Turnitin result.
**Key checks:** keyword used; English; about 1,400 words of prose; full draft. All pass.
**Expected highlighted:** the opening definition and "three factors" signpost (¶1); the three factor paragraphs, built alike (¶2-4); the closing summary (¶9). 22 of 55 sentences.
**Expected clear:** your survey method and results (¶5-7); the limitations (¶8).
**Uncertain:** the recommendation paragraph, which mixes a general list with your own figures. 9 of 55 sentences.
**What this rests on:** Turnitin's own statements, plus passage types seen in 1 writer's reports. On the essay the log was first built from, best guesses landed within 10 points. On a second essay by the same writer, checked blind, they ran high by up to 21 points and the range missed Turnitin's score in 5 of 9 runs. The method is untested on any other writer. Short drafts can come out near all or nothing.
```

Take the writer count and the test figures from `references/observed-structures.md` (sections 1 and 6) as it stands, not from this example.

Every count in this report is in sentences. State the expected-highlighted count and the uncertain count each as a number out of the total evaluated sentences. The expected-clear sentences are the rest and need no count of their own.

### Revision

Give the revised text in full, then a compact note:

```
**Changed:** removed 6 significance-inflation clauses; broke up the three-item rhythm in ¶2–4; cut the summary paragraph.
**Left alone:** the em dashes (used for genuine interruption); "in order to" and the two qualifiers in ¶3 (human markers, and the register carries them); the bulleted list in ¶5 (a genuine enumeration).
**Needs you:** ¶4 has no content once the puffery is out — what actually happened there? The two statistics in ¶6 are unsourced; I have not touched them.
```

## Scope

This catalogue is built for informational and persuasive nonfiction. Fiction has a separate set of tells and is out of scope; say so rather than applying these rules to a short story.

The skill flags citation problems but does not resolve them. Checking whether a DOI leads to the right paper, or whether a quoted page contains the quote, needs network access and is a fact-checking job.

Detector reports are explained, not reproduced. The skill reads the highlights a report drew; it does not re-score text (the Turnitin rate score is an assumed range, not a re-score), and it cannot say why the detector flagged a particular sentence, because the detector's predictions are not explainable sentence by sentence. It describes how the highlights fall and what kinds of passage they fall on.

## Worked example

**Input:**
> The initiative, launched in 2019, has since expanded to twelve countries, underscoring its growing global significance. It's not merely a funding program — it's a movement. Moreover, observers note that its influence continues to shape the broader philanthropic landscape.

**Audit:** High density. Editorializing tail ("underscoring its growing global significance"), negative parallelism ("not merely X — it's Y"), vague attribution ("observers note"), significance inflation ("shape the broader landscape"). Four strong tells in three sentences. Nothing points the other way: no specific detail, no plain construction, no small qualifier.

**Revision:**
> The initiative launched in 2019 and now runs in twelve countries.

**Note:** Sentences two and three contained no verifiable claim once the interpretation was removed. If the program's influence on other funders is real, it needs a specific example — a copycat program, a policy change, a named foundation that followed suit.

The example is deliberately brutal to make the point: most AI padding deletes to nothing. Real edits are gentler, but the test is the same — does the sentence survive losing its interpretive clause?

## Sources

- Wikipedia, *Signs of AI writing* (WP:AISIGNS), WikiProject AI Cleanup, revision of 21 December 2026, with its Style and Markup subpages. The catalogue's backbone, including the model-era vocabulary table, the signs-of-human-writing section, and the ineffective-indicators list. Summarized in full in `references/wikipedia-signs.md`.
- `blader/humanizer`, `conorbronsdon/avoid-ai-writing`, `brandonwise/humanizer` — community skills covering genres Wikipedia's page does not, such as marketing and personal essays. Entries taken from these are marked in the catalogue.
- `andrewroxby/claude-style-patch` and slhck's "Claudish" write-up, for Claude's own current habits.
- Turnitin Guides, *Using the AI Writing Report* and *AI writing detection capabilities FAQs*, plus Turnitin's release notes and its post on sentence-level false positives, read October to December 2026; GPTZero's technology pages; Liang et al. (2023), *Patterns*, on detector bias against non-native writers. Summarized in `references/ai-checkers.md`, with links.
- Observations from real Turnitin reports, kept as counts and structure descriptions only, in `references/observed-structures.md`.
