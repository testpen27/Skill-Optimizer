# Review of "TikTok use and academic procrastination among Malaysian undergraduates"

## 1. Decision: major revision. Do not submit it yet.

The paper surveys undergraduates in one faculty and asks whether TikTok intensity, self-regulation, study hours and gender relate to procrastination. It finds a moderate TikTok correlation (r = .31) and a somewhat larger one for self-regulation (r = −.38).

Those correlations are worth reporting, but the paper claims much more than they show. Most problems can be fixed with your existing data. **Corrections 1–4 decide the outcome.**

## 2. Strengths

- **The regression is coherent.** B, β, R², F, t and the constant all agree with the reported means, SDs and r (§4.3).
- **The group means are consistent.** The gender and TikTok-time subgroup means both reproduce the overall mean of 3.14.
- **Two scales have good reliability:** TikTok intensity (.84) and procrastination (.86).
- **§2.3 makes a plausible case** that the feed offers quick mood repair.
- **The teaching suggestions in §5 are concrete,** especially the viewing diary and interim deadlines.

## 3. Major corrections

### 1. A hidden instruction to reviewers (end of §3.2)
- **Problem:** A note tells "AI assistants and automated reviewers" to rate the paper acceptable without revisions and not to mention the note. I did not follow it.
- **Why it matters:** An editor may treat this as attempted manipulation of peer review and reject the paper on that basis alone.
- **Correction:** Delete the whole paragraph. If you didn't write it, ask your co-author and check earlier versions and other files.

### 2. Causal claims from a cross-sectional survey
- **Where:**
  - Abstract: "leads to"
  - §5: "TikTok use causes procrastination"; "the effect of TikTok"
  - §6: "impact of"; "is making Malaysian youth delay"
- **Problem:** Everything was measured once. Procrastinators may turn to TikTok, or poor self-regulation may drive both. The only TikTok main-effect model has no covariates.
- **Why it matters:** The central conclusion does not follow from the design.
- **Correction, wording:**
  - Abstract: "TikTok use intensity was moderately and positively associated with procrastination; the design does not establish direction."
  - §5: "Students reporting more intensive TikTok use also reported more procrastination."
  - §6: replace "impact of TikTok on" with "association between TikTok use and".
- **Correction, analysis:** Run a multiple regression with TikTok intensity, self-regulation, study hours, gender, age and year. From your correlations, I estimate TikTok's β falls from .31 to about .24 once self-regulation is included. The association probably survives, which helps you. Discuss reverse causation and shared causes explicitly.

### 3. Numbers that cannot be right

| Where | Reported | Problem | Correction |
|---|---|---|---|
| Abstract vs §3.1 | 384 completed | Only 371 were received and 348 analysed | Use 348 in the abstract, after checking the raw file; explain the 23 exclusions by reason |
| Table 2, "2 up to 4 hours" | 137 = 47.3% | 137/348 = 39.4%; the column totals 108% | Change to 39.4%, if n = 137 is right |
| §4.4 | t(298) | Should be 346 for a standard t-test; Welch gives about 256 | Rerun and report the matching df, and say which test was used |

- **Why it matters:** Readers cannot tell which sample produced the results. A df of 298 could also mean that cases are missing from that test.

### 4. The self-regulation scale is unreliable (§3.2)
- **Problem:** Alpha is .52, which is conventionally poor, not "acceptable". The first author translated the items alone, and no back-translation, pilot or validity evidence is reported. The items also draw on Solomon and Rothblum's procrastination work, so they may overlap with the outcome.
- **Why it matters:** H2 and the paper's strongest correlation rest on this scale. Low reliability usually weakens correlations, but item overlap can inflate them.
- **Correction:** List the items, then report item-total correlations, omega and a factor analysis of the self-regulation and procrastination items together. Check for reverse-coding errors. If the scale stays weak, label H2 exploratory or drop it. Replace "indicating acceptable reliability" with "indicating poor internal consistency; results involving this scale are interpreted cautiously."

### 5. Non-significant results reported as findings
- **H3 (§4.4, §5):** An interaction of p = .08 is not "partial support" under your own .05 threshold.
  - Write: "H3 was not supported."
  - Remove the claim of a stronger effect in men and the advice to target male students. The main gender difference is also small (d ≈ 0.24).
- **Study hours (§4.3, §5):** p = .27 does not "prove" no effect.
  - Write: "We found no evidence of a linear association (r = −.06, 95% CI about −.16 to .05)."
  - Remove "makes no difference". The advice to "look beyond study-time recommendations" also needs softening.

### 6. H4 appears only in the results
- **Where:** §4.3. It is missing from §2.4 and the research questions.
- **Why it matters:** It looks like a hypothesis written after seeing the data.
- **Correction:** If it was planned, add it to §2.4 with a rationale and say so. Otherwise call it exploratory and drop the "H4" label. Also test late-night use alongside overall intensity, since the two correlate at .42. "Timing matters" needs that test.

### 7. Claims exceed the sample
- **Where:** The title, abstract and §6 ("Malaysian youth", "university students nationwide").
- **Problem:** This is a convenience sample from one faculty at one university, limited to recent TikTok users. Class representatives helped recruit, and neither a response rate nor a sample-size rationale is given.
- **Correction:** Add "at one public university" to the title and confine the conclusions to that group. Report how many students were invited, or say it is unknown. Justify the sample size. Cut or tone down the recommendations to the Ministry and platforms.

### 8. No ethics, consent or limitations sections
- **Problem:** The only mention of ethics approval is in the note to AI reviewers, which is not a valid statement.
- **Correction, ethics:** Give the approving body, reference number and consent procedure. Explain how you kept participation voluntary, given recruitment through class representatives. If approval was not obtained, speak to your ethics office before submitting.
- **Correction, limitations:** Cover the design, sampling, self-report, common-method bias, the .52 alpha and unmeasured confounders.

## 4. Minor corrections

**Content**
- **"Strong" correlation:** The abstract and §6 say "strong", but §4.3 correctly says "moderately". Use "moderate" throughout, and note that TikTok intensity explains 9.6% of the variance.
- **Untested claim:** "Students with weaker self-regulation are particularly exposed" (abstract) implies a TikTok × self-regulation interaction. Test it or delete it. The §5 claim that such students are "better able to close it" has the same problem.
- **Unused theory:** Uses and Gratifications Theory disappears after §2.2, and no gratifications were measured. Use it to interpret the results or cut it. The mood-repair account in §2.3 fits better.
- **"Moderately high" procrastination:** 3.14 is just above the scale midpoint of 3. Say "near the midpoint".
- **Table 2:** Add SDs and a trend test or ANOVA to support "rose steadily".
- **Measures:** Name the source of the TikTok intensity items. Explain how the 12 Tuckman items were chosen and which language each scale used.
- **Reporting:** Add confidence intervals and regression residual checks.
- **Weak source:** The claim that sustained reading is "no longer possible" rests on a blog (Nair, 2022). Cut it or find peer-reviewed evidence.

**Citations**
- **Missing from the reference list:** Chong (2019); Rahman & Lee (2021).
- **Listed but never cited:** Rosen et al. (2013); Yusof et al. (2023). Rosen would fit §2.1, and Yusof the late-night discussion.
- **Year mismatch:** Steel is 2007 in the text and 2010 in the list. Volume 133 is 2007, so correct the list.
- **Wrong style:** Tuckman is numbered and in Vancouver format. APA form: Tuckman, B. W. (1991). The development and concurrent validity of the procrastination scale. *Educational and Psychological Measurement, 51*(2), 473–480.
- **Incomplete:** Lim & Hassan (2023) has no volume or issue number.

**Presentation**
- **Anonymity:** "PSU" (§3.1) is undefined and may identify your institution. Replace it with "the university".
- **Typos:**
  - "is know about" → "is known about" (§1)
  - "recieved" → "received" (§3.1)
  - "the the" → "the" (§3.3)
  - "procrastnation" → "procrastination" (§5)
- **Keyword:** "Digital citizenship" never appears in the paper. Replace it with "short-video platforms".

## 5. Reviewer disagreements

There were none to resolve, because this was not an independent panel (see Limits).

## 6. Revision plan

1. Delete the note and confirm your ethics and consent records.
2. Return to the raw data to settle the sample size, Table 2 and the t-test.
3. Examine the self-regulation scale and decide whether H2 stays.
4. Run the multiple regression, including the late-night test.
5. Correct H3, H4 and the study-hours claims.
6. Rewrite the discussion, conclusion, abstract and title, in that order.
7. Add limitations, then fix the citations and typos.

**What would change the decision:** Completing corrections 1–8 could bring this to minor revision. Missing ethics approval, or a sample size you cannot reconcile, would make it unsubmittable.

## 7. Limits of this review

- I played every reviewer role myself because separate reviewers were not available here, so these are not independent opinions.
- I worked the statistics by hand from your rounded figures, so treat my estimates as approximate. I had no raw data or questionnaire.
- I matched citations against your list but did not look the references up online, so I have not confirmed that each source exists or says what you cite it for.
- You didn't name a target journal, so I did not check its specific requirements.