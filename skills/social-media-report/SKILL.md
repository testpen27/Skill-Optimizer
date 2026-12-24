---
name: social-media-report
description: 'Performance analysis of Facebook, Instagram, TikTok or YouTube analytics exports: reports and metric questions only, not content writing. Use to build, generate or update a social media performance report for a platform and period ("build a Facebook report for August", "generate the 2026 yearly Instagram report"), and whenever an export from Facebook or Instagram Insights, TikTok Studio or YouTube Studio is shared with a question about how the account performed — comparing periods, checking whether a change is real, or finding what drove it — even without the word "report" and when a quick answer is wanted rather than a PDF. Not for writing posts or captions, content ideas or calendars, reformatting or converting a file, or explaining what a metric means. Computes engagement rate, click rate, follower growth and revenue with current platform metric definitions, benchmarks them against sourced industry figures, and renders a corporate-style PDF through a locked template so every report looks the same.'
---

# Social Media Performance Report

## Overview

This skill turns a raw platform analytics export into a polished, client-ready PDF
report. Three scripts do the mechanical work, so it is done the same way every time.
Use them; do not rewrite what they do by hand.

| Stage | Script | What it does |
|---|---|---|
| Read and compute (steps 2–4) | `scripts/prepare_data.py` | Maps export columns to metrics, finds gaps, totals each month, computes per-day rates and changes |
| Render (step 7) | `scripts/generate_report.py` | The locked visual template: fonts, colors, charts, layout |
| Check (step 8) | `scripts/verify_report.py` | Tests the data file and the PDF for the faults that have shipped before |

Judgment stays with you: what to ask the user, which benchmark applies, what the
numbers mean, and how to say it. The rules for that are in this file and
`references/`. Never hand-build a PDF another way, or the "looks the same every
month" guarantee breaks.

If the user only wants an answer, not a PDF (for example "did reach really drop, or is
February just shorter?"), run step 2's script and answer from its output, then stop.
Give the per-day change first. To judge "real or noise", use the script's daily
detail: if most of the month's days sit below (or above) the earlier month's median
day, the level moved; if about half do, or one peak day explains the gap, it did not.
Say what the files cannot show. Offer the full report in one line.

One platform per run. If the request or upload doesn't make the platform and period
obvious, ask before proceeding — guessing wrong here means redoing the whole report.

## Step 1 — Identify platform, period, and inputs

Determine from the request: which platform (Facebook, Instagram, TikTok, or YouTube),
whether it's a monthly or yearly report, the specific period, and the account's name
(ask if it is in neither the request nor the files; never print a placeholder). Then check what's
been supplied: a raw CSV/XLSX export, a prior month's own PDF report (re-extract data
from it — see Step 2), or some mix. For yearly reports, the source data may arrive as
12 monthly files, a handful of staggered files with gaps, or a single annual export —
handle whatever's actually there rather than assuming a complete set.

## Step 2 — Extract and normalize the data

Run the helper on every CSV/XLSX export for the platform:

```
python3 scripts/prepare_data.py --platform facebook uploads/*.csv --out metrics.json
```

Add `--year 2026` for a yearly report. It prints, and saves to `metrics.json`, the
column mapping for each file, each month's totals and per-day rates, the derived
rates (engagement rate on each available denominator, click rate, net follows), the
days and metrics that are missing, the change against the two prior months, and the
latest month's daily values and peak day. Take the report's figures from this output;
do not recompute them by hand.

The script matches columns against the tables in `references/export-schemas.md`.
Read that file's section for the platform: it gives each metric's **current official
name and definition**, and the dates on which platforms redefined them. Act on what
the script reports:

- `UNMATCHED` or `AMBIGUOUS` on a column central to the report (views, interactions,
  revenue): ask the user what it is. Do not guess.
- `UNMATCHED` on a minor column: list it in the data notes as not used. Do not drop it
  silently.
- A new name for a known metric: add the alias to `references/export-schemas.md` and
  re-run.
- A `NOTE`: follow it. Notes cover metrics missing in some periods, dates that appear
  in two files, and columns that need a question.

For a prior PDF report as input, extract its tables with pdfplumber (see
`/mnt/skills/public/pdf/SKILL.md`). Files with no date column, such as a content-type
breakdown, are listed by the script but left for you to read.

If a platform provides the same period's data across multiple files (e.g. Facebook's
daily export plus a separate monetization export), reconcile them and note the
reconciliation in the glossary's data notes, the way a careful analyst would flag it.

## Step 3 — Set the comparison window

Default: compare the current period against the **trailing two prior periods**,
shown together as a 3-point comparison (e.g. an August report shows Aug/Jul/Jun).
Override this only if the user's request explicitly asks for something else (a
specific different period, a year-over-year comparison, "just last month"). Full
rules and the reasoning are in `references/report-spec.md`.

If only one period was supplied, there is nothing to compare: leave
`comparison_labels` empty, show no change markers, say so in the summary and data
notes, and ask the user for the two prior periods. Do not hold the report back for
them.

### Yearly reports

Yearly reports are the messy case, because the source data rarely arrives complete.
Expect any mix of: 12 monthly raw exports, a handful of staggered months, prior
monthly PDF reports this skill produced earlier, or a single annual export. Handle
what's actually there:

- **Build a month-by-month inventory first**, before computing anything. For each
  month in the year, record whether it's present and what its source was (raw export
  vs. extracted from a prior PDF). Show this inventory to the user and confirm it
  matches their expectation before proceeding — it's much cheaper to catch a missing
  or misattributed month here than after the report is rendered.
- **Mark every absent month "Unavailable"** in tables and leave a visible gap in trend
  charts. Never interpolate across a gap or quietly compress the axis to hide it: a
  chart that silently connects March to July implies six months of smooth data that
  doesn't exist.
- **Don't compute annual totals from a partial year** without labeling them as such.
  A "2026 total" built from seven months is a seven-month total; call it that, and
  state which months it covers.
- **Figures extracted from a prior PDF report carry that report's caveats.** If March
  was reported with a metric marked Unavailable, it's still Unavailable in the yearly
  rollup — don't let a number's absence get lost when it's re-aggregated.
- **Per-day normalization matters more here, not less**, since a 12-month span mixes
  28-, 30-, and 31-day months. Year-over-year and month-to-month comparisons within
  the rollup should lead with per-day rates.

## Step 4 — Compute the metrics

`prepare_data.py` has already computed totals, per-day rates, changes and the derived
rates, with the first two rules below applied. Only measures it does not print (share
of total by content type, share of change, revenue per 1,000 views) are left to
compute, from its totals, with the formulas in `references/report-spec.md`. Three
rules matter enough to repeat here:

- **Day-count normalization.** Months run 28–31 days, and most of these metrics come
  from daily data summed into a monthly total. Always compute and show the **per-day
  rate alongside the raw total** for daily-granularity metrics, and base any trend
  judgment or recommendation on the per-day rate whenever the compared periods have
  different day counts — a 31-day month will out-total a 28-day month even at an
  identical daily pace, and that's a calendar artifact, not a performance signal.
- **Small-base suppression.** If a prior-period value is under ~50, don't show a
  percentage change (a jump from 2 to 6 is "+200%" and is noise) — show a dash and
  state the raw values instead.

- **Changed definitions.** If the compared periods fall on both sides of a date when
  the platform redefined a metric (listed in `references/report-spec.md`), or one
  export says Reach and another Viewers, say so and do not report the difference as
  performance.

Skip ROI/cost-per-X metrics entirely unless ad spend data is actually present in what
was supplied. Don't ask for it and don't compute it from an assumed number.

## Step 5 — Apply benchmarks

Look up the platform's default benchmarks in `references/benchmarks.md`. If the user
supplies their own benchmark figures (an internal target, a specific report they want
used), use those instead and note the substitution in the glossary. Always cite the
benchmark's source and date in the report — these figures vary enormously by
methodology and go stale within a year.

Only compare a rate against a benchmark with the same denominator. An engagement
rate computed on reach or views is not comparable to a follower-based benchmark,
and the gap between them is methodology, not performance. If the denominators
differ, say so next to the figure and make no over/under-performance claim. On a
benchmark chart, set `account_basis` and `benchmark_basis`; the template draws a
mismatch as not comparable.

## Step 6 — Assemble the report data

Build a single JSON object for the template. Start from
`references/example-report-data.json`, a complete working example with every field
and all four chart types; the same schema is documented at the top of
`scripts/generate_report.py` (its opening comment, about the first 75 lines). You do
not need to read the rest of that script.

The report is corporate in look and plain in language. Follow the writing rules in
`references/report-spec.md`: lead with the result, give the figure and what it is
compared with, one claim per sentence, no filler. A few more things that make the
output good rather than just correct:

- Write the `summary` first: two or three sentences giving the result, the main
  reason and the main action. Everything else in the report supports it.
- Put per-day rates in a table cell's `sub` line, not in `value`.
- Every finding, analysis paragraph, and recommendation should read like a specific
  claim about this account's data, not a generic template sentence — cite the actual
  numbers.
- Any claim that references a table or chart should use `[[link text|ref_id]]`
  markup so it renders as an actual clickable jump-to link in the PDF, not just a
  text label like "(see Section 2)".
- Recommendations should be prioritized, each tied explicitly to the finding behind
  it, and should account for day-count differences when that's relevant to the
  reasoning (e.g. don't recommend a September target based on August's raw total
  without adjusting for the day-count difference).
- Pick 3–6 charts from the library in `references/report-spec.md` based on what the
  data actually supports — don't force all chart types into every report.

## Step 7 — Render

Run:
```
python3 scripts/generate_report.py <data.json> <output.pdf>
```
This is the only way reports get built. If the template itself needs a visual change
(not this report's data, but the actual look), edit `generate_report.py` directly —
don't work around it by generating a differently-styled PDF for one report.

## Step 8 — Verify before delivering

A PDF that renders without an error can still be wrong, so check it before delivering.

First run the checker, and fix every ERROR it reports:

```
python3 scripts/verify_report.py data.json report.pdf --png-dir pages/
```

It tests links, section sizes, benchmark denominators, the writing rules, embedded
fonts and page margins, and saves one image per page. A WARN is a judgment call: fix
it or be ready to say why it stands. Then look at the page images, because layout
faults are only visible to the eye.

Check for the failure modes that actually happen: a table running off the page edge,
a chart with unreadable or overlapping labels, a heading stranded at the bottom of a
page away from its chart, an "Unavailable" that should have been a real number (or a
number that should have been Unavailable), and totals that don't reconcile against
the source export. Fix and re-render before handing it over — the user seeing a
broken chart costs far more trust than the extra minute of checking.

Name the output `<account>_<platform>_<period>_report.pdf` (e.g.
`northbridge_facebook_2026-08_report.pdf`) and present it to the user.

## Edge cases

- **Ambiguous or missing platform/period in the request** — ask; don't guess and
  build the wrong report.
- **Export columns that don't match any known alias** — ask if it's a metric central
  to the report; note it and move on if it's incidental.
- **Multiple files covering the same period** — reconcile and disclose, don't just
  pick one and ignore the rest.
- **Gaps in a yearly rollup** — mark unavailable, never interpolate or estimate.
- **Currency changes between periods** — flag it explicitly rather than silently
  converting or mixing currencies in one table.
- **No ad spend data present** — skip ROI/cost-per metrics silently; this isn't a
  gap to apologize for, it's the expected case per how this skill was scoped.

## Maintaining this skill

`references/export-schemas.md` is a living document — the first time a real export
doesn't match what's documented there, update the aliases rather than special-casing
the mismatch inline in this file. That keeps the parsing logic generalizable instead
of overfit to one export you happened to see once.

Each platform renders in its own brand color (`PLATFORM_THEMES` in
`generate_report.py`) rather than one generic color for every report — that's what
makes five reports on a desk visually sortable by platform at a glance. Adding a
fifth platform means adding a theme entry there (a dark tone for headers/KPI cards
plus a bright accent for chart lines); anything not in the dict falls back to
`DEFAULT_THEME` rather than failing.

Platforms rename and redefine metrics every year. `references/export-schemas.md` and
`references/benchmarks.md` each carry a "last checked" date. If that date is more than
a year old, tell the user the definitions and benchmarks may be out of date before
building the report.

`evals/evals.json` holds the test prompts this skill was validated against, and
`evals/fixtures/` holds synthetic exports to run them with. Whenever
`generate_report.py` changes, re-run at least one fixture through the full pipeline
and inspect the rendered pages before trusting the template on a real report — a
template bug silently affects every future report, not just the one in front of you.
