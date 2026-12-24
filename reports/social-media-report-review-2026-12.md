# `social-media-report`: December 2026 review

Prepared 24 December 2026. Earlier work is in
`reports/social-media-report-evaluation.md`.

## Summary

The skill produced correct reports, but four things were out of date or missing. All
four are fixed and tested.

| Area | Finding | Result after the fix |
|---|---|---|
| Triggering | In an account with 166 skills, Claude sees only the first 130 or so characters of each description. The skill's trigger wording sat after that point. It loaded on 17 of 27 runs that should use it. | Loads on 27 of 27, and on 0 of 15 runs that should not use it. Confirmed on 24 further queries: 24 of 24 correct. |
| Helper scripts | Only one of the eight steps (rendering) had a script. Parsing, arithmetic and checking were rewritten by hand in every run. | Three scripts cover steps 2 to 4, 7 and 8. Three test runs used them at every stage. |
| Metric definitions | Facebook, Instagram and YouTube each redefined core metrics between 2024 and December 2026. The skill still used Reach, Impressions and the old YouTube Views. | Current names, definitions and change dates are in the skill for all four platforms. |
| Benchmarks | One figure was credited to the wrong source, and three click-rate rows had no source. | Every figure names its source, date and denominator. Unsourced rows are removed. |

The report template was also improved: a bottom-line paragraph, cleaner tables, and
change arrows that display in every PDF viewer.

**Action for you:** upload `dist/social-media-report.skill` to Claude. Until then
Claude keeps using the old version.

## 1. Triggering

### What was wrong

Claude Code shortens skill descriptions when the list is long. With this account's
166 skills, the description reached the model as:

> Builds a professional, corporate-style PDF performance report for one social
> platform (Facebook, Instagram, TikTok, or YouTube) from…

Everything after that was cut, including the part that says to use the skill for
questions about an export. The September evaluation tested against 17 other skills,
where nothing is cut, so it did not see this.

### What was tested

Each description was installed in a clean project together with the account's 153
other skills and sample export files. Each query ran three times on
`claude-sonnet-5-6`.

| Description | Should trigger (27 runs) | Should not trigger (15 runs) |
|---|---|---|
| C: previous version | 17 | 0 |
| D: platforms and trigger first, broad wording | 27 | 10 |
| **E: platforms first, scoped to analysis (adopted)** | **27** | **0** |

D shows the risk of fixing this carelessly: "any question about the numbers" in the
first line made the skill load for caption writing and file conversion.

E was written after seeing D's errors on these queries, so it was then run on the 24
queries of the original eval set, which it was not written from: 12 of 12 that should
trigger did, and 0 of 12 that should not. Two runs per query.

### The adopted opening

> Performance analysis of Facebook, Instagram, TikTok or YouTube analytics exports:
> reports and metric questions only, not content writing.

The rest of the description keeps the examples and adds explicit exclusions.

### Limits of this test

- Three runs per query (two on the held-out set), not ten. The plan's usage limit
  does not allow more: the first attempt, a full optimizer loop, used the whole
  5-hour allowance before finishing one iteration and saved nothing.
- Each probe was capped at five model turns. A skill invoked later than that would be
  missed. This can only undercount triggers.
- The full `run_loop` optimizer was therefore not completed. The head-to-head above
  replaced it.

Raw output: `results/social-media-report/comparison-2026-12-full-skill-list.json` and
`holdout-2026-12-full-skill-list.json`.

## 2. Helper scripts at each stage

Transcripts of the five September test runs show what the model did at each step.

| Step | Before | Now |
|---|---|---|
| 1. Identify platform, period, account | Judgment | Judgment. Now also asks for the account name; one old report was titled "Page". |
| 2. Read the exports | Hand-written pandas in every run | `scripts/prepare_data.py` |
| 3. Comparison window | Judgment | Computed by `prepare_data.py` (latest month against the two before) |
| 4. Compute metrics | Hand-written, different each run | `prepare_data.py`: totals, per-day rates, changes, engagement and click rates, daily values, peak day |
| 5. Benchmarks | Reference file | Reference file, re-sourced |
| 6. Assemble report data | Model read the 800-line template to learn the format | `references/example-report-data.json`, a complete worked example |
| 7. Render | `scripts/generate_report.py` | Same script, improved |
| 8. Check | Three different hand-written checks; one run had to install a library first | `scripts/verify_report.py` |

`prepare_data.py` reads its column names from `references/export-schemas.md`, so a
new column name is taught in one place. `verify_report.py` tests links, section sizes,
benchmark denominators, the writing rules, font embedding and page margins. Run on a
September report (eval 1b), it found the non-embedded arrow font.

## 3. Platform metric definitions

Checked on 23 December 2026. "Official" means read on the platform's own
documentation that day.

| Platform | Change | Date | Source |
|---|---|---|---|
| Facebook | Views replaced Impressions | Oct 2024 (dashboard), 15 Nov 2025 (API) | Official |
| Facebook | Viewers replaced Reach | Mid-2026 (API); 31 Oct 2026 in Business Suite | API official; Business Suite date from third-party reports |
| Facebook | Page likes retired; followers only | Undated | Official |
| Facebook | One Content Monetization program replaced in-stream ads, Reels ads and the bonus | 31 Aug 2025 | Official |
| Instagram | Views replaced Impressions and Plays | 21 Apr 2025 | Official |
| Instagram | Reposts reported as a separate metric | 3 Dec 2025 | Official |
| Instagram | Viewers introduced to replace Reach; Interactions recounted | 14 Dec 2026 | Official |
| YouTube | Shorts views count every play | 31 Mar 2025 | Official |
| YouTube | Views count from the first frame in every format; Engaged views is the stable measure | Announced 27 Aug 2026 | Official |
| YouTube | Views and watch time include TV co-viewers | 16 Nov 2026 | Official |
| YouTube | Impressions renamed Thumbnail impressions; Analytics renamed Insights | 2026 | Official |
| TikTok | Video views now labelled Post views; Reached audience now Total viewers | Undated | Third-party guides only |

Announced for 2027: YouTube removes "Views (Co-viewed)" from Advanced Mode in May
2027. No other metric change for 2027 was found on any platform.

The skill now tells Claude not to report a difference as growth or decline when the
compared periods fall on either side of one of these dates. The Instagram recount of
14 December 2026 affects the December 2026 report directly.

### Not confirmed

- **TikTok.** TikTok's help pages could not be opened from this environment. Its
  definitions in the skill come from 2026 third-party guides and are marked as such.
- **Export column headers.** No platform publishes them. The skill's lists are
  best-effort. The first real export will show any mismatch, and
  `prepare_data.py` reports each unmatched column.
- **Facebook "Content interactions".** Meta does not publish what it counts.

## 4. Benchmarks

| Issue found | Correction |
|---|---|
| Facebook 0.15% credited to Rival IQ | It is Socialinsider's 2025 average. Current figure: 0.13% (Q3 2026). |
| Facebook reach-based rate had no default | Buffer 2026: about 5.6% median, engagements ÷ reach |
| TikTok follower-based "2.0–2.7%" | Quid 2.01%; Socialinsider 2.50% (Q3 2026) |
| TikTok view-based 4.2% | That was 2025. Current: 3.90% (Q3 2026) |
| Click-rate rows for Facebook, Instagram, TikTok | Removed. The only published figures are for paid ads. |
| YouTube "4–6% average CTR" and view-duration thresholds | Removed. No source. YouTube's own statement (half of channels fall between 2% and 10%) is kept. |

## 5. Report template

| Change | Reason |
|---|---|
| Arrow font is embedded in the PDF | The up and down arrows used a font that was not embedded. Viewers without it, including some phone viewers, show an empty box. |
| Bottom-line paragraph opens the executive summary | The spec asked for one; the template had no place for it. |
| Per-day rate on its own smaller line in table cells | Cells read "12,401,581 total / 400,051.0/day ▼ -7.9%" on one line. |
| Takeaway printed above each chart in body text | It was a grey italic caption under the chart. |
| Sections continue on the same page when there is room | Pages one and two were half empty. |
| Waterfall chart shows value labels and a net-change bar | A test run dropped the chart as unreadable. |
| Writing rules added to the spec and enforced by the checker | Lead with the result; name the metric, period and comparison; 35 words a sentence at most; no filler. |

## 6. Tests

Three end-to-end runs on `claude-sonnet-5-6`, each following the updated skill from
the request to the final output.

| Test | Result |
|---|---|
| Facebook monthly report (eval 1) | 7-page PDF. Checker: 0 errors, 0 warnings. Scripts used at steps 2, 7 and 8. |
| Instagram report from an export with retired column names (eval 4) | 6-page PDF. Checker: 0 errors, 1 warning (short last page). Kept the export's labels, noted the current names and the 14 December recount, made no benchmark claim across denominators. |
| Quick answer, no PDF (eval 5) | Answered in the first sentence: views per day fell 7.9% from July, and 25 of 31 August days were below July's typical day. Built no PDF. |

Outputs are in `results/social-media-report/output-evals-2026-12/`.

The first two runs found gaps that were then fixed: derived rates and daily values
were still computed by hand, the waterfall chart was hard to read, a single-month
report printed "compared against" with nothing after it, and the checker passed a
nearly empty last page. Eval 1 shares its data with the worked example, so it tests
the pipeline and not original analysis; evals 4 and 5 do not share it.

These runs used a subagent given the skill folder, not the `claude -p` harness used
in September, so the results are not directly comparable with that round. Evals 2
(yearly) and 3 (TikTok) were not re-run.

## Ideas taken from other skills

| Source | What was used |
|---|---|
| Anthropic knowledge-work plugins, `validate-data` (Apache-2.0) | The pre-delivery checklist: denominators, matching periods, parts sum to the whole, no averaging of averages |
| Anthropic knowledge-work plugins, `performance-report` (Apache-2.0) | The shape of the executive summary and of a recommendation |
| `alirezarezvani/claude-skills`, `social-media-analyzer` (MIT) | The pattern of computing rates in a script from summed totals. Its fixed reach denominator and its zero-for-missing were not adopted. |
| Buffer, State of Social Media Engagement 2026 | The rule of naming the metric first in every statement |

No public skill was found with a column matcher or a PDF link and margin checker.
Both were written here.

## Open items

1. Upload `dist/social-media-report.skill`.
2. Run the first real export from each platform through `prepare_data.py` and add any
   unmatched column names to `references/export-schemas.md`.
3. Open TikTok's help pages in a browser and confirm the Post views and Total viewers
   definitions.
4. Re-check definitions and benchmarks in early 2027, when the annual benchmark
   reports are published.
