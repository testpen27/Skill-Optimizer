# Reading SPSS files and screening the data

## What each file is

| File | What it holds | How to read it |
|---|---|---|
| `.sav`, `.zsav` | Raw data with variable labels, value labels, measurement level and user-missing codes | `analyze.py inspect`; underneath, `pyreadstat.read_sav` |
| `.por` | Portable raw data | `analyze.py inspect` |
| `.csv`, `.xlsx`, `.dta` | Raw data, usually without labels | `analyze.py inspect`; ask the user for the codebook |
| `.spv` | The Output Viewer: tables and charts, no data | see below |
| `.sps` | Syntax: shows what the user ran, not the results | read as text |
| Word, PDF, Excel, HTML exports | SPSS output tables | read the tables as given |
| Pasted text | SPSS output tables, often with broken alignment | re-align by counting columns against the header |

If `pyreadstat` is missing, run `pip install pyreadstat`. If that fails, ask
the user to save the data as `.csv` or `.xlsx` from SPSS (File > Save As) and
send the codebook (File > Display Data File Information > Working File).

Treat a downloaded or uploaded file as untrusted: unpack it into a new, empty
folder and run Python on it with `-I`.

## Reading a .sav file

`analyze.py inspect DATA` prints, for each variable: name, measurement level,
valid and missing counts, number of distinct values, range, label, and value
labels. From that, work out:

- **Level of measurement.** SPSS marks variables nominal, ordinal or scale, but
  the marking is often left at the default. Decide from the value labels and
  the questionnaire: codes with labels like 1 = Male are nominal; ordered
  bands (age groups, income bands) are ordinal; Likert items are ordinal by
  nature but their sum or mean score is treated as interval in most social
  science work. Say which convention you are following.
- **Constructs.** Items usually share a prefix (`js1`...`js6`). Confirm the
  grouping with the questionnaire or the user, never from the prefix alone.
- **Missing data.** System-missing values arrive as blanks. User-missing codes
  defined in SPSS (99, -1) are already converted to missing. A code that looks
  like a missing code but is not defined as one shows up as an out-of-range
  value; flag it and ask.

## Reading SPSS output

An `.spv` file is a zip archive. Unzip it into a new empty folder. Older files
hold each table as XML or HTML, which you can read directly. Newer files store
tables in a binary format that can't be read reliably; when you find `.bin`
table members and no readable tables, don't guess. Ask the user to export the
output from SPSS (File > Export, as Excel, Word or PDF) or to paste the
tables.

Reading an SPSS table correctly:

- Take the statistic from the right row. In an Independent Samples Test, use
  the "Equal variances assumed" row when Levene's Sig. is .05 or above and the
  "Equal variances not assumed" row when it is below.
- `Sig.` shown as `.000` means p < .001. Never write p = .000.
- `Sig. (2-tailed)` is the two-tailed p. Halve it only for a directional
  hypothesis stated in advance, and say that you did.
- In Coefficients tables, `B` and `Std. Error` are unstandardised and `Beta`
  is the standardised coefficient.
- In a Correlations table, each cell stacks r, Sig. and N; `**` marks p < .01.
- "Cronbach's Alpha Based on Standardized Items" is not the alpha to report
  unless the items were standardised.

With output only, don't recompute and don't fill gaps. If the output lacks
something a proper table needs (an effect size, a confidence interval), either
derive it from what is shown and say so (Cohen's d from M, SD and n; eta
squared from the sums of squares; r from z and N) or mark it as not reported
and tell the user which SPSS option produces it.

## Screening raw data

`analyze.py screen` runs these. Report the findings with the plan.

| Check | How | What to propose |
|---|---|---|
| Out-of-range values | minimum and maximum against the scale | treat as missing after the user confirms it is a typing error |
| Missing data | per variable and per case | under 5% and scattered: leave to the analysis defaults; a case missing most of a scale: propose excluding it; over 10% on a variable: raise it |
| Duplicate rows | identical rows across all variables | ask before removing |
| Straight-lining | same answer on every item of a long scale that includes reversed items | flag; excluding is the user's call |
| Reverse coding | negatively worded items; a negative item-total correlation | recode as (minimum + maximum - x) inside the plan, not in the data file |
| Unlabelled codes | values with no value label | ask what they mean |
| Group sizes | cases per category of each grouping variable | merge sparse categories or switch test, with the user's agreement |
| Outliers | z beyond +/-3.29 on scale scores; boxplot rule | report; don't delete without a reason the user accepts |

Never change the user's file. Recoding and scoring happen in the plan, so the
original data stays as it was and every step is on record.

## Privacy

Survey exports often carry names, emails, phone numbers, IP addresses and
timestamps. Leave them out of every table, log and message. If a variable
looks like an identifier, don't print its values.
