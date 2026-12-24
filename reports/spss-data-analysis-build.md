# spss-data-analysis: build and evaluation notes

Built 2026-12-23/24 from the installed `spss-pilot-test-checker` skill (its
description is kept in `evals/original-description.txt`). The user asked for a
full SPSS data analysis and table maker for academic work, not a pilot checker.
Pilot testing is now one use of the skill (`references/pilot-and-validity.md`).

## What the skill does

1. Reads SPSS data (`.sav`, `.zsav`, `.por`, also `.csv`, `.xlsx`, `.dta`) or
   SPSS output (pasted, exported, `.spv`).
2. Screens the data (`analyze.py screen`) without changing it.
3. Maps each research objective, question or hypothesis to an analysis and
   shows the plan.
4. Asks the user to confirm with a Yes / No / Other choice card. Nothing runs
   before that.
5. Runs the confirmed plan (`analyze.py run`): 18 procedures.
6. Builds APA 7 tables and a results report (`build_report.py`) as Word,
   Excel, Markdown or HTML; Google Docs and other cloud documents through the
   `.docx` or a document connector.
7. Audits the report against the plan and the raw results.

Each phase names a helper and a model tier (Haiku, Sonnet or Opus) in
`references/phases-and-helpers.md`, as the user asked mid-build.

## Decisions made without the user (to confirm)

- **Name.** The skill is `spss-data-analysis`, not `spss-pilot-test-checker`.
  The old skill should be removed from the account once this one is uploaded,
  or the two will compete for the same requests.
- **Helper models.** Reader and table builder on Haiku; screener, runner and
  writer on Sonnet; planner and auditor on Opus.
- **Defaults.** APA 7, Times New Roman 12, A4. Construct score = mean of
  items with at least half answered. Mean levels in three equal bands
  (1.00-2.33, 2.34-3.67, 3.68-5.00 on a 1-5 scale). All can be overridden.
- **Scope.** SEM, CFA, multilevel models and PROCESS models beyond simple
  mediation and moderation are out of scope and the skill says so.

## Sources

- Existing skills looked at for coverage: K-Dense `statistical-analysis`,
  `jessepwj/ChatSPSS`, `nurlan135/stats-skill-for-ai-agents`. Nothing was
  copied from them.
- Table and reporting rules follow the APA Publication Manual, 7th edition.
  Cut-offs cite Cohen (1988), Tabachnick and Fidell, George and Mallery, Hair
  et al. and Kaiser, and are presented as conventions.

## Checks on the scripts

Synthetic survey (220 cases, three constructs, one reversed item, missing
values), plan in `reports/sample/sample-plan.json`, output in
`reports/sample/`.

- All 18 analysis types ran and rendered to `.docx`, `.xlsx`, `.md`, `.html`.
- Regression coefficients, standard errors, confidence intervals, F, adjusted
  R², VIF and Durbin-Watson equal statsmodels' to floating-point tolerance.
- Welch's ANOVA equals statsmodels' `anova_oneway(use_var="unequal")`.
- Cronbach's alpha equals the covariance-matrix formula.
- Forced cases exercised: unequal variances (Welch's F and Games-Howell
  replace the classic F and Tukey) and a 2 x 2 table with small expected
  counts (Fisher's exact test added).
- The Word output was rendered to PDF through LibreOffice and read page by
  page: bold number, italic title, horizontal rules only, notes in order,
  tables kept on one page.

Not checked: output against a real SPSS installation (none is available
here); a real `.spv` file (the skill tells Claude to ask for an export when
tables are in the binary format); creating a document through a Google Docs or
Claude Docs connector.

## Behaviour test

A fresh Sonnet agent was given the skill, the synthetic `.sav` and a
three-objective thesis request. It inspected and screened the data, found the
unreversed item, produced the plan table and stopped at the Yes / No / Other
question without running any analysis. It reported gaps, all since fixed:
no screening command (added `analyze.py screen`), unclear rule on what may run
before confirmation, no guidance when hypotheses are absent, mean-level bands
missing from the planning reference.

A headless end-to-end run with file writes was blocked by the session's
permission rules, so the run and report phases were tested by hand only.

## Trigger evaluation

Harness: `scripts/run_loop_resilient.py` with the corrected probe. Probe
model `claude-sonnet-5-6`, rewrite model `claude-opus-5-6`, 5 runs per query,
threshold 0.5. `PROBE_SETTING_SOURCES=project`, so the old pilot checker in
the account did not take triggers. Eight real competing skills were copied
into every run: docx, xlsx, statistical-analysis, analyze, explore-data,
validate-data, research-matrix, pre-research. Control first: one positive
query fired, one negative did not.

| Run | Set | Result |
|---|---|---|
| Optimizer loop, iteration 1 | `trigger-eval.json`, 17 train / 9 held out | train 85/85, test 45/45 (100%); loop exited `all_passed`, no rewrite proposed |
| Hard test, first description | `trigger-eval-hard.json`, 16 fresh queries | 76/80 runs (95%); 15/16 queries pass; "which item should I delete" Cronbach output query fired 2/5 |
| Final description | `trigger-eval-hard.json` | 80/80 (100%) |
| Final description | `trigger-eval.json`, all 26 | 130/130 (100%) |

The description was revised once by hand after the hard test, to name
interpreting SPSS output (low alpha, which item to delete, a non-significant
p, a failed assumption). The target of 90% was met on every run.

Limits: 5 runs per query, not 10; one probe model; the queries were written
by the same session that wrote the description, so the sets are friendlier
than real traffic. Raw output is in `results/`.
