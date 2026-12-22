# Pairing overclaims (`sonnet`, `prompts/pairing.md`, quotes only)

An overclaim here means the abstract claims more than, or something different
from, what the body reports. The pairing helper decides this from quotes. It
never sees the paper, so it can only use what the reading helper quoted, and it
must not use outside knowledge.

## Input, per paper (built by the script)

```
{"abstract_claims": ["verbatim abstract sentences"],
 "body_quotes": {"caveats": [...], "results_evidence": [...], "discussion_evidence": [...]},
 "cell_sentences": [{"id": "results.2", "sentence": "..."}, ...]}
```

`cell_sentences` are the sentences of the paper's introduction, methodology,
theory, results and discussion cells (not limitations: those are already
caveats), split with
`split_sentences` in `scripts/common.py` (ids are `<column>.<number from 1>`).

## Running it

Build the inputs with `prepare_helper_inputs.py --kind pairing --out pairing_in/`
and start the helper with `prompts/pairing.md`.

The helper writes its reply to `pairing_out/<id>.json` and returns a one-line
status. Replies sometimes add text or correct themselves with a second JSON
object; `apply_overclaims.py` uses the last object that has an `overclaims` key.

## After the helper

```
python3 scripts/apply_overclaims.py lrm.json --from pairing_out/ --papers papers/
```

It drops a pair whose quote is not in the saved paper text, finds the cell
sentence to colour, keeps pairs without a usable sentence as notes on the
Summary sheet, and lists the `unsettled` claims there too. Then run
`check_evidence.py`, and let the `opus` verifier check each remaining pair: the
abstract's quote really claims more than the body's quote, and the coloured
sentence follows the body. A pair that is not a real overclaim is removed.

## What to expect (four papers, one run each)

All 5 real overclaims were flagged. About 5 of the 14 flags were doubtful
(typically an abstract that already hedges its claim), which is why the verifier
checks them and the hover note always shows both quotes. The doubtful flags are
a cost of recall; a missed overclaim is the worse error.
