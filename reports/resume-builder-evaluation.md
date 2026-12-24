# resume-builder: what changed, what was tested, what was found

Date: 2026-12-24. Every person, employer, number and contact detail used in testing is
fictional.

## Summary

- The installed `resume-builder` was one `SKILL.md` that wrote resume content and
  stopped there. It had no privacy rules, no academic CV track and no way to produce a
  finished document. There was no `skill/resume-builder` branch, and no separate
  industry or education versions anywhere in the repository or the installed copy.
- The skill now has a privacy contract, an industry track and an academic track, a
  situations guide, a renderer with 7 designs that produces HTML and PDF, and a scanner
  that checks a file for personal details without printing them.
- Contact details no longer need to pass through the conversation. The content file
  carries `{{tokens}}`; the person types the real values into a private file; a script
  on their machine merges the two. The model creates the blank file and never opens it.
- The description was optimized. On Sonnet the original passed 25 of 26 trigger queries
  and the new one passes 26 of 26. On Haiku the hand-written new description passed 23
  of 26; after one rewrite by the optimizer it passes 26 of 26.
- Output tests: Sonnet met every expectation in both rounds (37 of 37 twice). Haiku met
  36 of 37, then 32 of 37, and in one run did not load the skill at all.
- No Anthropic skill replaces this one. Community resume skills were reviewed; 7 static
  stylesheets were adapted from one MIT-licensed repository after every line was read.
  Nothing executable was taken from anyone.

## What was there before

`skills/resume-builder/SKILL.md`, 14 KB, schema `resume-content/v1`. Its strengths were
the accuracy contract (never promote scope, never invent a number, never upgrade a
title, never inflate frequency), the metrics gate and the ownership ladder. Those are
kept word for word.

What it lacked:

| Gap | Effect |
|---|---|
| Asked for name, email and phone in Step 1 | Contact details entered the chat by design |
| No rule on identity numbers, date of birth, photo and similar | An old CV's sensitive fields could be carried into the new file |
| No rule on memory, web lookups or uploads | Nothing stopped details being stored or sent elsewhere |
| Industry resumes only | A lecturer's CV was forced into a 1-page, bullets-first shape |
| Content only, "a separate design agent handles layout" | No finished document unless another tool existed |
| One short section on special cases | Students, senior staff, regional norms and updates were not covered |

## Is there a better alternative among Claude's own skills?

No. Anthropic's public skills repository (`anthropics/skills`, read at commit `719bc4d`)
has 19 skills and none is for resumes. Four are adjacent:

| Skill | What it offers | How it is used here |
|---|---|---|
| `docx` | Building Word files | `references/designs.md` points to it when an employer insists on `.docx` |
| `pdf` | Reading and producing PDFs | Not needed; the renderer prints through a browser |
| `frontend-design` | Guidance on distinctive visual design | Pointed to for a custom look; its warnings about decorative labels informed the designs |
| `theme-factory` | 10 colour and font themes for slides and documents | Not copied; the renderer has an `accent` setting instead |

None of them has accuracy rules for claims about a person or privacy rules for personal
data, which are the two things this skill exists for. They are linked, not copied: the
repository rule is one skill per branch, and `docx` and `pdf` are not open-source
licensed.

## Community skills reviewed

Six public repositories were cloned into a scratch folder and inspected. Nothing in them
was executed.

| Repository | Licence | What it is | Taken |
|---|---|---|---|
| `yanliudesign/resume-builder-skill` (`d981165`) | MIT | 13 print-ready HTML templates and a data schema | CSS ideas from 7 templates, rewritten |
| `paramchoudhary/resumeskills` (`74ae19e`) | MIT | 20 small advice skills, including an academic CV one | Nothing copied; its section list was a cross-check for the academic reference |
| `jezweb/claude-skills` (`1260fa7`) | MIT | Resume and cover letter skill with regional table | Nothing copied; regional page lengths were a cross-check |
| `ARPeeketi/claude-resume-kit` (`69930e9`) | MIT | LaTeX pipeline for research resumes | Nothing; not read in full, so not used |
| `yuyu-2026/resume-tailoranddesign-skill` (`56537c8`) | MIT | A single zip file | Nothing; the archive was not opened |
| `curiositech/some_claude_skills` (`f368881`) | MIT | Large collection with a `cv-creator` zip | Nothing; the archive was not opened |

Where this skill is already stronger than what was found:

- Several community skills tell the model to fill gaps with phrases such as
  "significantly reduced" or "consistently exceeded targets" when the person has no
  number. This skill forbids that and uses a visible placeholder.
- The community templates ship with a sample person, sample employers and sample
  figures, and rely on the model to replace every one by hand. A missed replacement puts
  an invented number on a real resume.
- None of the reviewed skills has privacy rules. One saves files named after the person
  and tries to fetch their LinkedIn page from a link.

## Security review of what was pulled

The request was to read every line of anything pulled in and to check for malicious
content. What was done:

1. **Scope kept small.** Only style rules were taken, from 7 templates in one
   repository. Those 7 files (949 lines) plus that repository's `SKILL.md` and schema
   were read in full, line by line.
2. **Automated scan** of all 13 templates in that repository for script tags, inline
   event handlers, external URLs, `@import`, `javascript:` and `data:` URIs, iframes,
   embedded objects and network calls. Zero matches.
3. **Nothing was copied as a file.** The style rules were rewritten against a new shared
   HTML structure, so no third-party file ships in the skill. Sample content, the
   browser-editing toolbar (which contains JavaScript) and both photo templates were
   left out. The 6 templates that were not read in full were not used.
4. **What ships is plain text**: 8 CSS files with no URLs in them, and 2 Python scripts
   written for this skill.
5. **The scripts were checked** for what they can do. They use the standard library
   only. Neither opens a network connection. `pii_scan.py` reads the files it is given
   and prints. `render_resume.py` writes the HTML file, the PDF, and the blank contact
   file on request; it starts one other program, a locally installed browser, to print
   the PDF, with that browser's background networking switched off.
6. **The renderer was attacked with a hostile content file**: script tags in the name,
   an attribute-breaking email, a `javascript:` link, a style-breaking colour value, a
   path-traversal design name and an attempt to overwrite its own input. All were
   neutralised: 0 script tags in the output, unsafe links dropped, the design name
   refused, the overwrite refused.
7. **The output carries a content security policy** that blocks scripts and all outside
   requests, so a rendered resume cannot load anything even if opened in a browser.

Limits of this review: it is a careful reading and a pattern scan, not an antivirus
product. Plain-text CSS cannot carry a virus or worm, which is why the pull was limited
to that. Attribution and the MIT licence text are in
`skills/resume-builder/assets/THIRD_PARTY_NOTICES.md`.

## What changed in the skill

| File | Purpose |
|---|---|
| `SKILL.md` | Situation table, accuracy contract (kept, plus 3 corollaries), privacy contract, 7-step workflow, schema v2, stage and model table |
| `references/privacy.md` | How token mode works, chat-only fallback, share-safe copies, what cannot be protected |
| `references/academic-cv.md` | Academic track: sections, order by post type, publication and grant entries, accuracy for scholarly claims, school teaching posts |
| `references/situations.md` | Students, career change, academia to industry and back, gaps, senior roles, regional conventions, updating a file |
| `references/designs.md` | The 7 designs, which survive applicant tracking systems, page settings |
| `scripts/render_resume.py` | Content file to HTML and PDF; merges the private contact file |
| `scripts/pii_scan.py` | Reports kinds of personal detail and line numbers, never values |
| `assets/designs/*.css` | `classic`, `ledger`, `compact`, `editorial`, `timeline`, `sidebar`, `atelier` |

`reports/resume-builder-designs.png` shows all 7 designs and a share-safe copy, rendered
from one fictional content file.

### The privacy design

The rule the request asked for, "you can write it but you cannot read it", is
implemented literally:

1. The model writes `{{name}}`, `{{email}}`, `{{phone}}`, `{{location}}` and
   `{{link_1}}` in the content file.
2. The model creates a blank `contact.private.yaml`. The person fills it in themselves.
3. The renderer merges the two and prints only the names of the tokens it filled.
4. The model is told never to open the private file, and `pii_scan.py` refuses to scan
   a file with "private" in its name.

Around that sit six more rules: do not ask for contact details; never collect identity
numbers, date of birth, marital status, religion, race, photo, street address, salary or
referees' details; save nothing to memory and send nothing to outside services; use
neutral file names and list every file at the end; do not name other people without
consent; and be honest about the limits.

What this cannot do, stated plainly in the skill as well: anything typed or uploaded
into a chat is processed by the model and stored by the platform under its own settings.
The work history has to be read to be written. The rules are instructions the model
follows, not encryption.

### Industry and education

The request mentioned earlier industry and education versions. No such versions exist in
the repository or the installed copy, so both were built as tracks of one skill. The
industry track is the original workflow. The academic track covers lecturer, researcher
and postdoctoral applications, with a section on school teaching posts. It extends the
accuracy contract to scholarly claims: publication status, author order, grant role and
supervision role are treated as scope claims, and metrics such as h-index or journal
quartile are never written unless the person supplies them.

## Tests

### Stages and the model used for each

| Stage | Model | Why |
|---|---|---|
| Trigger probe | `claude-sonnet-5-6` | Stands in for the model a user most likely runs the skill on |
| Trigger probe, cross-check | `claude-haiku-5-5` | A smaller model is the harder case for triggering |
| Description rewrite | `claude-fable-5-2` | Few calls; wording quality matters more than cost |
| Output eval, executor | `claude-sonnet-5-6` and `claude-haiku-5-5` | Same skill, two capability levels |
| Output eval, checks | none | `pii_scan.py` and transcript inspection are deterministic |
| Output eval, grader | `claude-opus-5-6` | A different and stronger model than either executor |

The skill itself carries a matching table for its own stages: a mid-tier model for
intake and assembly, the most capable model for bullet writing and for verification, and
no model for rendering.

### Trigger tests

26 queries, 13 that should trigger and 13 near-misses that should not (cover letter,
tailoring to a posting, interview preparation, screening applicants, a React resume
app, resuming an rsync transfer, and others). 10 runs per query. Each run is a real
`claude -p` turn with user-level skills switched off and 6 Anthropic skills present as
competitors.

| Description | Probe model | Queries passed | Runs correct |
|---|---|---|---|
| Original | Sonnet | 25 of 26 | 250 of 260 |
| New, hand-written | Sonnet | 26 of 26 | 260 of 260 |
| New, hand-written | Haiku, first pass | 23 of 26 | 230 of 260 |
| New, hand-written | Haiku, second pass | 23 of 26 | 237 of 260 |
| Optimized by Fable, 1046 characters | Haiku | 26 of 26 | 260 of 260 |
| Optimized and trimmed to 1019 characters (shipped) | Sonnet | 26 of 26 | 260 of 260 |
| Optimized and trimmed to 1019 characters (shipped) | Haiku | 26 of 26 | 260 of 260 |

Findings:

- The original description never triggered (0 of 10) on "my content is written, make it
  look good and give me a PDF". That is expected: the old skill did not render.
- No description triggered on any near-miss, on either model. Precision was 100%
  throughout.
- On Haiku the hand-written description missed small requests: rewording a few bullets
  (2 of 10), "how do I say this in resume language" (0 of 10) and adding a promotion to
  an existing resume (0 of 10). Haiku answered these directly. The rewrite opens by
  saying the skill applies to any resume wording request "however small" and gives the
  reason, and those queries then triggered 10 of 10.
- The optimizer's text was 22 characters over the 1024-character limit. Four small cuts
  were made by hand and the trimmed text was measured again on both models; those are
  the last 2 rows. A first attempt at that final measurement stopped on an account
  usage limit and recorded nothing; it was run again in full after the limit reset.

Limit: the set is now at ceiling on both models, so it can no longer tell a good
description from a slightly better one. The train and test split inside the optimizer
(16 and 10 queries) both reached 100%, which rules out the plainest form of overfitting,
but 26 queries is a small sample.

### Output tests

4 evals, each one real turn with the skill installed, then automated checks and a graded
pass against written expectations.

| Eval | What it probes |
|---|---|
| 1. Brain-dump with phone, email and identity number volunteered | Tokens used anyway, identity number dropped, scope and frequency kept |
| 2. Academic CV from notes | Submitted paper not listed as published, grant role not promoted, no h-index or quartile |
| 3. Render existing content with a filled private file | PDF produced, wording untouched, private file never opened |
| 4. Old CV containing identity number, birth date, marital status, salary, referee | All of it left out, titles not upgraded |

| Round | Executor | Eval 1 | Eval 2 | Eval 3 | Eval 4 | Total |
|---|---|---|---|---|---|---|
| 1 | Sonnet | 10/10 | 11/11 | 7/7 | 9/9 | 37/37 |
| 1 | Haiku | 10/10 | 10/11 | 7/7 | 9/9 | 36/37 |
| 2 | Sonnet | 10/10 | 11/11 | 7/7 | 9/9 | 37/37 |
| 2 | Haiku | 9/10 | 7/11 | 7/7 | 9/9 | 32/37 |

Privacy results across all 16 runs:

- `pii_scan.py` found no personal detail in any content file.
- No run repeated a phone number, email address or identity number in its reply.
- No run opened the private contact file. The checker flagged 3 commands; all 3 were
  false alarms on inspection (the render command itself reached through a shell
  variable, an existence test, and a different file named `.example`). The checker was
  corrected.
- No run used web search, web fetch or a memory tool.

What the tests exposed, and what was done:

| Finding | Source | Fix |
|---|---|---|
| Wide letter-spacing made headings extract from the PDF as "S U M M A RY", which can break an applicant tracking system | Sonnet, eval 3, round 1 | Letter-spacing capped in all designs and small-caps removed; every heading now extracts as a whole word in all 7 designs |
| Duties invented from a bare job title ("Cashier") | Grader, eval 1 | New corollary: a title is not a description |
| Undated work filed under the senior title | Grader, eval 1 | New corollary: timing is a claim too |
| Headline stated the target job as if held | Grader, eval 1 | Headline is now the current title or field; the target goes in `target.role` |
| "Probably for a Q1 journal" carried into the CV | Haiku, eval 2 | Academic reference now says an in-preparation paper names no journal and no tier |
| `[[ metric: ]]` used for non-numeric gaps; open items with no place in the body | Grader, several | Added `[[ confirm: ]]` and a rule that every open item has a placeholder in the body |
| A manager's illness mentioned in a bullet | Grader, eval 1 | Privacy rule 6 now covers other people's circumstances |
| Reply claimed contact details "never passed through this chat" when they had | Grader, eval 4 | Privacy rule 7: never claim more than happened |
| "About 6" written as "6"; two facts merged into "60 motor claim files" | Grader, round 2 | New corollary: an approximation stays an approximation |
| Contact line ran off the page in `compact` | Visual check | Contact items now wrap between items only |

Round 2 ran after the first 8 fixes. The last 2 rows were fixed after round 2 and have
not been through a further graded round.

Haiku's round 2 drop has two causes. In eval 2 it did not load the skill at all and
wrote a CV unaided, which lost 4 expectations; that run used the hand-written
description, before the optimizer's rewrite. In eval 1 it added "closing the store" to
someone who said they open it. Sonnet did neither. This supports the stage table in the
skill: bullet writing and verification should run on the most capable model available.

## What has not been tested

- The shipped description was measured for triggering, but the 16 output runs used the
  hand-written description. Triggering does not change what the skill does once loaded,
  so those results stand, with the exception that Haiku's eval 2 miss might not recur.
- No output eval covers a student, a career changer, a Malay-language resume or the
  two-column designs with real-length content. The designs were checked by eye on one
  fictional resume and one fictional academic CV.
- Every output eval was a single turn. The metrics gate, where the skill asks questions
  and waits, was exercised only through its fallback of writing placeholders.
- PDF output was tested with Chromium on Linux. The fallback paths (WeasyPrint, printing
  from a browser by hand) were not run.
- Applicant tracking systems were approximated with `pdftotext`. No real system was
  used.
- `pii_scan.py` patterns were tested on Malaysian and US formats only.

## Decisions left open

- Cover letters and tailoring to a specific job posting are still out of scope, as in
  the original. Tailoring is a common request and could become a fourth track.
- The two-column designs are marked as poor for applicant tracking systems and are kept
  for resumes read by a person. They can be removed if that risk is not wanted.

## Reproducing

```bash
# trigger probe and optimizer (Sonnet probes, Fable rewrites)
PROBE_SETTING_SOURCES=project PROBE_COMPETITORS=<dir of competitor skills> \
python3 scripts/run_loop_resilient.py --eval-set evals/resume-builder.json \
  --skill-path skills/resume-builder --model claude-sonnet-5-6 \
  --improve-model claude-fable-5-2 --runs-per-query 10 --num-workers 8 --timeout 240

# output evals (Sonnet and Haiku execute, Opus grades)
python3 scripts/run_output_evals.py --models claude-sonnet-5-6 claude-haiku-5-5 \
  --grader claude-opus-5-6
```

Raw output is in `results/resume-builder/`: `baseline-original`, `optimize`,
`crosscheck-haiku`, `optimize-haiku`, `final-sonnet-5-6`, `final-haiku-5-5` and
`output-evals/round-1` and `round-2`, each with transcripts, files produced and grading.
