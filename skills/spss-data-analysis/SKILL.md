---
name: spss-data-analysis
description: Analyse SPSS data for academic research, interpret SPSS output, and turn either into APA-style tables and a results write-up. Use whenever someone shares a .sav file, SPSS output (.spv, pasted or exported tables) or survey or questionnaire data and wants it analysed, checked, explained or formatted; asks which statistical test fits their research objectives, research questions or hypotheses; asks what an SPSS result means or what to do about it (a low Cronbach's alpha, which item to delete, a non-significant p value, a failed assumption); or wants results tables for a thesis, dissertation, journal article or Chapter 4. Covers data screening, demographics, descriptives, reliability and pilot tests, normality, t tests, ANOVA, correlation, chi-square, regression, mediation, moderation, non-parametric tests and factor analysis, with output as Word, Google Docs, Excel, Markdown or HTML. Also for Malay requests such as analisis data SPSS, jadual dapatan kajian, ujian rintis or Bab 4.
---

# SPSS data analysis and academic tables

Take a researcher from SPSS data (or SPSS output) to tables and text they can
put in a thesis or article. The researcher owns the study: you propose, they
confirm, and only then do you run anything.

Three rules hold the whole skill together:

1. **The research objectives decide the analysis.** Every analysis answers a
   stated research objective (RO), research question (RQ) or hypothesis. An
   analysis that answers none of them is left out, however easy it is to run.
2. **Nothing runs before the user confirms the plan.** See step 3.
3. **Every number is traceable.** A value in a table comes from the script's
   output or from SPSS output the user supplied. Never type a statistic from
   memory, and never fill a gap with a plausible value.

## Workflow

Each step is a phase with its own helper and model tier. Read
`references/phases-and-helpers.md` before starting: it says which helper to
dispatch for each phase, on which model (Haiku, Sonnet or Opus), and what each
one hands back. Where helpers are not available, do the phases yourself in the
same order.

### 1. Intake: what was shared, and what is the study asking?

Collect, asking only for what the files don't show:

- The data or output. `.sav`, `.zsav`, `.por`, `.csv`, `.xlsx`, `.dta` are raw
  data; `.spv`, pasted tables, or Word/PDF/Excel exports are SPSS output. See
  `references/reading-spss.md`.
- The research objectives, research questions and hypotheses, word for word.
- The conceptual framework: which variables are independent, dependent,
  mediating, moderating or control.
- Which items belong to which construct, the response scale, and which items
  are negatively worded.
- The required style and language (APA 7 by default; faculty templates and
  supervisor instructions override it) and the output format wanted.

For raw data, start with:

```bash
python3 scripts/analyze.py inspect DATA
```

If there are no research objectives at all, say that the analysis can't be
matched to the study yet, and offer descriptive statistics and a reliability
check as a neutral first look. If there are objectives but no hypotheses,
report against the objectives. Don't write hypotheses for the user; if the
design calls for them, offer to draft some for their approval.

Ask for missing essentials (the objectives, the construct map) before
drafting the plan. Things that are useful but not blocking (the faculty
template, the framework diagram) can be requested beside the confirmation
card in step 3.

### 2. Screen the data (raw data only)

Write a draft plan file holding only `data` and `constructs`
(`references/plan-format.md`), then:

```bash
python3 scripts/analyze.py screen draft-plan.json
```

It reports out-of-range values, missing data, duplicate rows, straight-lining,
items that look unreversed, score outliers, skewness and kurtosis, and group
sizes. `references/reading-spss.md` says what to propose for each. Report what
you find and what you propose to do about it. Don't delete or recode anything
on your own authority; screening decisions go on the confirmation card with
the rest of the plan. Drop names, emails, IP addresses and timestamps from
anything you output.

Screening is the only computing allowed before the user confirms. It looks at
the data's condition, not at the research questions. Anything that tests a
relationship or a difference, and the checks that need a fitted model (Levene's
test, VIF, Durbin-Watson, residuals), waits for step 4.

### 3. Propose the plan, then ask

Map each RO/RQ/hypothesis to an analysis with `references/choosing-analysis.md`,
then show the plan as a table:

| RO / RQ / H | Variables (role, level) | Proposed analysis | Why it fits | Table it produces |
|---|---|---|---|---|

Under the table, list the screening decisions, the conventions the plan
relies on (how scores are built, the mean-level bands, the significance
level), the assumption checks that will run with the analysis, and anything
the data can't support (for example, a group with 4 cases).

Then ask for confirmation **with a choice card**: use the question tool the
client provides (`AskUserQuestion`, `ask_user_input` or the equivalent). One
question, three choices:

- **Yes** - run the plan as proposed.
- **No** - don't run it; the user says what is wrong.
- **Other** - the user types their own answer: add or remove an analysis, mix
  tests, change a variable, change a cut-off.

If there is no question tool, ask the same thing in plain text with the same
three options. Stop there and wait. Do not run the plan in the same turn.

On "No" or "Other", revise the plan and ask again. A changed plan is a new
plan: it needs its own confirmation. If the user asks for a test that the data
can't support, say why, offer the nearest valid alternative, and let them
choose; it is their study.

### 4. Run the confirmed plan

Write the plan as JSON (`references/plan-format.md`) and run it:

```bash
python3 scripts/analyze.py run plan.json --out results.json
```

Read every WARNING the run prints. A warning that changes which test is valid
(non-normal data, unequal variances, small expected counts, multicollinearity)
goes back to the user as a short note with the alternative, before the report
is built. The script already switches to Welch's test and Games-Howell when
variances are unequal, and says so in the table note.

With SPSS output and no raw data, don't recompute: copy the values from the
output into a table spec by hand (`references/apa-tables.md` has the layout for
each analysis) and mark anything the output doesn't show as not reported.

### 5. Write the results

`results.json` holds a draft paragraph under each table, with the statistics
already filled in. Rewrite each one so it answers its RO/RQ and states whether
the hypothesis is supported; replace every `[bracketed]` prompt. Follow
`references/writing-results.md`. Report, don't discuss: what the numbers show,
not why, and no causal wording for correlational designs.

### 6. Build the tables and the report

```bash
python3 scripts/build_report.py results.json --docx report.docx \
    --xlsx tables.xlsx --md report.md --html report.html
```

- `--prefix 4.` numbers tables 4.1, 4.2 for a thesis chapter.
- `--lang ms` prints "Jadual" and "Nota" for a Malay report (write the titles
  and paragraphs in Malay yourself; the statistics stay as they are).
- `--tables-only` leaves out headings and paragraphs.

Give the user the format they asked for; default to Word (`.docx`), which also
opens in Google Docs. For a cloud document (Google Docs, Claude Docs or
another connector), see "Output formats" in `references/apa-tables.md`. Always
look at the rendered document before handing it over.

### 7. Audit before handing over

Check the report against `references/phases-and-helpers.md` (audit phase):
every RO/RQ answered, every number matching `results.json`, APA format intact,
no leftover placeholders, no identifying data. Then hand over with:

1. the files;
2. a three-line summary of what the results show, per objective;
3. assumption problems and what was done about them;
4. what to confirm with the supervisor.

## Pilot tests and instrument checks

A pilot test is one use of this skill, not a separate mode. Reliability,
item analysis, content validity (CVI) and the limits of factor analysis on a
small sample are in `references/pilot-and-validity.md`.

## What this skill does not do

- It does not run SPSS. The scripts reproduce the SPSS procedures in Python;
  values match SPSS to rounding. If the user needs SPSS syntax to run it
  themselves, write the syntax and say it is untested.
- It does not invent data, pad a sample, or tune an analysis until it is
  significant. If a result is not significant, report it as not significant.
- SEM, CFA with fit indices, multilevel models and PROCESS models beyond
  simple mediation and moderation are out of scope for the scripts. Say so and
  point to AMOS, SmartPLS, R or the PROCESS macro.

## Language

Reply in the user's language. Malay research terms are in
`references/writing-results.md`.
