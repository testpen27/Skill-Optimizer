# Writing the results

The paragraph under a table tells the reader what the table shows and what it
means for the objective. It doesn't repeat every number, and it doesn't
explain why the result came out that way; that belongs in the discussion.

## Shape of a results paragraph

1. Say which analysis was run and why, tied to the objective or hypothesis.
2. Point to the table by number.
3. State the result in plain words, then the statistics in APA form.
4. State the direction and the size, not only the significance.
5. For a hypothesis, say whether it is supported.

> H1 predicted a positive relationship between social media marketing and
> purchase intention. As Table 4.6 shows, the two were moderately and
> positively related, *r*(218) = .48, *p* < .001. H1 was supported.

Use past tense for what was done and found. Write "statistically significant"
on first use; never "highly significant", "almost significant" or "trend
towards significance".

## Reporting formats

| Analysis | Format |
|---|---|
| Mean and SD | *M* = 3.82, *SD* = 0.61 |
| Independent or paired t test | *t*(98) = 2.12, *p* = .037, *d* = 0.43 |
| One-way ANOVA | *F*(2, 147) = 4.56, *p* = .012, η² = .06 |
| Welch's ANOVA | Welch's *F*(2, 47.99) = 69.04, *p* < .001 |
| Pearson correlation | *r*(218) = .48, *p* < .001 (df = N − 2) |
| Spearman correlation | *r*<sub>s</sub>(218) = .41, *p* < .001 |
| Chi-square | χ²(2, *N* = 219) = 6.31, *p* = .043, Cramér's *V* = .17 |
| Regression model | *R*² = .35, *F*(2, 217) = 57.40, *p* < .001 |
| Regression coefficient | β = .36, *t*(217) = 6.20, *p* < .001; or *B* = 0.37, 95% CI [0.25, 0.49] |
| Logistic regression | *OR* = 1.50, 95% CI [1.07, 2.11], *p* = .018 |
| Mann-Whitney | *U* = 5391.00, *z* = −1.27, *p* = .203, *r* = .09 |
| Kruskal-Wallis | *H*(2) = 3.02, *p* = .220 |
| Wilcoxon | *z* = −4.01, *p* < .001, *r* = .27 |
| Cronbach's alpha | α = .83 |
| Indirect effect | *B* = 0.12, 95% CI [0.07, 0.18] |

## Interpreting size

Give the convention and its source; a supervisor's preferred source wins.

| Statistic | Small | Medium | Large | Source |
|---|---|---|---|---|
| Cohen's *d* | 0.20 | 0.50 | 0.80 | Cohen (1988) |
| *r* | .10 | .30 | .50 | Cohen (1988) |
| η² | .01 | .06 | .14 | Cohen (1988) |
| *R*² | .02 | .13 | .26 | Cohen (1988) |
| Cramér's *V* (df = 1) | .10 | .30 | .50 | Cohen (1988) |

Correlation strength is also often described with other scales (for example
Guilford's: below .20 negligible, .20-.40 low, .40-.70 moderate, .70-.90 high,
above .90 very high). Ask which the faculty uses if the user's earlier
chapters cite one.

Cronbach's alpha: .70 and above is the usual minimum; .60 is sometimes
accepted for exploratory work or short scales, with a citation; above .95
suggests redundant items.

Mean score levels on a Likert scale: the script divides the scale range into
three equal bands (on 1-5: 1.00-2.33 low, 2.34-3.67 moderate, 3.68-5.00 high).
Many faculties publish their own bands; use those when given, and always state
the bands in the table note.

## Wording that matches the design

| Design | Say | Don't say |
|---|---|---|
| Correlation | related to, associated with | causes, leads to, affects |
| Regression on survey data | predicts, contributes to, explains variance in | causes, has an impact on |
| Group comparison (not randomised) | differs between, higher among | because of gender |
| Experiment with random assignment | the effect of | |
| Non-significant result | no statistically significant difference was found | there is no difference; the groups are the same |
| Mediation on cross-sectional data | consistent with mediation; an indirect relationship | X causes M which causes Y |

When the research objective itself uses "effect" or "influence" (common in
survey theses), keep the objective's wording when you quote it, and use the
careful wording in the finding.

A non-significant result is a result. Report it with its statistics and
effect size, state that the hypothesis was not supported, and don't suggest
re-running with different options to get significance.

## Hypothesis summary table

End the chapter with one table: hypothesis number, the statement, the test
statistic, *p*, and "Supported" or "Not supported". Build it by hand as a
table spec from the values in `results.json`.

## Malay reports

Write the titles and paragraphs in Malay, keep the statistics and symbols as
they are, and build with `--lang ms`.

| English | Bahasa Melayu |
|---|---|
| Table, Note | Jadual, Nota |
| Research objective, research question, hypothesis | Objektif kajian, persoalan kajian, hipotesis |
| Respondent profile | Profil responden / Demografi responden |
| Frequency, percentage | Kekerapan, peratus |
| Mean, standard deviation | Min, sisihan piawai |
| Level: low, moderate, high | Tahap: rendah, sederhana, tinggi |
| Reliability, validity | Kebolehpercayaan, kesahan |
| Pilot test | Kajian rintis / ujian rintis |
| Normality test | Ujian kenormalan |
| Independent-samples t test | Ujian-t sampel bebas |
| Paired-samples t test | Ujian-t sampel berpasangan |
| One-way ANOVA | ANOVA sehala |
| Correlation, relationship | Korelasi, hubungan |
| Multiple regression | Regresi berganda |
| Predictor, dependent variable | Peramal, pemboleh ubah bersandar |
| Independent variable, mediator, moderator | Pemboleh ubah bebas, pengantara, penyederhana |
| Significant difference | Perbezaan yang signifikan |
| Supported, not supported | Disokong / diterima, tidak disokong / ditolak |
| Findings | Dapatan kajian |

Statistical symbols stay as in English (*M*, *SD*, *t*, *F*, *p*, *r*); some
faculties write *SP* for sisihan piawai. Follow the user's template.
