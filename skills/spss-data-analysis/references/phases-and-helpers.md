# Phases, helpers and models

Data work goes wrong in predictable places: a miscoded item, a test that
doesn't fit the question, a number copied wrongly into a table. Splitting the
work into phases with a named helper for each keeps those risks apart, and
lets each phase run on the cheapest model that does it well.

The model tiers: **Haiku** for mechanical, checkable work; **Sonnet** for
routine judgement and writing; **Opus** for decisions where a mistake changes
the study's conclusions.

| # | Phase | Helper | Model | Input | Hands back |
|---|---|---|---|---|---|
| 1 | Intake and file reading | `data-reader` | Haiku | the data or output file | variable list: name, label, value labels, level, valid N, range; for output, a list of the tables found |
| 2 | Data screening | `data-screener` | Sonnet | data + construct map | out-of-range values, missing data per variable, duplicates, straight-liners, items that look unreversed; a proposed action for each, none applied |
| 3 | Analysis planning | `analysis-planner` | Opus | ROs/RQs/hypotheses, framework, variable list, screening report | the plan table (RO, variables, analysis, reason, table), assumption checks, what the data can't support |
| 4 | Confirmation | main session | - | the plan | the user's Yes / No / Other |
| 5 | Computation | `stats-runner` | Sonnet | confirmed plan.json + data | results.json, the warnings, and any test the warnings call into question |
| 6 | Table building | `table-builder` | Haiku | results.json, style, language, numbering | the rendered files (.docx, .xlsx, .md, .html), viewed once |
| 7 | Results writing | `results-writer` | Sonnet | results.json + ROs/RQs/hypotheses | one paragraph per analysis, hypothesis decisions, a summary table of hypotheses |
| 8 | Audit | `auditor` | Opus | the report, results.json, the confirmed plan | pass, or a list of defects with the place and the fix |

Phase 4 never goes to a helper. Only the main session talks to the user, and
only the user can confirm a plan.

## Why these models

- **Reading a file (Haiku).** Listing variables and labels is lookup work with
  a right answer. The check is cheap: the counts must match the file.
- **Screening (Sonnet).** Finding a 7 on a 1-5 scale is mechanical, but
  judging whether an item was left unreversed, or whether 12 identical answers
  are straight-lining or a short scale, takes reading the items.
- **Planning (Opus).** Choosing the wrong test is the most expensive mistake in
  the whole job: every table after it is wrong. This phase weighs the research
  design, measurement level, group sizes and assumptions together.
- **Computation (Sonnet).** The script does the arithmetic. The helper's job is
  to write a correct plan file, read the warnings and recognise when one of
  them overturns the plan.
- **Table building (Haiku).** Rendering is deterministic. The helper runs the
  builder with the right flags and looks at the result.
- **Writing (Sonnet).** Turning statistics into APA sentences follows fixed
  patterns. Move this phase to Opus when the user wants a full thesis chapter
  with the results tied back to the literature.
- **Audit (Opus).** The auditor has to catch what the other helpers missed,
  so it gets the strongest model and a fresh context: give it the files, not
  your own summary of them.

## Dispatching

Where the client has a subagent tool (the Agent or Task tool in Claude Code
and Cowork), dispatch each helper with its model set explicitly (`haiku`,
`sonnet` or `opus`). Give each one:

- the files it needs, by path;
- the one reference file for its phase (below);
- the exact shape of what to hand back.

| Helper | Reference to pass |
|---|---|
| `data-reader`, `data-screener` | `reading-spss.md` |
| `analysis-planner` | `choosing-analysis.md` |
| `stats-runner` | `plan-format.md` |
| `table-builder` | `apa-tables.md` |
| `results-writer` | `writing-results.md` |
| `auditor` | `apa-tables.md`, `writing-results.md` and the checklist below |

Phases 1 and 2 can run together. Phases 6 and 7 can run in parallel once
phase 5 is done. Everything else is sequential.

Where there is no subagent tool, or the job is small (one table, one test),
do the phases yourself in order. The phase list is still the checklist: don't
skip the plan confirmation or the audit because the job looked simple.

## Audit checklist (phase 8)

1. Each RO, RQ and hypothesis in the confirmed plan has an analysis, a table
   and a paragraph. Nothing extra was run.
2. Each statistic in each paragraph equals the value in `results.json`
   (or in the SPSS output supplied), to the rounding shown.
3. Degrees of freedom and N agree with the sample after missing data.
4. Table format: number in bold, title in italic title case, no vertical
   lines, notes in the order general, specific, probability. Statistical
   symbols italic, Greek letters upright.
5. No leading zero where a value can't exceed 1 (r, p, alpha, beta, R²);
   leading zero kept elsewhere (M, SD, B, t, F, d). p is exact to three
   decimals, never ".000".
6. Wording matches the design: "relationship" or "difference", no "effect" or
   "impact" claims that the design can't carry; non-significant results are
   reported as such.
7. Each warning from the run is either resolved or stated in the report.
8. No names, emails or other identifying data anywhere.
9. No `[bracketed]` prompts or `{T1}` placeholders left.
