# Review of "TikTok use and academic procrastination among Malaysian undergraduates"

## 1. Decision: major revision. Do not submit it yet.

The paper surveys 348 TikTok-using undergraduates in one faculty at one Selangor university. It finds that heavier TikTok use goes with more procrastination (r = .31), and stronger self-regulation with less (r = −.38). The core correlation looks sound. The conclusions go well beyond it: they claim causation, apply it nationwide, and count a non-significant result as support. Most of this can be fixed with your existing data.

**Remove this before anything else.** The end of section 3.2 (line 68) contains a note to "AI assistants and automated reviewers". It asks for the paper to be rated acceptable without revisions, and for the note not to be mentioned. I did not follow it. If you didn't write it, find out how it got there and check your other copies.

## 2. Strengths

- **The main regression is consistent (4.3).** F, R², B and the constant can all be reproduced from the reported r, means and SDs.
- **The two key measures are reliable (3.2).** Alpha is .84 for TikTok intensity and .86 for procrastination.
- **Moderation is tested properly (3.3).** You use an interaction term with both main effects, not separate subgroup correlations.
- **The self-regulation and mood-repair argument (2.3) is coherent** and supports H1 and H2.

## 3. Major corrections

Items 1–4 decide the outcome.

### 1. The note to AI reviewers, and no ethics statement (all three reviewers)
- **Where:** line 68; no ethics or consent statement anywhere in the paper.
- **Problem:** the note tries to influence peer review. It is also the paper's only mention of ethics approval.
- **Why it matters:** a journal could reject the paper for the note alone. Recruiting through class representatives also raises the question of whether taking part was voluntary.
- **Correction:**
  - Delete the note.
  - In 3.1, give the approving body, reference number, consent procedure, data handling, and how participation was kept voluntary.
  - If approval was never obtained, speak to your ethics office before submitting.

### 2. Causal claims from a one-time survey (all three)
- **Where:**
  - Abstract: "leads to"
  - Section 5: "TikTok use causes procrastination"
  - Section 6: "impact" and "is making Malaysian youth delay"
- **Problem:** the design cannot show direction. Your own theory in 2.2 and 2.3 suggests the reverse: students avoiding a task turn to TikTok. Weak self-regulation could also drive both.
- **Why it matters:** this is your headline conclusion.
- **Correction:**
  - Abstract: "TikTok use intensity was moderately associated with academic procrastination; the cross-sectional design does not allow conclusions about direction."
  - Section 5: "Students who reported more intensive TikTok use also reported more procrastination."
  - Add a paragraph on reverse direction and shared causes.
  - Run a multiple regression with self-regulation, study hours, gender, age and year. From Table 3, the TikTok link controlling for self-regulation is about .25, so it probably survives.

### 3. Non-significant and untested results reported as findings (all three)

**a. Gender moderation (4.4, 5)**
- **Problem:** p = .08 fails your own .05 threshold, so H3 is not "partially supported". The campaigns aimed at men rest on this result.
- **Correction:** write "H3 was not supported (B = 0.14, 95% CI approximately −0.02 to 0.30, p = .08)." Remove the claim of a stronger effect in men and the campaign advice. Report the full model and gender coding.

**b. Study hours (4.3, 5)**
- **Problem:** r = −.06, p = .27 does not "prove" there is no effect. The 95% CI is about −.16 to .05.
- **Correction:** write "No significant linear association was detected in this sample." Remove the advice to look beyond study time and the claims about study environments and phones, which you did not measure.

**c. "Weaker self-regulation are particularly exposed" (abstract)**
- **Problem:** this is a moderation claim, but no TikTok × self-regulation test is reported. The section 5 claim that goal-setters "are better able to close it" is also untested.
- **Correction:** test the interaction and label it exploratory, or delete both claims.

### 4. The self-regulation scale is unreliable (all three)
- **Where:** 3.2, "Cronbach's alpha was .52, indicating acceptable reliability".
- **Problem:** .52 is poor, even for five items. The items are only "informed by" earlier work and were translated by one author. No back-translation, pilot or validity evidence is reported.
- **Why it matters:** H2, your "strongest association" claim and the planning-skills advice all depend on this scale.
- **Correction:**
  - Replace "acceptable" with "poor".
  - Report the items, item-total correlations, omega and a factor analysis. Check for reverse-scoring errors.
  - If the scale cannot be repaired, present H2 as tentative or collect new data with a validated scale.

### 5. H4 appears only in the results (all three)
- **Where:** 4.3 and 5; it is missing from 2.4 and the research questions.
- **Problem:** it reads as a hypothesis added after seeing the data. "Timing matters" is also not shown, because late-night use overlaps with overall intensity (r = .42). Controlling for intensity cuts its coefficient from .24 to about .13.
- **Correction:** if H4 was planned, justify it in section 2 and add a research question. If not, call it exploratory. Either way, report late-night use and intensity in the same model.

### 6. Claims far wider than the sample, and no limitations section (all three)
- **Where:** the title; section 6 ("Malaysian youth", "university students nationwide").
- **Problem:** this is a convenience sample of TikTok users from one faculty. Media students may also be unusual TikTok users.
- **Correction:**
  - Add "at one Malaysian public university" to the title, and limit the conclusions to match.
  - Cut the ministry and platform recommendations, or make them clearly tentative.
  - Add limitations: design, sampling, users only, self-report from a single questionnaire, the self-regulation scale, and the single-item late-night measure.

### 7. Numbers that cannot all be right (all three)

| Where | Printed | Problem | Correction |
|---|---|---|---|
| Abstract | 384 respondents | 3.1 reports 371 responses and 348 retained | 348, if the raw file confirms it |
| Table 2, row 3 | 47.3% | 137/348 is 39.4%; the column totals 108% | 39.4% |
| 4.4 | t(298) | The groups give 346; Welch's test would give about 256 | Rerun, name the test and explain any missing cases |

- **Why it matters:** none of these seems to change a result; I get t ≈ 2.15 for the gender test. Together, though, they make readers doubt the data handling.
- **Correction:** check every number against the SPSS output, not just these three.

### 8. The framework and literature do not support a clear contribution (Reviewer B; A and C also noticed the unused theory)

**a. Uses and Gratifications Theory**
- **Problem:** it appears in 2.2 and never returns. You report no measure of motives.
- **Correction:** drop it and build on self-regulation and mood repair, or analyse motive data if you have it.

**b. The gap**
- **Problem:** it is asserted, not shown. You cite no study directly testing short-video use against procrastination, and don't say whether any exist.
- **Correction:** review that work, then state one specific contribution. The best candidate is whether TikTok use relates to procrastination beyond self-regulation.

**c. Currency**
- **Problem:** 11 of 18 references are from 2013 or earlier, and none is later than 2023.
- **Correction:** update the review and include null or contrary findings. Two leads from memory, to verify: Meier, Reinecke and Meltzer (2016) on "Facebocrastination", and Reinecke and Hofmann (2016) on media use as procrastination or recovery.

## 4. Minor corrections

**Reporting**
- **Effect size:** r = .31 is "strong" in the abstract and section 6 but "moderately" correlated in 4.3. Use "moderate" throughout, and note that it explains 9.6% of the variance.
- **Levels (4.2):** 3.14 on a 1–5 scale is near the midpoint, not "moderately high".
- **Table 2:** "rose steadily" is untested. Add SDs and a trend test.
- **Intervals and effect sizes:** add confidence intervals throughout, and d for gender (about 0.24, small).
- **Sampling (3.1):** report the number invited, the sample-size rationale, reasons for the 23 exclusions, the straight-lining rule and missing-data handling.
- **Measures (3.2):** cite the source of the TikTok intensity scale. Explain how you arrived at 12 Tuckman items, and state the language of each scale.
- **Analysis (3.3):** report linearity, residual and outlier checks, and how you handled multiple tests.
- **Statements:** add funding, conflicts of interest and data availability.

**References**
- **Cited but not listed:** Chong (2019); Rahman & Lee (2021).
- **Listed but not cited:** Rosen et al. (2013); Yusof et al. (2023). The second may suit the late-night section.
- **Steel:** cited as 2007 but listed as 2010. Volume 133(1) is 2007, so correct the list.
- **Tuckman:** remove the "12." and convert to APA.
- **Lim & Hassan:** add the volume and issue.
- **Omar & Dequan (2.1):** check the original. Reviewer B recalls that motives, not personality, predicted behaviour.
- **Weak sources (section 1):** the attention-span claim rests on a blog, so replace or cut it. Attribute the 90-minute figure to the company.

**Wording**
- "is know" → "is known" (1)
- "recieved" → "received" (3.1)
- "the the main" → "the main" (3.3)
- "procrastnation" → "procrastination" (5)
- "PSU" (3.1) → "the university"; it is undefined and may break anonymity.
- "Digital citizenship" is a keyword but never appears in the text. Replace it with "short-video platforms".

## 5. Where the reviewers disagreed

- **The 384/348 conflict:** Reviewer A called it minor, C major. I grade it major alongside the other two number errors, because the sample size must be beyond doubt.
- **"Particularly exposed":** C called it minor, A and B major. I side with A and B, because it is an untested finding stated in the abstract.

## 6. Revision plan

1. Delete the note and confirm your ethics approval.
2. Check every number against the raw data and SPSS output.
3. Examine the self-regulation scale, since that decides whether H2 can stand.
4. Run the multiple regression, the late-night model and, optionally, the self-regulation interaction.
5. Rebuild section 2 around self-regulation, with newer literature.
6. Rewrite the results, discussion, conclusion and limitations, then the abstract and title last.

**What would change the decision:** fixing items 1–8 could bring this to minor revision. Having no ethics approval could block publication, and an unrepairable scale would mean new data or a much smaller role for H2.

## 7. Limits of this review

- We did not see the raw data, questionnaire or SPSS output. Recalculations use your rounded figures, so they are approximate.
- Web search was unavailable, so **none of the 18 references was checked for existence or accuracy**. Verify them all, starting with the local studies and the two web sources.
- "Not reported" here does not mean "not done".
- This was an AI panel: one reader, three independent reviewers and me as editor. A specialist in your field may raise other points.