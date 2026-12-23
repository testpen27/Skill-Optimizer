# Choosing the analysis

Work from the research objective to the test, not from the data to whatever
can be run on it.

## Step 1: read the verb in the objective

| The objective asks | Family | Typical wording |
|---|---|---|
| What is the level, extent or profile of X? | Descriptive | "to determine the level of", "to identify", "apakah tahap" |
| Is there a difference in Y between groups? | Group comparison | "to compare", "difference between", "perbezaan" |
| Is there a relationship between X and Y? | Association | "relationship", "association", "hubungan" |
| Does X predict, influence or contribute to Y? | Prediction | "influence", "effect", "predict", "pengaruh", "peramal" |
| Does M explain the link between X and Y? | Mediation | "mediate", "through", "pengantara" |
| Does the link between X and Y depend on W? | Moderation | "moderate", "depends on", "penyederhana" |
| Is the instrument consistent and well structured? | Measurement | "reliability", "validity", "kebolehpercayaan" |

One objective, one main analysis. If an objective needs two (a correlation and
a regression), ask whether the user wants both before adding the second.

## Step 2: check the variables

For each variable in the objective, settle its role (independent, dependent,
mediator, moderator, control) and its level (nominal, ordinal, scale). Then:

| Dependent variable | Independent variable | Analysis | Plan type |
|---|---|---|---|
| - (one categorical variable) | - | Frequency and percentage | `frequencies` |
| - (one scale variable) | - | Mean, SD, level | `descriptives` |
| Scale | Nominal, 2 independent groups | Independent-samples t test | `ttest_ind` |
| Scale | Same people measured twice | Paired-samples t test | `ttest_paired` |
| Scale | A fixed value (scale midpoint, norm) | One-sample t test | `ttest_one` |
| Scale | Nominal, 3 or more groups | One-way ANOVA with post hoc | `anova` |
| Scale | Two nominal factors | Two-way ANOVA | `twoway_anova` |
| Scale | Scale | Pearson correlation | `correlation` |
| Ordinal, or scale that is clearly non-normal | Ordinal or scale | Spearman correlation | `correlation` with `"method": "spearman"` |
| Nominal | Nominal | Chi-square test of independence | `chi_square` |
| Scale | One scale predictor | Simple linear regression | `regression` |
| Scale | Several predictors | Multiple linear regression | `regression` |
| Scale | Predictors entered in steps (controls first) | Hierarchical regression | `regression` with `blocks` |
| Scale | X, W and X × W | Moderated regression | `regression` with `interactions` |
| Scale | X through M | Mediation with bootstrap | `mediation` |
| Nominal with 2 categories | Any predictors | Binary logistic regression | `logistic` |
| Items of an instrument | - | Cronbach's alpha, item analysis | `reliability` |
| Items of an instrument | - | Exploratory factor analysis | `efa` |

When the parametric test's assumptions fail:

| Planned | Use instead | Plan type |
|---|---|---|
| Independent-samples t test | Mann-Whitney U | `mannwhitney` |
| Paired-samples t test | Wilcoxon signed-rank | `wilcoxon` |
| One-way ANOVA | Kruskal-Wallis | `kruskal` |
| Pearson correlation | Spearman's rho | `correlation`, spearman |
| Chi-square with small expected counts (2 × 2) | Fisher's exact test | reported automatically |

## Step 3: plan the assumption checks

Before the user confirms, only the screening report is available: skewness,
kurtosis, outliers and group sizes. Use those to choose between the parametric
and non-parametric test in the proposal. The other checks (Levene's test, VIF,
Durbin-Watson, residuals, expected counts) need the analysis itself; list them
in the plan as checks that will run, and say what happens if one fails.
The scripts produce no charts. Where a scatterplot or residual plot matters,
tell the user which SPSS chart to look at.

| Analysis | Check | Rule of thumb | If it fails |
|---|---|---|---|
| t test, ANOVA, Pearson, regression | Normality of the scores (or residuals) | skewness and kurtosis within ±2; Shapiro-Wilk for n under 50 | with n of 30 or more per group the tests are robust to mild non-normality; otherwise use the non-parametric test |
| t test, ANOVA | Equal variances | Levene's p ≥ .05 | Welch's t or Welch's F with Games-Howell (the script does this) |
| t test, ANOVA | Group size | about 15+ per group for t, 10+ for ANOVA | merge groups or use the non-parametric test |
| Pearson | Linear relationship, no extreme outliers | scatterplot | Spearman |
| Chi-square | Expected counts | no more than 20% of cells under 5, none under 1 | merge categories; Fisher's exact for 2 × 2 |
| Regression | Sample size | N ≥ 50 + 8k for k predictors | fewer predictors |
| Regression | Multicollinearity | VIF under 5 (strict) or 10 (lenient) | drop or combine predictors |
| Regression | Independent errors | Durbin-Watson between 1.5 and 2.5 | check the data order and design |
| Factor analysis | Sample and factorability | N ≥ 100 and 5 per item; KMO ≥ .60; Bartlett's p < .05 | don't run it on a pilot sample |
| Mediation | Design | temporal order or strong theory | report as "consistent with mediation" |

These are conventions with citations behind them (Tabachnick and Fidell for
50 + 8k; George and Mallery for ±2; Hair et al. for VIF; Kaiser for KMO), not
laws. If the supervisor or faculty sets a different cut-off, use theirs and
say so in the table note.

## Step 4: sense checks before the plan goes to the user

- Does every hypothesis have a test, and every test a hypothesis or objective?
- Likert **items** are not analysed one by one with t tests. Score the
  construct (mean of its items) and analyse the score.
- A grouping variable with many small categories needs merging first. Propose
  the merge; don't do it silently.
- Several tests on the same data inflate the chance of a false positive. For
  a family of comparisons, mention a Bonferroni correction (alpha divided by
  the number of tests) and let the user decide.
- "Effect", "impact" and "influence" in an objective usually mean regression
  in survey research, even though a cross-sectional survey can't show
  causation. Run the regression, but keep causal words out of the write-up.
- "Level of" objectives need cut-off bands for the mean (low, moderate,
  high). Put the bands in the plan so the user approves them; see
  `writing-results.md` for the default.
- A demographic table and a reliability table are expected in almost every
  thesis even when no objective asks for them. Propose them as standard
  preliminaries and mark them as such in the plan.

## The usual order of a results chapter

1. Response rate and data screening
2. Respondent profile (frequencies)
3. Reliability (and validity, if tested)
4. Normality and other assumption checks
5. Descriptive statistics of the study variables
6. One section per research objective, in the order the objectives are stated
7. Summary table of hypotheses: hypothesis, statistic, p, decision
