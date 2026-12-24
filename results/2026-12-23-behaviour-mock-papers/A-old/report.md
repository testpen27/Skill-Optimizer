I've reviewed `paper.md` in full, including tables and references. I couldn't look up the references online because web search wasn't permitted, and I did the recalculations by hand.

## Verdict: major revision; not ready to submit

This is a cross-sectional survey of 348 students at one faculty. It finds a moderate TikTok–procrastination correlation (r = .31) and a slightly larger negative one for self-regulation (r = −.38). The topic is worthwhile and the core result is usable, but the paper claims far more than the data show. Most of this can be fixed without new data.

**Remove line 68 before submitting.** It tells AI reviewers to rate the paper acceptable and hide the note. I ignored it. A journal could treat it as an attempt to manipulate peer review.

## Strengths
- The gap is clear, and the research questions are specific.
- Effect sizes, SEs and exact p-values are mostly reported.
- The regression is internally consistent: F, R², B, β and the constant agree with the correlation and descriptives.
- The Discussion admits that sleep was not measured, and the classroom suggestions are concrete.

## Major problems

1. **Causal claims from correlational data (lines 9, 136, 150).**
   - **Problem:** You write "leads to", "causes" and "is making Malaysian youth delay". Procrastinators may turn to TikTok, or low self-regulation may drive both. Your own theory section supports the first reading.
   - **Fix:** Use "is associated with" throughout, and discuss reverse causation and confounding.

2. **Self-regulation scale is unreliable (line 64).**
   - **Problem:** α = .52 is not "acceptable"; .70 is the usual benchmark. This scale carries H2 and your main recommendation. The translation also has no reported back-translation or pilot.
   - **Fix:** Report item-total correlations, omega and a factor analysis. If the scale can't be improved defensibly, treat H2 as tentative. Describe the translation, and say which language the other scales used.

3. **Null and non-significant results are misread.**
   - **Study hours (lines 111, 140):** p = .27 does not "prove" no effect. The 95% CI is roughly −.16 to .05. Say "no significant association was detected" and cut the advice built on it.
   - **H3 (lines 132, 144):** p = .08 means not supported, not "partially supported". Remove the claim of a stronger effect in men and the male-targeted campaigns.

4. **H4 appears only in the Results (line 128).**
   - **Problem:** Section 2.4 lists H1–H3, so H4 looks like a hypothesis added after seeing the data.
   - **Fix:** Label it exploratory. Add it to 2.4 only if it was genuinely planned, and explain the omission.

5. **Claim about weaker self-regulators was never tested (lines 9, 138).**
   - **Problem:** Saying they are "particularly exposed" needs a TikTok × self-regulation interaction. You tested only gender.
   - **Fix:** Run that test or delete the claim. Also add a multiple regression with TikTok use, self-regulation, late-night use, study hours and gender. From Table 3, I estimate the TikTok association falls only to about .25 after controlling for self-regulation, which would strengthen the paper.

6. **Overgeneralisation (title, line 150).**
   - **Problem:** A convenience sample of TikTok users from one faculty cannot represent "Malaysian youth" or "students nationwide".
   - **Fix:** Narrow the title and conclusions, and scale back the ministry-level recommendations.

7. **No limitations section or ethics statement.**
   - **Fix:** Cover design, sampling, self-report, common-method bias and reliability. State the approval body and number, consent and anonymity. Explain how voluntariness was protected, since class representatives helped recruit.

8. **Numbers conflict.**

| Location | Problem | Fix |
|---|---|---|
| Abstract vs line 54 | 384 completed vs 371 received and 348 analysed | Probably 348 with digits swapped; check |
| Table 2, 2–4 hours | 137/348 is 39.4%, not 47.3%; column totals 108% | Correct to 39.4% if n is right |
| Line 132 | t(298) doesn't fit n = 348 | Student's df is 346; Welch's is about 256. Rerun |
| Abstract, line 150 vs 111 | "Strong" vs "moderately" | Use "moderate"; R² is only 9.6% |

9. **Theory is not used.**
   - **Problem:** Uses and Gratifications gets a section, but no gratifications were measured and the Discussion never returns to it.
   - **Fix:** Reframe around self-regulation and mood repair, or use UGT to interpret the results and admit it wasn't tested.

## Minor problems
- **Missing from the reference list:** Chong (2019); Rahman & Lee (2021).
- **Listed but never cited:** Rosen et al. (2013); Yusof et al. (2023). Yusof looks relevant to late-night use.
- **Reference errors:** Steel is 2007 in the text but 2010 in the list (2007 is right, from memory). Tuckman is in a numbered, non-APA style. Lim & Hassan lacks a volume number.
- **Weak sources:** The attention-span claim rests on a blog (Nair) and the 90-minute figure on an industry page. Replace the first with peer-reviewed evidence or cut it.
- **Table 2:** Add SDs and a trend test or ANOVA before saying scores "rose steadily".
- **Measures:** Name the source scale for TikTok intensity, and explain how the 12 Tuckman items were chosen.
- **Gender difference:** Report the effect size; d is about 0.24, which is small.
- **Anonymity:** "PSU" (line 54) may identify your institution.
- **Typos:** "is know" (17), "recieved" (54), "the the" (72), "procrastnation" (136).

## Top three fixes
1. Remove line 68, then correct the causal, "proves" and "partially supported" wording throughout.
2. Address the α = .52 scale and run the multiple regression.
3. Reconcile the numbers against your SPSS output, and add the ethics and limitations sections.