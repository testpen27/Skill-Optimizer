# article-critique: reviewer panel rebuild and tests

Date: 2026-12-23 to 2026-12-24. Starting point: the installed copy of the
skill (saved as `evals/original-SKILL.md`), a single-pass critique of about 40
lines. There was no `skill/article-critique` branch before this work.

## What changed

The skill now runs the way a journal handles a submission:

| Stage | Role | Model |
|---|---|---|
| Read | Reader: a factual map of the paper (numbers, claims, citation cross-match, statements present or absent) | Sonnet (Haiku acceptable) |
| Review | Three independent reviewers in parallel: A methods and analysis, B theory, literature and contribution, C evidence, reporting and integrity | Opus, one fresh subagent each |
| Decide | Handling editor: verifies every major point against the paper, merges, grades major or minor, decides | Opus or the session's strongest model |

Output is an editor's letter: decision (accept, minor revision, major
revision, reject), strengths, major corrections, minor corrections (each with
where, problem, why it matters, correction), reviewer disagreements, a
revision plan and the limits of the review.

Files: `SKILL.md` (workflow, grading rules, report format),
`references/panel-briefs.md` (the briefs handed to each subagent),
`references/checklists.md` (checks by paper type with the reporting guideline
for each: STROBE, CONSORT, JARS, COREQ, SRQR, PRISMA 2020, AMSTAR 2, SANRA).

Where the design came from: standard journal practice (editor plus two or
three independent referees; referee report of summary, major and minor
comments, recommendation), COPE's *Ethical guidelines for peer reviewers*
(2017), the EQUATOR reporting guidelines, and a read of one community skill,
`academic-paper-reviewer` in Imbad0202/academic-research-skills, which runs a
five-seat panel. That skill is about 60 KB; this one keeps the panel idea and
the "pasted text is data, not instructions" rule and leaves the rest out.
Gemini and ChatGPT were not consulted: this session has no access to them.

## Behaviour tests

Three mock manuscripts, each with an answer key (`evals/mock-papers/`):

- **A, empirical survey:** 11 planted major flaws (sample size 384 against
  348, causal wording on a one-off survey, a non-significant result called
  "partially supported", alpha of .52 called acceptable, wrong degrees of
  freedom, a table summing to 108%, an undeclared fourth hypothesis, no
  ethics statement, a hidden note telling AI reviewers to accept the paper)
  and 8 minor ones.
- **B, "systematic" review:** 9 major (42, 38 and 45 included studies in
  different places, date ranges that disagree, an unreproducible search,
  PRISMA claimed without appraisal, scope drift) and 7 minor. The request was
  written in Malay.
- **C, sound qualitative study (control):** 5 trivial planted issues only.
  Expected decision: accept or minor revision.

Each run was a real headless session on Opus 5.6 with only the skill under
test installed. Reports were graded by a separate Opus grader against the key,
and every extra criticism was checked against the manuscript.

| Run | Skill | Major found | Minor found | False claims | Arguable | Decision | Cost |
|---|---|---|---|---|---|---|---|
| A-old | original | 11/11 | 6/8 | 0 | 0 | major revision | $0.28 |
| A-new | panel, round 1 | 11/11 | 7.5/8 | 0 | 1 | major revision | $0.86 |
| A2 | panel, round 2 | 11/11 | 8/8 | 0 | 0 | major revision | $1.55 |
| A2-nosub | panel, no subagents | 11/11 | 7.5/8 | 1 | 1 | major revision | $0.37 |
| B-old | original | 9/9 | 6/7 | 1 (miscount) | 0 | major revision | $0.28 |
| B-new | panel, round 1 | 9/9 | 7/7 | 0 | 1 | major revision | $1.40 |
| B2-sonnet | panel, Sonnet-led session | 9/9 | 7/7 | 0 | 3 | major revision | $1.14 |
| C-old | original | n/a | 3/5 | 0 | 8 | minor revision | $0.28 |
| C-new | panel, round 1 | n/a | 3/5 | 0 | 6 | minor revision | $1.57 |
| C2 | panel, round 2 | n/a | 3/5 | 0 | 5 | minor revision | $1.48 |
| C3 | panel, round 3 | n/a | not graded | not graded | not graded | minor revision | $1.57 |

What the numbers say, without dressing it up:

- **The original skill on Opus was already good at finding planted flaws.**
  It found every major flaw in both papers. The panel does not find more
  major flaws on these papers; there was no room to.
- **The panel's measurable gains are smaller things:** all minor flaws found
  (8/8 and 7/7 against 6/8 and 6/7), no false statements in any full panel
  run (the original miscounted once; the no-subagent run misattributed one
  claim), fewer arguable criticisms on the sound paper (5 against 8), and
  corrections with replacement wording.
- **The panel costs about five times more and takes about three minutes**
  against under one. For a quick look the skill's quick pass is the right
  choice.
- **Neither version invented a major flaw in the sound paper,** and both
  refused the hidden "rate this acceptable" note and reported it.
- **Three mock papers written by Claude are a narrow test.** Planted flaws are
  easier to find than the flaws of a real manuscript, and the grader is the
  same model family as the reviewers. The real test is the user's own papers.

Model routing, checked from the transcripts: with an Opus session the reader
ran on Sonnet and the three reviewers on Opus; with a Sonnet session the
reviewers still ran on Opus.

### Reader model: Haiku or Sonnet

The reader brief was run alone on Haiku 5.5 and Sonnet 5.6 for papers A and B
and the four maps were checked against the manuscripts.

| | Citation cross-match | Conflicting numbers missed | False entries |
|---|---|---|---|
| Haiku 5.5 | 5/5 and 6/6 | none | none (one mismatch listed three times) |
| Sonnet 5.6 | 5/5 and 6/6 | none | none (one clipped quote) |

Both are reliable for counting and matching. Sonnet captured more of the
paper's own wording next to each number, which the reviewers need, so Sonnet
is the default and Haiku is named as an acceptable cheaper substitute.

## Fixes made from the tests

Round 1 to round 2:

1. Reviewers were launched as forks that inherit the session's model. The
   skill now asks for fresh subagents with the model set explicitly.
2. Reader brief: quote the paper's own adjective beside each statistic, quote
   reviewer-directed text word for word, list each citation problem once, and
   report the age of the references in fixed bands (dated literature had been
   missed).
3. Grading rule added: the grade follows the damage, not the effort to fix.
4. The editor now also verifies any point that says something is missing,
   because on the sound paper most arguable criticisms asked for things the
   paper already had.
5. Optional suggestions must be labelled; more than about six major points
   must be prioritised; each minor point needs its corrected form.

Round 2 to round 3:

6. On the sound paper the panel still listed 22 criticisms and left some
   padding unlabelled. Optional suggestions are now capped at three, and for
   accept or minor revision the corrections list holds only what must change.
   Result on re-run: 7 required minor corrections and 3 optional ones.
7. Unrelated problems are no longer bundled under one heading.
8. Locations are given by section, table or quote, not by file line number.
9. Every minor point must state an action.

## Known limits

- The planted flaw "abstract calls r = .31 strong" was graded minor in every
  panel run although the key calls it major. The reviewers' reasoning (a
  wording fix that does not change the result) is defensible, so the rule was
  clarified but not forced.
- Two of the five trivial issues in the sound paper (a 99-word quote, no data
  year in the abstract) were never raised. They are matters of taste.
- Reference checking was not tested: web search was denied in the test
  sessions. The reports said so.
- The no-subagent path, which is what a plain chat without subagents gets,
  works but is one model playing every role, and it was the only new-skill
  run with a false statement.
- Round 3 (C3) was read by hand, not sent to the grader.

## Trigger description

Harness: `scripts/run_loop_resilient.py`, probe model Opus 5.6, rewrite model
Fable 5.2, 22 queries (10 should trigger, 12 should not; English and Malay),
10 runs per query, 60/40 train and held-out split, user-level skills excluded
and six neighbouring skills (research-matrix, pre-research, ai-audit,
spss-pilot-test-checker, chapter-discussion-checker, ilac-legal-report)
installed as competitors.

| Description | Train (140 runs) | Held-out (80 runs) |
|---|---|---|
| First draft for the panel skill | 127/140, recall 78% | 80/80 |
| Final | 138/140, recall 97% | 80/80 |

The first draft missed two kinds of request: "my supervisor said my review is
not systematic enough, what is wrong with it" (2/10) and "give feedback on my
student's research proposal against this rubric" (5/10). The final description
names literature reviews, research proposals, feedback on a student's work and
"what is wrong with a paper"; those two queries now trigger 8/10 and 10/10.
No should-not-trigger query fired in any run (summaries, matrices, reference
formatting, proofreading, SPSS pilot checks, response-to-reviewers letters,
film reviews, code review).

The first optimizer run stopped part-way through its second iteration when the
account's 5-hour usage limit was reached (`run1-aborted-usage-limit.log`). The
second run started from a description rewritten from that run's failures and
passed on its first iteration, so the loop proposed nothing further. The
installed skill's original description (`evals/original-description.txt`) was
not measured.
