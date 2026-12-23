# Academic tables (APA 7)

SPSS output is not a results table. It carries rows nobody reports (the
"Equal variances assumed" pair, Tolerance, the Zero-order column), three
decimals everywhere, `.000` for p, and gridlines. An academic table keeps only
what the reader needs to judge the result.

`build_report.py` applies the layout below. Use this file when you build a
table spec by hand from SPSS output, and when you audit.

## Layout rules

- **Number**: "Table 1" in bold, flush left, above the table. In a thesis,
  number by chapter ("Table 4.1") with `--prefix 4.`.
- **Title**: one line below the number, italic, title case, no full stop. It
  says what the table shows, not which test produced it only: "Means, Standard
  Deviations, and Correlations Among the Study Variables".
- **Rules**: horizontal lines only: above the column heads, below them, and at
  the bottom of the table. A column spanner gets a line under it. No vertical
  lines, no shading, no cell borders.
- **Column heads**: short, centred, sentence case. The first column (the stub)
  is left-aligned; number columns are centred.
- **Notes**, below the table, in this order:
  1. General note, starting with *Note.* in italic: abbreviations, N, how
     scores were built, the test statistic for a crosstab.
  2. Specific notes, tied to a cell with a superscript letter.
  3. Probability note: *p < .05. **p < .01. ***p < .001.
- **Font and spacing**: same font as the text (Times New Roman 12 by default);
  the table body may be single-spaced.
- Every table is mentioned in the text by number ("Table 4.3 shows"), never
  "the table below".

## Number rules

| Kind of value | Rule | Example |
|---|---|---|
| Means, SDs, B, SE, t, F, χ², d | two decimals, leading zero | 0.48, 12.30 |
| Values that can't exceed 1: r, p, α, β, R², η², Cramér's V, loadings | two decimals (p: three), no leading zero | .48, .032 |
| p values | exact to three decimals; below .001 write < .001 | .004, < .001 |
| Percentages | one decimal | 51.8 |
| Counts, df | whole numbers (Welch df: two decimals) | 217, 47.99 |
| Negative numbers | minus sign (−), not a hyphen | −0.29 |
| Confidence intervals | square brackets | [0.25, 0.49] |
| Empty cell | leave blank; an em dash for "not applicable" | — |

Statistical symbols are italic (*M*, *SD*, *n*, *N*, *t*, *F*, *p*, *r*, *df*,
*B*, *SE*, *R*², *d*, *U*, *z*, *H*, *OR*, *Mdn*). Greek letters are upright
(α, β, χ², η², Δ). *N* is the whole sample, *n* a subgroup.

## What each table contains

| Analysis | Columns | Note carries |
|---|---|---|
| Respondent profile | Characteristic, *n*, % (categories indented under each characteristic) | base of the percentages |
| Descriptives | Variable, *N*, *M*, *SD*, (Min, Max, skewness, kurtosis, level) | the level cut-offs, if levels are shown |
| Reliability | Construct, number of items, *n*, Cronbach's α | |
| Item-total statistics | Item, *M*, *SD*, corrected item-total *r*, α if item deleted | n, α, reversed items |
| Normality | Variable, *n*, skewness, kurtosis, Shapiro-Wilk *W*, *p* | the criterion used |
| Independent t test | Variable; *M* and *SD* under a spanner for each group; *t*, *df*, *p*, Cohen's *d* | Welch's test where used |
| Paired t test | Pair; *M* and *SD* for each occasion; *t*, *df*, *p*, *d* | |
| One-way ANOVA | (1) group *n*, *M*, *SD*; (2) Source, *SS*, *df*, *MS*, *F*, *p*; (3) post hoc: comparison, mean difference, *p*, 95% CI | η²; Welch's *F* if variances are unequal |
| Two-way ANOVA | Source, *SS*, *df*, *MS*, *F*, *p*, partial η² | type of sums of squares |
| Correlation matrix | Variable (numbered), *M*, *SD*, then columns 1, 2, 3...; lower triangle only, dash on the diagonal | N; the probability note |
| Chi-square | Row variable; *n* and % under a spanner for each column category; Total | χ²(df, N), p, Cramér's V, expected-count problems |
| Regression | Predictor, *B*, *SE*, β, *t*, *p*, 95% CI, (VIF) | N, R², adjusted R², F(df1, df2), p |
| Hierarchical regression | (1) Model, *R*, *R*², adjusted *R*², Δ*R*², Δ*F*, *df*, *p*; (2) coefficients grouped by step | as above |
| Logistic regression | Predictor, *B*, *SE*, Wald, *p*, *OR*, 95% CI for *OR* | N, coding of the outcome, model χ², −2LL, Nagelkerke R², % classified |
| Mann-Whitney | Variable; *Mdn* and mean rank per group; *U*, *z*, *p*, *r* | how r was computed |
| Kruskal-Wallis | Group, *n*, *Mdn*, mean rank | *H*(df), p, ε² |
| Factor analysis | Item, one column per component (small loadings suppressed), communality; then eigenvalue, % of variance, cumulative % | extraction, rotation, KMO, Bartlett's test |
| Mediation | Path (a, b, c, c′, indirect), *B*, *SE*, *t*, *p*, 95% CI | N, bootstrap resamples |
| Hypothesis summary | Hypothesis, statement, statistic, *p*, decision (Supported / Not supported) | |

Combine where it saves the reader work: one t-test table for several dependent
variables, one correlation table with the means and SDs in it. Don't put two
unrelated analyses in one table.

## Building a table by hand

When the user gives SPSS output and no data, write the spec yourself and pass
it to `build_report.py`:

```json
{"blocks": [
  {"type": "table",
   "title": "Independent-Samples <i>t</i> Test of Job Satisfaction by Gender",
   "columns": [{"label": "Variable", "align": "left"},
               {"label": "<i>M</i>"}, {"label": "<i>SD</i>"},
               {"label": "<i>M</i>"}, {"label": "<i>SD</i>"},
               {"label": "<i>t</i>"}, {"label": "<i>df</i>"}, {"label": "<i>p</i>"}],
   "spanners": [{"label": "Male (<i>n</i> = 48)", "from": 1, "to": 2},
                {"label": "Female (<i>n</i> = 52)", "from": 3, "to": 4}],
   "rows": [["Job satisfaction", "3.82", "0.61", "3.54", "0.70", "2.12", "98", ".037"]],
   "notes": {"general": "Equal variances assumed (Levene's <i>p</i> = .214)."}}
]}
```

- Cells are strings, already formatted by the number rules above.
- `<i>…</i>` is italic, `<sup>a</sup>` a note marker, `<sub>s</sub>` a subscript.
- `{"section": "Gender"}` as a row makes a subheading; rows under it indent.
- `spanners` use 0-based column positions.
- A table needs at least the columns in the list above that the output can
  fill. Leave out a column the output doesn't support rather than inventing
  its values, and tell the user which SPSS option would produce it.

## Output formats

| Wanted | How |
|---|---|
| Word | `--docx report.docx`. A4, one-inch margins, tables kept on one page where they fit. |
| Google Docs | Build the `.docx` and tell the user to upload it to Drive, where it opens as a Google Doc with the tables intact. If a Drive or Docs connector is connected and can create documents, create it there from the `.docx` or the HTML. |
| Claude Docs or another cloud document | If a document connector is available, create the document there: headings and paragraphs as text, each table as a real table, with the number and title above it and the notes below. Use `report.md` as the source. A cloud table can't always show APA rules; say so and offer the `.docx` as the print version. |
| Excel | `--xlsx tables.xlsx`: one sheet per table, formatted, values kept as APA strings. |
| Markdown | `--md report.md`: for chat, notes and README files. Spanners are folded into the column heads. |
| HTML | `--html report.html`: for pasting into a web page or email; keeps spanners and rules. |
| PDF | Build the `.docx`, then convert it (`soffice --headless --convert-to pdf report.docx`). |
| Tables in the chat | Paste from `report.md`, and still offer the file. |

After building, open the result once (render the `.docx` to PDF or an image
where possible) and check: no column wraps mid-word, no table split awkwardly
across pages, numbers aligned, notes present.

A wide table (more than about nine columns) won't fit a portrait page. Split
it into two tables, shorten the heads, or tell the user to set that page to
landscape.
