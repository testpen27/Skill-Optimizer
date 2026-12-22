# Research gaps (Summary sheet)

Two different things, kept apart:

- **The LRM column "Limitations and future research"** is what the authors of
  each paper say: their stated limitations and the future work they propose.
  It is read like every other column (`reading-and-writing.md`): the `haiku`
  reader quotes it, the cell is written only from the quotes, the script checks
  the quotes, the `opus` verifier checks the sentences. A paper that states
  neither prints "Not explicitly stated". Discussion keeps the authors'
  conclusion and implications; limitations go in this column only.
- **The gap list on the Summary sheet** is the reviewer's reading across the
  papers. It is interpretation, so it is labelled that way in the workbook. It
  is written by a `sonnet` helper and checked by a separate `opus` helper.

The gap list is always scoped to the papers in the matrix. "Among these 12
papers, none follows pupils beyond one school year" is a finding about the set;
"nobody has studied this" is a claim about the whole literature that a set of
papers can never prove. The build warns about wording that sounds like the
latter.

## What the writer sees

Never the papers. One call for the whole set (split into batches of about 25
papers if the set is larger), with:

```
{"title": "<the user's research title or aim>",
 "papers": [{"id": "tan2024", "year": 2024, "type": "Quantitative",
             "methodology": "<the methodology cell>",
             "limitations": "<the verified limitations cell>"}]}
```

Pass only cells that passed `check_evidence.py` and the verifier.

## Running it

```
python3 scripts/prepare_helper_inputs.py lrm.json --kind gaps --out gaps_in/ --title "<research title>"
```

Start the writer (`sonnet`) with `prompts/gap_writer.md`, then a different helper
as the checker (`opus`) with `prompts/gap_checker.md`. They write
`gaps_out/gaps.json` and `gaps_check/verdicts.json`.
The main rules in those prompts: every gap is scoped to this set and names its
papers, is visible in the cells, holds one limitation or one call for work, and
explains nothing. Then:

```
python3 scripts/apply_gaps.py lrm.json --gaps gaps_out/gaps.json --verdicts gaps_check/verdicts.json
```

`apply_gaps.py` writes only what the checker kept or narrowed, drops any paper
id that is not in `lrm.json`, and refuses to write without verdicts.

## What to expect and what it cannot do

The checker can only keep, narrow or cut. It cannot add a gap the writer missed,
so the list can be thin. If the user wants a deeper list, say so and offer a
second pass with `opus` as the writer (and a separate `opus` check), at higher
cost. The list is a set of proposals for the user to judge against their own
study, not a finding.
