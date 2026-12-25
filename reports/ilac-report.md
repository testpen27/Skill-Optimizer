# ilac-report

The owner's COM741 Media Law skill, on this branch as `ilac-report`.

**Current state (25 December 2026).** The skill on this branch is the
owner's December version, imported from the copy installed in their account
(section 8). Sections 1 to 7 describe the earlier October round: the
owner's first `ilac-legal-report`, renamed, revised from research,
behaviour-tested and put through the description optimizer. That October
skill and its two reference files are in git history at `9c46080`.

Original files of the October round: `evals/original-SKILL.md`,
`evals/original-plugin.json`.

## 1. Research: how ILAC is done in academic work

Sources: Southern Cross University's IRAC/ILAC quick guide; RMIT Learning
Lab, "Writing case notes"; York St John's case note fact sheet; Columbia Law's
IRAC/CRAC/CREAC handout; University of London exam FAQs; Thilakarathna and
Mathotaarachchi (2025) on doctrinal legal research.

What changed the skill:

- ILAC is IRAC with "Law" for "Rule"; same method.
- Weak answers fail on a thin Application, not on the Law. Application should
  be the heaviest part, and should reason from precedent ("Similar to... /
  Unlike...") as well as from the statute.
- One ILAC per discrete issue; sub-issues under subheadings; several parties
  each get their own Law, Application and short conclusion.
- Issue spotting: list the parties and acts, then ask which fact has not been
  used.
- Case notes: the ratio is a rule, not the order ("appeal dismissed" is not a
  ratio); test obiter by asking whether the case would have been decided the
  same way without the passage; read the judgment, not the headnote; check
  how later cases treated it.
- ILAC is doctrinal ("law in the books"). The literature pairs it with
  socio-legal analysis ("law in action"), which is the role the skill's
  Discussion already played; the report now says so.
- The brief, rubric and word count govern.

Status checks of the Malaysian laws the skill cites (CMA amendment in force
11 Feb 2025 with "grossly offensive"; Online Safety Act 2025 in force 1 Jan
2026; Malaysian Media Council Act 2025 in force 14 Jun 2025; the Federal
Court's 6 Feb 2026 *Heidy Quah* ruling upholding s. 233(1)(a)) went into
`references/malaysia-law-status.md`, dated, with the instruction to confirm
anything after that date.

## 2. Changes to the skill

- **Name:** `ilac-legal-report` became `ilac-report` (frontmatter, folder,
  package).
- **SKILL.md body:** ILAC framed as doctrinal with the Discussion as law in
  action; Step 0 (the brief overrides the defaults; set a word budget; a word
  limit is a ceiling on everything but references); issue-spotting check;
  read the judgment and its later treatment; Application weighted heaviest,
  with precedent analogy; ratio/obiter tests; s. 233 example updated to
  "grossly offensive"; checklist items for Law/Application balance and word
  count. Structure, modes, Discussion method and style rules are the owner's,
  unchanged.
- **`references/malaysia-law-status.md`:** dated status snapshot with sources.
- **`references/model-routing.md`:** which model runs each step (below).

## 3. Model routing

| Step | Model |
|---|---|
| Brief, mode, delivery | Session |
| Issue spotting | Helper, Opus |
| Status of each law cited | Helpers, Haiku, one per law (conflicts to Sonnet) |
| Reading the judgment / incident sources | Helper, Sonnet |
| Comparator jurisdictions | Helpers, Sonnet, one per country |
| Drafting ILAC blocks and Discussion | Helper, Opus |
| Citation check | Helpers, Haiku, ~10 citations each |
| APA 7 formatting | Helper, Haiku |
| Final checklist review | Helper, Sonnet |

Session on Sonnet is enough. The owner can override any step; Claude only
proposes moving a step to a stronger model, and asks first. On claude.ai on
the web there are no helpers, so every step runs on the chat model. The
routing itself was not exercised in testing (the test runs were told to do
every step themselves, to keep the comparison with the original fair).

## 4. Behaviour test (skill-creator)

Three tasks (`evals/evals.json`), each run once with the revised skill and
once with the original, by independent Sonnet subagents with web access:
a case report on *PP v Azmi Sharom* [2015] 6 MLJ 751 (FC); an incident report
on Fahmi Reza's s. 233 prosecution; a lecturer's TikTok/religion scenario with
a 1,500-word cap and a one-theory rule. Grading: `results/behavior-comparison/
grade.py` (mechanical checks) plus a blind grader that saw the reports as A/B
without knowing which skill wrote which (`iteration-1/blind-grader-verdicts.json`).
Viewer: `results/behavior-comparison/review-iteration-1.html`.

### Iteration 1

| Task | Original | Revised | Blind grader preferred |
|---|---|---|---|
| Case report, Azmi Sharom | 17/18 | 17/18 | Revised |
| Incident report, Fahmi Reza | 17/19 | 18/19 | Revised (close) |
| TikTok scenario | 18/20 | 17/20 | Revised |
| Total | 52/57 (91%) | 52/57 (91%) | |

Time and tokens per report: original 220 s / 130k, revised 263 s / 155k.

The checks did not separate the versions; the blind reading did. The grader
preferred the revised reports for reading the judgment itself (paragraph
cites) and stating the ratio as a rule apart from the order (task 1), for a
"comparison with decided cases" passage and a clear answer on how a similar
caricature would fare today (task 2), and for spotting the s. 298A threshold
problem (*Mamat Daud*, *Alvivi*) that the original missed (task 3). The
original's one clear win was a better-fitting single theory in task 3.

Where the revised skill lost marks: its Discussion was 26-30% of the body in
all three runs (target 35-40%), and the scenario ran 1,543 words against a
1,500 cap. Fix: a word budget set before drafting, the cap counted on
everything but references, and checklist items to count Law against
Application and the total.

A grader bug found on the way: the first pass only recognised Law and
Application as headings, but every report used bold run-in labels, so it
failed all six on structure. Fixed before the scores above.

### Iteration 2 (revised skill with the word-budget fix)

The three tasks were rerun with the revised skill after the word-budget
change (mechanical checks only; no blind grading this round). Viewer:
`results/behavior-comparison/review-iteration-2.html`.

| Task | Iteration 1 (mechanical) | Iteration 2 (mechanical) |
|---|---|---|
| Case report, Azmi Sharom | 9/10 (Discussion 26%) | 9/10 (Discussion 29%, body ~2,020 words) |
| Incident report, Fahmi Reza | 10/11 (Discussion 26%) | 9/11 (Discussion 25%; ~3,300 words; no heading named "current status", though section 3 gives the position as checked) |
| TikTok scenario | 8/11 (1,543 words; Law longer than Application) | 11/11 (~1,420 words; Application longer than Law in every block; Discussion 35%) |
| Total | 27/32 | 29/32 |

The word limit and the Law/Application balance are fixed. The Discussion
share is still under target in the two longer reports: the case-report run
said it held the Discussion at about 600 words to keep the 2,000 total, i.e.
it cut the Discussion rather than the ILAC blocks. SKILL.md now says to cut
Law and background first, not the Discussion.

### Iteration 3 (case report only, after the cut-order sentence)

The case-report task was rerun once more with the current skill
(`results/behavior-comparison/iteration-3/`). 10/10 on the mechanical checks:
1,952 words excluding references, Discussion 35% (about 700 words, up from
26% and 29%), Application longer than Law in all three blocks (153/75,
130/58, 182/77 words). This run also read the full judgment text (a CLJ copy)
and quoted the court directly. One point a marker might query: it calls the
departure from *Sivarasa* "arguably obiter", reasoning that the case would
have ended the same way had *Sivarasa* stood; that is a defensible reading
but contestable, and the report flags it as such. The incident-report task,
where the Discussion was also short, was not rerun. The incident report had no length set by the user and ran well over
the 2,200-word default.

Notable in the reruns: all three found and used the Federal Court's 2026
*Heidy Quah* ruling from the updated status file, and the case report now
names a ratio as a rule, distinguishes *Nordin Salleh*, and traces later
treatment (*Mat Shuhaimi*).

## 5. Trigger accuracy (description optimizer)

Harness: `scripts/run_loop_resilient.py` with the corrected probe, real
`claude -p` turns on Sonnet 5.5 (the model the session is advised to run on),
rewrites on Opus 5.5, user-level skills excluded (`PROBE_SETTING_SOURCES=project`;
the account syncs an older copy of this skill), and nine synced skills copied
in as competitors (`deep-research`, `docx`, `pdf`, `pptx`, `xlsx`, `learn`,
`docs`, `firecrawl`, `pre-research`). Control first: an obviously matching
description fired 2/2 on a clear positive and 0/2 on a clear negative.

**Eval set** (`evals/trigger-eval.json`): 22 queries, 10 positive (case
reports, incident reports, a lecturer's scenario, a comparative report) and
12 near-miss negatives (legal advice to a worried friend, a literature
review, a news summary, a letter of demand, IRAC-vs-CREAC explainer, fixing
references only, a Hallin & Mancini essay, slides from a finished report, a
contract-law problem question, an Excel timeline, a news article on a
judgment, a status question). 3 runs per query (lowered from 5 after two
runs were cut off by the account's usage limit).

| Description | Train (14) | Held-out (8) |
|---|---|---|
| Original (kept) | 14/14 (42/42 runs) | 8/8 (24/24 runs) |

Every run was correct, so the optimizer stopped after one iteration and
proposed no change (`results/description-optimization/2026-10-23_181429/`).

**Fresh hard hold-out** (`evals/trigger-holdout.json`, 12 queries never seen by
the optimizer, 3 runs each, `results/holdout-original.json`): positives that
avoid "ILAC" and the course code (a case comment on *Heidy Quah*; "identify
each legal issue, state the law, apply it"; a request in Malay; a deepfake
tutorial hypothetical) and near-misses (an IRAC brief for a tort case, a
policy brief on s. 233, an NGO summary, a ratio/obiter explainer, an exam
timetable, translating a finished report). 12/12, every run unanimous.

The description stays as the owner wrote it. Its precision comes from naming
the deliverable (a case or incident report in ILAC with a comparative
Discussion) and the domain (media law); a "pushier" rewrite would risk
pulling in the IRAC-for-tort and policy-brief near-misses, which it
currently rejects. The probe sees only name and description, so the rename
was in place for both trigger runs.

## 6. Limits

- One run per task per version: this shows differences exist, not how often.
- Trigger runs used 3 runs per query, below the README's 10; with every run
  unanimous the margin is wide, but borderline wording was not stress-tested.
- Several test runs could not open the judgments (WebFetch DNS failures,
  Firecrawl rate limits) and worked from law reports or summaries; the blind
  grader noticed the difference this made.
- The Heidy Quah reasoning in the status file comes from law-firm summaries;
  the file says to read the judgment before relying on it.
- The model routing has not been exercised.
- Scope: ILAC tasks outside media law (e.g. a contract-law tutorial problem)
  are treated as out of scope in the trigger eval set. If the owner wants the
  skill for any ILAC assignment, the description and the negatives change.

## 7. Packaging

`dist/ilac-report.skill` (SKILL.md and both reference files), built with
skill-creator's `package_skill.py`. The owner's upload also carried a
`.claude-plugin/plugin.json` naming `ilac-legal-report`
(`evals/original-plugin.json`); if the skill is distributed as a plugin, that
name needs changing to `ilac-report` too. The account still syncs the old
`ilac-legal-report`; installing the new one alongside it would put two
competing skills in front of Claude, so remove the old one when installing.

## 8. December version (25 December 2026)

### 8.1 What is on the branch now

The copy of the skill installed in the owner's account (still named
`ilac-legal-report`) had moved on from the branch. It is about twice as
long and laid out differently: numbered sections 1.0 to 6.0 instead of one
ILAC block per issue, the Application doubling as the discussion, the
Conclusion as a verdict on the case, paragraph pinpoints on every statement
about a judgment, a verification log, and a Word file built and checked by
two scripts carried in the skill. The owner confirmed it is the current
version. It was imported unchanged except for the frontmatter name
(`ilac-report`, as the owner asked in October). It has no reference files,
so the October `references/` folder (law-status snapshot, model routing)
left the skill with it.

### 8.2 Does the skill follow the ILAC scheme? On paper

Checked against the academic sources in section 1.

| Part | What the sources ask | December skill |
|---|---|---|
| Issue | A precise legal question, not a topic | Yes. Each issue is a question formulated in the case and tied to the court's questions, with a weak and a strong example. |
| Law | The rules that answer it, broken into elements, from the highest source down | Yes. Constitution, statute, case law, foreign sources; elements; terms explained; status of each statute; the law as it stood at the decision. |
| Application | The heaviest part; law applied to fact element by element; both sides; reasoning from precedent | Yes, and beyond. About half the body. Court's reasoning first, then evaluation: fit to facts, gaps, relatable cases as analogous or distinguishable, both sides at full strength, procedure. |
| Conclusion | A direct answer to each issue; nothing new | Partly. It answers each issue, then adds a graded verdict on the court and may introduce earlier Malaysian cases the court should have used. |

Three departures from the textbook form, all deliberate in the skill:

1. **The Conclusion argues.** Textbook ILAC keeps evaluation in the
   Application and lets the Conclusion only answer. Here the verdict, and
   new authorities in support of it, sit in the Conclusion. A marker who
   applies the textbook rule ("no new material in the conclusion") could
   mark this down. The fix that keeps the owner's design is to introduce
   those earlier cases in 4.0 Law or 5.3 Evaluation and only rely on them
   in the Conclusion.
2. **One I, one L, one A, one C for the whole report**, not a block per
   issue. That matches how case notes are usually laid out, and the skill
   keeps the block-per-issue form as an alternative. Inside each section
   the skill still works issue by issue.
3. **Theory, comparison and newsroom lessons sit inside the Application**
   (5.4 Implications) instead of in a separate Discussion.

What the October version had and this one does not: a brief-first step
with a word budget and cut order, the tests for telling ratio from obiter,
the issue-spotting check, the rule that each party gets its own law and
application, the dated law-status snapshot, and the model routing.

### 8.3 Does the output follow it? Three test runs

One run per task, Sonnet helpers told to read the skill and follow it,
output saved as the skill prescribes (working copy `draft.md`, Word file,
run log). Tasks in `evals/evals.json`; outputs, grading and timing under
`results/behavior-comparison/iteration-4/`. Graded by
`results/behavior-comparison/grade_december.py` (mechanical checks on the
draft, plus an independent re-run of the skill's own `check_format.py` on
the Word file) and by reading each report (`judgements.json`).

| Task | Checks passed | Body words | Application share | Pinpoints | Word file |
|---|---|---|---|---|---|
| Case analysis, *PP v Azmi Sharom*, "about 3,000 words" | 27/30 | 3,261 | 50% | 77 | passes |
| Incident report, Fahmi Reza and s. 233, no length given | 29/30 | 4,275 | 54% | 25 | passes |
| Tutorial scenario, 1,500 words maximum, one theory only | 28/29 | 1,488 | 42% | 17 | passes |

All three reports had: every issue as a question; a Law section starting
from Art. 10 with statute status; the Application in paragraphs at 42 to
54% of the body, with relatable cases compared and a theory applied with
its limits; a Conclusion that answers each issue and gives a graded
verdict naming Malaysian authorities; the verification log in the working
notes; plain case names in the reference list; a correctly named Word file
that passes the format check; tables numbered, titled and referred to.

The five failed checks:

- **Case analysis: no obiter identified.** The ratio is stated; obiter
  dicta are not mentioned.
- **Case analysis: two cases first appear in the Conclusion** (*Lee Kwan
  Woh*, *Hilman*). The skill allows this; it is departure 1 above showing
  up in the output.
- **Case analysis and incident report: sources beyond the main judgment
  were not checked.** The scraping tool ran out of credits, so later cases,
  statute text and scholarship came from search summaries. Both runs
  listed these under "Still to verify"; the case analysis did not mark them
  in the report text. No Fahmi Reza judgment was read, so that report's
  account of the courts' reasoning has no pinpoints and its verdict is
  labelled provisional. This is a limit of the test environment more than
  of the skill.
- **Scenario: one comparator jurisdiction, not two or three.** The run
  dropped the comparison to stay under 1,500 words. The skill gives no cut
  order for a tight limit, so the choice was the run's own.

The scenario followed the brief's two rules (1,488 words; social
responsibility theory only) and analysed the influencer and TikTok
separately, although the December skill no longer has the "brief first"
step.

### 8.4 Problems in the skill that the runs exposed

- **`check_format.py` false positive.** A webpage reference with no comma
  before its title, whose title is a case name (for example
  `Columbia Global Freedom of Expression. (n.d.). *Kedar Nath Singh v.
  State of Bihar*.`), is flagged as an italic case name. Reproduced. The
  run "fixed" it by removing the italics, which makes the reference wrong.
- **`build_report.py`** keeps a table title with its table only when no
  blank line separates them, and has no option to keep a table on one
  page. Two runs added a post-processing step.
- **The verdict scale assumes a judgment.** For an incident or a
  hypothetical there is no decision to agree with; the runs wrote
  "provisional: partly agree".
- **"Issues from the court's leave questions or grounds"** does not cover
  a reference of constitutional questions (*Azmi Sharom* reached the
  Federal Court that way) or an incident.
- **An incident that reached the courts** has no rule: incident layout or
  case layout? The Fahmi Reza run mixed them and said so.
- **Conclusion point 3 asks for a full citation**; Step 5 asks for the
  italic short name in the text. The runs chose differently.
- **The model report** (`claude/ILAC_Mkini_v_Raub_full_draft.md`) lives in
  the owner's COM741 project. Outside that project the skill's first
  instruction cannot be followed, and the skill does not say what to do
  then.
- **Size.** `SKILL.md` is 559 lines and about 5,000 words, 295 lines of it
  the two scripts. skill-creator's guidance is under 500 lines with scripts
  shipped as files, so they are run instead of retyped each time.

None of these were changed. The round was a check, not a revision.

### 8.5 Trigger accuracy

Same harness as section 5, with three differences: probes on Sonnet 5.6,
rewrites on Fable 5.2, and 10 runs per query (the README's recommendation)
instead of 3. Competitors: `article-critique`,
`chapter-discussion-checker`, `research-matrix`, `pre-research`,
`ai-audit`, `docx`, `pdf`, `pptx`, `xlsx`, `deep-research`, `learn`,
`docs`. User-level skills excluded, so the installed `ilac-legal-report`
could not take the triggers. Control: 2/2 on a clear positive, 0/2 on a
clear negative.

**Eval set** (`evals/trigger-eval.json`, now 24 queries, 12 and 12). Two
queries added for the December scope: revising an existing ILAC draft into
"rev3 as the word file" (should trigger) and formatting a non-ILAC essay as
an APA 7 Word file (should not). One label changed before any run: "fix the
APA 7 reference list and in-text citations of my ILAC report" moved from
should-not to should-trigger, because the December skill is now the only
place the lecturer-confirmed citation rule lives.

| Description | Train (16 queries) | Held-out (8 queries) |
|---|---|---|
| Owner's December description | 15/16 (147/160 runs) | 8/8 (80/80 runs) |
| Optimizer's rewrite | 16/16 (160/160 runs) | 8/8 (80/80 runs) |

The owner's description never fired on the fix-my-citations request (0/10)
and fired 7/10 on an "IRAC-style breakdown" of the Malaysiakini contempt
case. Every other query was unanimous. With the old label on the citations
query it would have scored 24/24. Run output:
`results/description-optimization/2026-12-25_032704/`.

The rewrite (946 characters):

> Use this skill for any work on a media law ILAC or IRAC case analysis,
> case report or legal report for COM741 (Media Law & Regulations), at
> every stage of the report's life. That covers writing a new analysis of a
> court judgment, a media incident or a lecturer's hypothetical scenario,
> and comparing how jurisdictions treat a media law issue. It equally
> covers a report that already exists, even when the content must stay
> untouched: revising a draft after lecturer feedback, adding or checking
> pinpoints, verifying quotations and authorities, fixing APA 7 legal
> citations and the reference list, or rebuilding the single-spaced Word
> file. The skill holds the course's own citation and format rules, which
> differ from generic APA, so consult it whenever an ILAC report is being
> fixed or formatted. Do not use it for other document types (essays,
> literature reviews, slides, legal letters), quick questions about the
> law, or personal legal advice.

**Hard hold-out** (`evals/trigger-holdout.json`, 12 queries the optimizer
never saw, 10 runs each):

| Description | Queries | Runs | File |
|---|---|---|---|
| Owner's December description | 12/12 | 118/120 | `results/holdout-december-description.json` |
| Optimizer's rewrite | 11/12 | 109/120 | `results/holdout-optimizer-rewrite.json` |

The rewrite fired 10/10 on "translate my finished COM741 ILAC report into
Bahasa Melayu", which should not trigger. Its "any work ... at every stage
of the report's life" wording buys the citations query at the cost of
pulling in anything done to a finished report. The owner's description
missed nothing here; its only soft spot was a case report requested for a
"communication law class" with no ILAC wording (8/10).

So the owner's description is the better of the two and stays in the
skill. The open question is the citations request: whether "fix the
references of my finished ILAC report" should load this skill is the
owner's call.

### 8.6 Limits of this round

- One run per task, on Sonnet helpers. The owner's own sessions may run a
  stronger model.
- The helpers had no Lexis files, no COM741 project and not the model
  report, and the scraping tool's credits ran out mid-run, so source
  checking was thinner than in the owner's real use.
- The mechanical grader was written after the first run came back, and
  four of its checks were corrected after they failed reports that plainly
  met them (a question followed by "(Question ii)", "brought into force",
  "the fit is incomplete", "On the second,"). The checks are heuristics; the
  per-check evidence is in each `grading.json`.
- No baseline was run this round, so the numbers say what the skill's
  output looks like, not how much the skill adds.
- The legal content of the three reports was not verified.

### 8.7 Packaging

`dist/ilac-report.skill` holds the December `SKILL.md` only. The account
still syncs `ilac-legal-report`; upload the new package and remove the old
skill, or the two will compete.
