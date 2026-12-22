# Verification helper (`opus`, `prompts/verifier.md`)

One helper does the whole check, in **one call with two passes**: it verifies
every sentence against the quotes, then attacks its own "keep" verdicts. There
is no separate challenger step. Measured on four papers
(`results/2026-11-26-overclaim-pipeline-and-verifier-test/`):

- Planted errors, blatant (20) and subtle (48, such as a dropped qualifier or a
  number moved to the wrong group): the combined call and a plain Opus verifier
  caught the same ones (98 percent of the subtle ones, both). One subtle error
  was missed by every run: a qualifier dropped from a theory sentence
  ("prospective teacher knowledge" became "teacher knowledge").
- One real, unplanted error (a sub-result stretched to the whole): the
  combined call found it in 6 of 6 runs, the plain verifier in 1 of 5.
- Cost: about 27 percent more output than the plain verifier, and about half the
  price of verifying and then challenging in a second call.

## Input

One JSON object per paper, built by the script, and nothing else about the paper:

```
{"sentences":[{"id":"methodology.1","sentence":"..."}],
 "quotes":{"introduction":["..."],"theory":["..."],"methodology":[{"q":"...","context":"before [QUOTE] after"}],
           "results":[{"q":"...","context":"..."}],"discussion":[...],"limitations":[...]},
 "hints":[{"id":"results.4","hint":"the paper says \"in men\" just before this number"}],
 "overclaims":[{"id":"overclaim.1","field":"results","abstract":"...","body":"...","cell_text":"..."}]}
```

`context` is the paper's text around the quote. A quote can be exact and the row
still false when the limit sits in the next sentence ("a stronger effect was
observed in men"); in a full-text audit both major errors were of that kind, and
a verifier without context missed them. `hints` names a sentence whose number
follows a group ("in men") that the sentence leaves out.

About 10 papers per helper. Never include the reader's reasoning.

## Running it

Build the inputs with `prepare_helper_inputs.py --kind verify --out verify_in/ --papers papers`
and start the helper with `prompts/verifier.md` (`model-routing.md` says how).
It writes `verify_out/<id>.json`. Then:

```
python3 scripts/apply_verdicts.py lrm.json --from verify_out/ --narrow trim --papers papers
```

Verdicts: **keep**; **cut** (the sentence goes); **narrow** (the named words go);
**reword** (the paper's own strength or limit is put back: "lowered" becomes "was
associated with lower"). The script applies a rewording only if every content word
and number is in the paper's quotes, their context or the sentence itself, and
lists the ones it refuses for you to fix by hand. A `cut` on an overclaim removes its yellow flag. The quotes the verifier cites
for each kept sentence go to the workbook's Evidence sheet.

## What to expect

About one sentence in ten gets "narrow" or "cut" (9 and 13 of 116 in two runs on
eight papers). Some are real slips (a dropped hedge, a finding stretched), others
are true but not quoted. Both are trimmed to what the quotes show. Do not argue one back to "keep" without a quote.
A much higher share means the reader did not quote what it wrote: send that paper
back to a reader once.
