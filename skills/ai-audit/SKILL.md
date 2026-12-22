---
name: ai-audit
description: >-
  Use this skill whenever anyone worries that writing might come across as AI-generated, whether it's their own or someone else's, or wants to understand an AI checker's verdict. Examples: a writer who fears readers will think their newsletter, blog, essay, cover letter, or post came from a bot because of habits like heavy em dash use, words like "delve", or tidy three-part lists; a student with a Turnitin AI score or GPTZero result asking what it means and why passages were flagged; a teacher, editor, or reviewer suspicious of a submission; a draft to check for "ChatGPT voice" before publishing or sending; anyone asking to de-slop or humanize text. It flags passages that read as LLM output, explains why, reads detector reports, and revises without flattening voice. Use it even when the user names only one tell, and to check your own drafts. Skip it for plain proofreading, shortening, translating, punch-up edits where AI-sounding isn't the worry, plagiarism or similarity reports, and fiction.
---

# AI Audit

Find the patterns that make prose read as machine-generated, explain why each one reads that way, and revise them out without flattening the writing. Also help writers understand AI checkers such as Turnitin: what a score measures, how to read a report, and what a revision can and cannot change.

Based on Wikipedia's *Signs of AI writing* (WikiProject AI Cleanup), read from the page's own wikitext in September 2026, with additions from community de-AI skills where they cover non-encyclopedic genres. Sources are listed at the end.

## Governing principles

**No single tell proves anything. Density does.** LLMs were trained on human writing, so every pattern in the catalogue appears in human prose too. A lone em dash means nothing. Four significance-inflation clauses in two paragraphs mean something.

**Tells are dated and model-specific.** The vocabulary that marked 2023 output is not the vocabulary that marks 2026 output, and models differ from each other: em dashes now point toward Claude and away from ChatGPT, curly quotes the reverse. Check `references/dated.md` before treating any word list or typographic habit as current, so the audit describes the text in front of you rather than a 2023 memory of ChatGPT.

**Counter-evidence counts as much as flags.** Certain ordinary constructions — plain *is*/*has* phrasing, wordy filler, hedges, definite claims — are markers of human writing that LLM prose avoids. They belong in the audit alongside the tells, and they must survive the revision. See `references/human-signals.md`.

**Report density and location, never a verdict on authorship** — in either direction. Research runs both ways: some studies put unaided human judgment at chance, while a 2025 preprint found frequent LLM users right about 90% of the time, which still means roughly one false accusation in ten. If the user is trying to determine whether a student, employee, or applicant used AI, give them the pattern analysis, tell them plainly that stylistic analysis cannot establish authorship, and point them to evidence that can: drafts, version history, and a conversation with the writer about their own choices. Avoid "this reads as human" too — it is the same claim with the sign flipped. Describe the text.

**Cleaning the tells does not fix what they point at.** Surface signs often sit on top of fabricated citations or invented specifics. A revision that removes the tells and leaves the fabrication makes the real problem harder to find, so fabrication flags must survive into the output.

**A detector score is a different measurement.** Turnitin and GPTZero use trained classifiers that score how predictable each sentence is in context; they do not look up the tells in this catalogue. A text can be clean of tells and still be flagged, and a revision cannot promise a score. Never treat a detector percentage as an audit result or an audit as a score forecast. See `references/ai-checkers.md`.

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

A Checker request often continues into Revise. Keep the two separate: explain the report first, then revise only if asked.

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

**In Checker mode,** read `references/ai-checkers.md` first. With a Turnitin AI Writing Report PDF, run `python scripts/checker_report.py <report.pdf>` (needs `pip install pymupdf`) to split the text into highlighted and unhighlighted sentences, with tables and references removed. Then: state what the score is and is not; show where the highlights cluster by section and sentence type; compare how the flagged sentences are built against the unflagged ones in the user's own text, using the structures in section 5 of that file; and only then suggest revisions, from section 6. If there is no score, use the state table in section 3 and the file and language limits in section 2 to say why. Run the normal audit as well when it helps, but report it separately, since the two measure different things. Keep the report and its text out of anything you save or publish unless asked.

With reports for two drafts, run `python scripts/checker_report.py OLD.pdf --compare NEW.pdf` and lead with what was removed, not with the score. A score that fell because the writer deleted their own evidence or conclusion is a worse draft, so say that before saying what worked.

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
**Where it clusters:** the standard definitions in the introduction, the matched run of bullets in the methods section, and the close. The paragraph that works through the survey figures is unflagged.
**Flagged vs unflagged here:** flagged sentences are standard definitions, signposts and same-length bullets; unflagged ones limit a figure or qualify a source. Turnitin itself names low structural variation, repetition and paraphrase without new ideas as risks. It does not say why any one sentence was flagged.
**What revision can do:** make those passages specific and yours (see below). It cannot guarantee a score, and humanizer tools are detected and count against you.
```

Then, if asked, the revision in the usual format. Keep quotes from the report short, as in an audit.

### Revision

Give the revised text in full, then a compact note:

```
**Changed:** removed 6 significance-inflation clauses; broke up the three-item rhythm in ¶2–4; cut the summary paragraph.
**Left alone:** the em dashes (used for genuine interruption); "in order to" and the two hedges in ¶3 (human markers, and the register carries them); the bulleted list in ¶5 (a genuine enumeration).
**Needs you:** ¶4 has no content once the puffery is out — what actually happened there? The two statistics in ¶6 are unsourced; I have not touched them.
```

## Scope

This catalogue is built for informational and persuasive nonfiction. Fiction has a separate set of tells and is out of scope; say so rather than applying these rules to a short story.

The skill flags citation problems but does not resolve them. Checking whether a DOI leads to the right paper, or whether a quoted page contains the quote, needs network access and is a fact-checking job.

Detector reports are explained, not reproduced. The skill reads the highlights a report drew; it does not re-score text, and it cannot say why the detector flagged a particular sentence, because the detector's predictions are not explainable sentence by sentence.

## Worked example

**Input:**
> The initiative, launched in 2019, has since expanded to twelve countries, underscoring its growing global significance. It's not merely a funding program — it's a movement. Moreover, observers note that its influence continues to shape the broader philanthropic landscape.

**Audit:** High density. Editorializing tail ("underscoring its growing global significance"), negative parallelism ("not merely X — it's Y"), vague attribution ("observers note"), significance inflation ("shape the broader landscape"). Four strong tells in three sentences. Nothing points the other way: no specific detail, no plain construction, no hedge.

**Revision:**
> The initiative launched in 2019 and now runs in twelve countries.

**Note:** Sentences two and three contained no verifiable claim once the interpretation was removed. If the program's influence on other funders is real, it needs a specific example — a copycat program, a policy change, a named foundation that followed suit.

The example is deliberately brutal to make the point: most AI padding deletes to nothing. Real edits are gentler, but the test is the same — does the sentence survive losing its interpretive clause?

## Sources

- Wikipedia, *Signs of AI writing* (WP:AISIGNS), WikiProject AI Cleanup, read September 2026. The catalogue's backbone, including the model-era vocabulary table, the signs-of-human-writing section, and the ineffective-indicators list. Summarized in full in `references/wikipedia-signs.md`.
- `blader/humanizer`, `conorbronsdon/avoid-ai-writing`, `brandonwise/humanizer` — community skills covering genres Wikipedia's page does not, such as marketing and personal essays. Entries taken from these are marked in the catalogue.
- `andrewroxby/claude-style-patch` and slhck's "Claudish" write-up, for Claude's own current habits.
- Turnitin Guides, *Using the AI Writing Report*, *AI writing detection capabilities FAQs* and *File requirements for an AI Writing Report*, read December 2026, plus Turnitin's release notes and its post on sentence-level false positives, read October 2026; GPTZero's technology pages; Liang et al. (2023), *Patterns*, on detector bias against non-native writers. Summarized in `references/ai-checkers.md`.
