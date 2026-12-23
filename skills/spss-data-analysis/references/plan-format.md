# The plan file

`analyze.py run plan.json` takes one JSON file. Write it only after the user
has confirmed the plan.

```json
{
  "title": "Chapter 4: Findings",
  "data": "survey.sav",
  "constructs": {
    "SMM": {"label": "Social Media Marketing", "items": ["sm1", "sm2", "sm3"],
            "reverse": ["sm3"], "scale": [1, 5]},
    "PI":  {"label": "Purchase Intention", "items": ["pi1", "pi2", "pi3"], "scale": [1, 5]}
  },
  "labels": {"gender": "Gender"},
  "value_labels": {"gender": {"1": "Male", "2": "Female"}},
  "missing_values": {"age": [99]},
  "analyses": [
    {"type": "frequencies", "vars": ["gender", "agegrp"]},
    {"type": "reliability"},
    {"type": "descriptives", "vars": ["SMM", "PI"], "levels": true, "answers": "RO1"},
    {"type": "correlation", "vars": ["SMM", "PI"], "answers": "RO2 / H1"}
  ]
}
```

- `data` is relative to the plan file. A plan with only `data` and `constructs`
  is enough for `analyze.py screen`; add `analyses` after the user confirms.
- `constructs` builds scale scores. Each becomes a variable with the
  construct's name. `reverse` items are recoded as (min + max − x) using
  `scale`. The score is the mean of the items (`"method": "sum"` for a total);
  a case needs at least half the items answered (`"min_valid"` to change it).
- `labels`, `value_labels` and `missing_values` fill in or override what the
  file holds. Use them for `.csv` and `.xlsx` data, which carry no labels.
- Every analysis accepts `"title"` (replaces the first table's title),
  `"heading"` (replaces the section heading) and `"answers"` (the RO, RQ or
  hypothesis it answers; kept in the log for the audit).

## Analysis types

| `type` | Required keys | Optional keys |
|---|---|---|
| `frequencies` | `vars` | |
| `descriptives` | `vars` | `levels`: `true` (uses each construct's scale) or `[1, 5]`; `shape`: `false` hides skewness and kurtosis |
| `reliability` | | `constructs` (default all), `item_stats` (default true), `item_labels` |
| `normality` | `vars` | |
| `ttest_ind` | `dv` (list), `group` | `groups`: `[1, 2]` to pick two codes from a larger variable |
| `ttest_paired` | `pairs`: `[["pre", "post"]]` | |
| `ttest_one` | `vars`, `test_value` | |
| `anova` | `dv` (list), `factor` | `groups`, `posthoc` (default true) |
| `twoway_anova` | `dv`, `factors`: `["a", "b"]` | |
| `correlation` | `vars` | `method`: `"pearson"` (default) or `"spearman"` |
| `chi_square` | `row`, `col` | |
| `regression` | `dv`, `ivs` | `blocks`: `[["age"], ["SMM", "TRUST"]]` for hierarchical entry (replaces `ivs`); `interactions`: `[["SMM", "TRUST"]]` adds a mean-centred product term as a final step; `dummies`: `["edu"]` dummy-codes a categorical predictor; `reference`: `{"edu": 1}` |
| `logistic` | `dv` (two categories), `ivs` | `dummies`, `reference` |
| `mannwhitney` | `dv` (list), `group` | `groups` |
| `kruskal` | `dv` (list), `factor` | `groups` |
| `wilcoxon` | `pairs` | |
| `efa` | `items` or `constructs` | `n_factors` (default: eigenvalues above 1), `rotation`: `"varimax"` or `"none"`, `suppress` (default .40) |
| `mediation` | `x`, `m`, `y` | `covariates`, `bootstrap` (default 5000), `seed` |

`twoway_anova` and `logistic` need `statsmodels`; everything else needs only
`numpy`, `pandas` and `scipy` (plus `pyreadstat` for SPSS files).

## What comes back

`results.json` is a report spec:

- `blocks`: headings, tables and draft paragraphs, in order. Edit the
  paragraphs here before building the report. Paragraphs use `{T1}` for the
  first table of their section and `{TN}` for the last; `build_report.py`
  fills in the numbers.
- `log`: per analysis, the unrounded statistics and the warnings. Use it to
  check the write-up and to answer follow-up questions without re-running.
- `score_notes`: how each construct score was computed. State this in the
  methods or in a table note.

## How missing data are handled

Each analysis uses the cases that are complete for its own variables:
listwise within a t test, ANOVA, regression or factor analysis; pairwise in a
correlation matrix (the note gives the range of N). These match the SPSS
defaults. Report the N each table is based on.

## How the script's results compare with SPSS

| Analysis | Same as SPSS | Differs |
|---|---|---|
| Levene's test | mean-centred, as in SPSS T-TEST and ONEWAY | |
| Skewness, kurtosis | sample-adjusted, as in SPSS | |
| Mann-Whitney, Wilcoxon | asymptotic p with tie correction, no continuity correction | SPSS may show an exact p for small samples |
| Factor analysis | principal components, Kaiser-normalised varimax | sign and order of components can differ |
| Mediation | percentile bootstrap, as PROCESS Model 4 by default | bootstrap limits vary slightly run to run in PROCESS; here the seed is fixed |
| Normality | Shapiro-Wilk | Kolmogorov-Smirnov (Lilliefors) is not computed |
