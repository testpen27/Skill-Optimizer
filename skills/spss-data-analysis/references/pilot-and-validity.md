# Pilot tests, reliability and validity

A pilot test checks the instrument before the main study. The analysis is a
`reliability` step in the plan; the judgement is below.

## Before computing

- Find out which items belong to which construct, the response scale, which
  items are negatively worded, and N. Never pool different constructs into
  one alpha.
- Reverse-code negative items (the plan's `reverse` list). A negative
  item-total correlation usually means this was missed.

## Judging the output

These are conventions, not laws. Say so, and follow the supervisor's or
faculty's cut-offs if given.

| Check | Flag when | Meaning |
|---|---|---|
| Alpha | below .70 | weak internal consistency |
| Alpha | above .95 | items may repeat each other |
| Corrected item-total *r* | below .30 | weak item |
| Item-total *r* | negative | check reverse coding first |
| Alpha if item deleted | clearly higher than alpha | candidate to revise |
| Sample | under 30 | estimates unstable |

Recommend keep, revise or drop for each flagged item, with the reason. Don't
drop an item for a tiny gain in alpha: it also removes content the construct
may need. With fewer than three items, report the inter-item correlation in
place of alpha-if-deleted.

## Validity

Alpha shows internal consistency only, not validity.

- **Content validity.** If expert ratings exist (relevance rated 1-4), the
  item-level index I-CVI is the share of experts rating 3 or 4. Look for at
  least .78 with six or more experts and 1.00 with three to five; the scale
  average S-CVI/Ave should reach .90. If there are no expert ratings, say
  content validity has not been shown yet.
- **Construct validity.** Exploratory factor analysis (`efa`) needs a
  main-study sample: about 100 cases at least and five per item, KMO of .60 or
  above, and a significant Bartlett's test. Don't run it on a pilot-sized
  sample; say why.
- **Convergent and discriminant validity** with AVE, composite reliability and
  HTMT come from CFA or PLS-SEM, which the scripts don't do.

## Reporting a pilot

1. Verdict in two lines: ready, or what to fix first.
2. Reliability table: construct, items, n, alpha.
3. Item-total table for each construct with a flagged item, and the
   recommendation.
4. One paragraph in past tense, APA style.
5. What to confirm with the supervisor, such as whether pilot respondents are
   excluded from the main study.
