# Evaluation: `g-app-script`, December 2026

This round did three things: brought the skill up to date with what Google
has changed in Apps Script, tested whether that new content changes the
answers, and re-ran the description optimizer on a new, larger eval set.
The earlier round is in `g-app-script-evaluation.md`.

## Result

| Test | Before this round | After |
|---|---|---|
| Trigger, new 36-query set (6 runs each) | 35/36 queries pass, 210/216 runs correct | **36/36 queries pass, 215/216 runs correct** |
| Trigger, old 20-query set (6 runs each) | 18/20 queries pass, 106/120 runs correct | **19/20 queries pass, 112/120 runs correct** |
| False triggers, both sets (28 should-not queries, 168 runs) | 0 | 1 run |
| Content: questions about Google's recent changes (4 questions, 2 runs each) | 9/16 checks pass without the skill | **15/16 with the updated skill** |

The adopted description was also run on all 56 queries with a second model,
`claude-fable-5-2`, at 3 runs each: 56/56 queries pass, 168/168 runs correct.

The description changed. The new one is in `skills/g-app-script/SKILL.md`,
and the old one is kept in `evals/g-app-script-description-before-2026-12.txt`.

## 1. What Google changed, and what went into the skill

Source: Google's Apps Script release notes, read in full on 24 December
2026. Google's documentation site could not be reached directly from the
session, so the details beyond the release notes (quota figures, the
`getSheetById` return type, the granular-consent rollout dates, Sheets
tables) were confirmed through web search results pointing at Google's own
pages, not by reading those pages. They are marked below.

New file `skills/g-app-script/references/platform-updates.md` lists every
change that touches a Sheets script, with a dated timeline. The ones that
change how a script is written were also added to `SKILL.md`:

| Change | Date | Where it went |
|---|---|---|
| `Spreadsheet.getSheetById(id)` | Dec 2024 | "Track Tabs by Stable ID" rule, and the mock harness |
| Granular OAuth consent: a user can grant only some permissions. `ScriptApp.requireScopes`, `requireAllScopes`, `getAuthorizationInfo(authMode, scopes)`, `AuthorizationInfo.getAuthorizedScopes()` | Jan 2025, rolling out since | New rule "A User Can Grant Only Some Permissions", error table, deployment checklist |
| Rhino runtime stopped executing | 31 Jan 2026 | V8 section, error table |
| Admin allowlist can block `UrlFetchApp` | Aug 2024 | Error table, reference |
| Trigger failure emails come from `noreply-apps-scripts-notifications@google.com` | Sep 2023 | Debugging section |
| Gemini side panel in the script editor | GA Nov 2026 | Debugging section, reference |
| Sheets tables have no `SpreadsheetApp` methods; use the advanced Sheets service | (search-confirmed) | Error table, reference with example |
| Vertex AI advanced service, data regions, core-service status, Looker Connected Sheets, `cancelDataRefresh()`, image `getUrl()` deprecation, Contacts shutdown, 200-version limit, Drive API v3, project history | 2023 to 2026 | Reference only |

One correction to existing content: the quota table listed a "Time-driven
trigger runtime: 30 min" row. Google's quotas page gives 6 minutes per
execution for scripts and has no such row (search-confirmed), so the row
was removed, and custom function runtime (30 seconds) and the per-script
simultaneous-execution limit (1,000) were added.

Not verified this round: `references/event-objects.md` says `e.authMode`
is `NONE` for simple triggers. That may be `LIMITED` for `onEdit`. It was
left alone because the page that settles it could not be read.

## 2. Content test: does the new material change the answers?

Four questions that depend on Google's recent changes, each answered twice
with the updated skill installed and twice with no skill, on
`claude-sonnet-5`. Each answer was checked by pattern for two things it
should contain. Answers and grading are in
`results/g-app-script/content-test-2026-12-24/`.

| Question | Check | With skill | No skill |
|---|---|---|---|
| State keyed by tab name breaks on rename | Keys by `getSheetId()` | 2/2 | 2/2 |
| | Looks the tab up with `getSheetById()` | 1/2 | 0/2 |
| Users untick the email permission | Uses `requireScopes` or the scope-checking methods | 2/2 | 0/2 |
| | Names the mail scope | 2/2 | 2/2 |
| 2018 macro stopped this year, nobody edited it | Names the Rhino shutdown | 2/2 | 1/2 |
| | Points at `runtimeVersion` in `appsscript.json` | 2/2 | 1/2 |
| Create a Sheets table from a script | Uses `Sheets.Spreadsheets.batchUpdate` | 2/2 | 2/2 |
| | Sends an `addTable` request | 2/2 | 2/2 |
| **Total** | | **15/16** | **9/16** |

The skill was invoked in all 8 with-skill runs. The clearest gain is the
partial-permission question: without the skill, neither answer used the
methods Google added for it. The tables question shows no difference; the
model already knew that route. This is a small test (two runs per cell,
pattern checks, not a human read of each answer), so treat it as a sign
the content is reaching the answers, not as a measured effect size.

## 3. Trigger optimization

### Setup

- New eval set `evals/g-app-script-v2.json`: 36 queries, none reused from
  the old set. 18 should trigger (building, debugging and explaining
  Sheets scripts, including the new topics, a custom function, a Malay
  request, and a sheet that doesn't exist yet). 18 should not (Gmail,
  Drive, Docs, Slides, Calendar, Forms and Chat scripts; formulas;
  conditional formatting; sharing; Excel VBA and Office Scripts; Python
  with gspread; xlsx files; Zapier; Looker Studio; unrelated code).
- `scripts/run_loop_resilient.py`, probe on `claude-sonnet-5`, rewrite on
  `claude-fable-5-2` through `--improve-model` (its first end-to-end use).
  6 runs per query, holdout 0.4 (22 train, 14 test), up to 4 iterations.
- `PROBE_SETTING_SOURCES=project`, because an older copy of this skill is
  installed on the account and would have taken the triggers.
- `PROBE_COMPETITORS` set to a folder holding the account's `xlsx`,
  `google-workspace`, `docx` and `pdf` skills, so each run had realistic
  neighbours to pick instead. The September run had no competitors, so
  its numbers are not comparable with these.
- Control first: one obvious should-trigger query fired, one obvious
  should-not query didn't.

### Optimizer run (`results/g-app-script/2026-12-24_022942/`)

| Iteration | Description | Train (22 queries) | Test (14 queries, held out) |
|---|---|---|---|
| 1 | Current | 21/22 pass, 126/132 runs | 14/14 pass, 84/84 runs |
| 2 | Rewrite | 22/22 pass, 132/132 runs | 14/14 pass, 83/84 runs |

The loop stopped at iteration 2 because every train query passed. On the
current description the one failing query was "my time trigger ... is set
for 6am but ... it ran at 6:41 ... is my script wrong or is that normal"
(2/6): a question about behaviour with no code to write, which the model
answered from memory. The rewrite added an explicit "explain" case and
took it to 6/6. It also lifted the tab-rename query from 4/6 to 6/6. Its
one miss on the test set was a single false trigger (1 run in 6) on
"create a google form with 10 questions ...", still a pass at the 0.5
threshold.

The loop's own `best_description` is the *current* one. It ranks by
held-out queries passed, both scored 14/14, and a tie keeps the earlier
iteration. That is a tie, not a verdict, so it was broken with a second,
independent test.

### Tie-break on the old 20-query set (`results/g-app-script/regression-2026-12-24/`)

Neither description was tuned on this set during this round.

| Description | Queries pass | Runs correct | Fails |
|---|---|---|---|
| Current | 18/20 | 106/120 | Dropdown from another tab 0/6; write it without the sheet 0/6 |
| Rewrite | 19/20 | 112/120 | Dropdown from another tab 1/6 |

The rewrite is equal or better on every should-trigger query in both
sets, and it is the one adopted.

Two things this table shows beyond the choice:

- The "sight-unseen" clause hand-added in September did not work. The
  query it was written for scored 0/6 with that clause in place. It had
  never been re-tested. The rewrite, which says the same thing in fewer
  words inside the BUILD case, gets 3/6.
- "I want a dropdown in column C that only allows values from another
  tab, and it should stay in sync" fails under both. Sheets does this
  natively with a "dropdown from a range" rule, no script needed, so a
  model that answers it directly is not wrong. The dependent-dropdown
  query in the new set, which does need a script, passes 6/6.

### Why this rewrite is trusted when September's was not

In September the rewrite won on train (14/14) and collapsed on the six
held-out queries (4/6). Here the rewrite holds on 14 held-out queries
and on a second set of 20 it never saw. The held-out sets are also
larger, which was the September report's own recommendation.

### Second-model check (`results/g-app-script/regression-2026-12-24/all-56_rewrite_second-model.json`)

The adopted description on both sets together (56 queries), probed with
`claude-fable-5-2` at 3 runs per query, same isolation and competitors:

| Queries pass | Should-trigger runs that fired | Should-not runs that fired |
|---|---|---|
| 56/56 | 84/84 | 0/84 |

Both queries that are weak on `claude-sonnet-5` (the dropdown and the
write-it-without-the-sheet request) fired 3/3 here. Three runs per query
is a light check, enough to show the description is not tuned to one
model, not enough to rank borderline queries.

## What is still open

- The dropdown query above. Left alone on purpose; see the reasoning.
- One false trigger in 168 should-not runs (the Google Form query, 1 of
  6). Worth watching if Forms-only requests start reaching this skill.
- Facts marked search-confirmed should be re-read on Google's pages when
  the documentation site is reachable.
- `e.authMode` for simple triggers in `references/event-objects.md`.

## Harness notes

- A description containing `: ` (as in `BUILD: automate ...`) must not be
  written as a plain one-line YAML value. Quoting it works for YAML, but
  skill-creator's `parse_skill_md` then keeps the backslash escapes, so
  the optimizer would test a slightly different string from the one
  Claude loads. Writing it as a `>-` block scalar on one indented line
  makes both parsers return the same text; this was checked.
- The first attempt at the second-model check stopped with
  `ProbeAbort: ... You've hit your 5-hour limit`. The probe aborted the
  pass instead of recording zeros, as designed. It was rerun after the
  limit reset.
- One full pass over 36 queries at 6 runs with 8 workers took about 15
  minutes.
