# Model routing

Each step runs on a planned model. Steps marked **helper** go to a subagent
through the `Agent` tool with the `model` (and, where the harness accepts it,
`effort`) set as below. The session, on whatever model the user chose,
coordinates, talks to the user, runs the scripts and checks every helper's
output before anything is saved or shown as final.

The rule behind the plan: **scripts do everything that has one right answer**
(citations, quartiles, retractions, quote matching, counts, the workbook);
cheap models fetch; a careful model reads; **a different, stronger model checks
the reading**; the strongest judgment goes where one short answer spans many
papers.

## The plan

| Step | Runs on | Effort | Why this model |
|---|---|---|---|
| Intake, choosing the matrix, agreeing themes or concepts with the user | Session | — | A dialogue with the user |
| Fetching what the scripts cannot reach (full texts, Crossref records, Scimago pages) and saving it **unedited** to files | Helpers, `haiku`, about 10 items each, in parallel | low | Mechanical. The helper only saves; scripts parse, so a weak summary can never reach the matrix |
| Crossref check, retraction notices, Scimago quartile, quote and number checks, building the workbook | Scripts | — | Deterministic; no model |
| Reading each paper: verbatim quotes per column, the cells written from them, and the exhaustive `abstract_claims` and `caveats` lists (`prompts/reader.md`) | Helpers, `haiku`, 3 papers each, in parallel | medium | The bulk of the tokens, so the cheapest model. In a test on four papers its cells had no added, strengthened or wrong claims. Quotes and numbers are machine-checked against the saved text |
| Pairing overclaims: each abstract claim matched to a body quote that shows the paper reports less or something different, and the cell sentence to colour (`overclaim-pairing.md`) | Helpers, `sonnet`, 3 papers each; they see only the quotes and the cells, never the paper | high | Judgment on short input. Found all 5 real overclaims in the four-paper test, against 2 clean matches when Haiku paired them itself |
| Placing the flags and checking their quotes | Script `apply_overclaims.py` | — | A pair whose quote is not in the paper is dropped |
| Verifying every drafted cell and every overclaim pair against the quotes (the ABC check), in one call with two passes: verify, then argue against its own "keep" verdicts (`verifier-prompt.md`) | Helper, `opus`, about 10 papers each | high | Entailment judgment (hedges, scope, causal wording, added detail) is subtle. A different model from the drafter does not share its blind spots. Input is short (quotes + cells), so it stays cheap. The self-attack pass found a real error a plain verifier missed, and it removes doubtful overclaim flags |
| Synthesis paragraph; proposing themes (synthesis matrix) or concepts (concept matrix) | Helper, `opus` | high | Cross-paper judgment; short output; where quality shows most |
| Research-gap list for the Summary sheet: written from the verified limitation and methodology cells only (`gap-list.md`) | Helper, `sonnet` | high | Interpretation across rows, from short input. Every gap must name the papers it rests on, so a checker can test it |
| Checking the gap list: keep, narrow or cut each gap against the cells, including papers it does not cite | Helper, `opus`, a different helper from the writer | high | A gap is an absence claim; checking it needs the strongest reading and an independent model. The checker only removes or narrows |
| Synthesis-matrix cells and concept-matrix marks | Helpers, `sonnet`, 3 papers each | high | Same reading discipline: every cell or X carries a quote |
| Verifying synthesis cells / concept marks | Helper, `opus` | high | Same ABC check as the LRM |
| **Deep check, only if the user says yes** (`lrm.md`, step 9): rereading each whole paper against its row | Helper, `opus`, up to 3 papers each, never the one that verified | high | The verifier sees only quotes, so it cannot see a main result nobody quoted or a limit stated pages away |
| Looking at the built workbook, final report to the user | Session | — | The session owns what the user sees |

Reading is the bulk of the tokens, which is why it runs on the cheapest model;
matching, verification and synthesis are short, which is why Sonnet and Opus are
affordable there. No step uses Fable by default: Opus at high effort is enough
for a review matrix.

## The plan is fixed

Follow the table on every run, so results stay consistent and costs
predictable. If the user asks to change a step's model or to stop using
helpers, say so briefly and carry on with the plan; the table changes by
editing this file, not during a run.

**The one exception is moving a step up, and only after asking.** Ask when a
helper's output is clearly not good enough and a stronger model is the likely
fix: a reader whose quotes keep failing `check_evidence.py`, a reader that
returns cells without the paper's numbers, a verifier that passes a cell the
script then flags. Say which step, what went wrong and which model you
propose (`haiku` to `sonnet`, `sonnet` to `opus`, or `opus` to `fable` for
synthesis only), and wait for a yes. Never move a step down, never switch
without asking.

## Handing work to a helper

A helper cannot see the conversation. Its instructions are in `prompts/`; never
retype, shorten or rewrite them (they are the tested wording). Start each helper
with only this, using absolute paths:

> Read `<skill folder>/prompts/reader.md` and follow it exactly. Working
> folder: `<folder>`. Paper ids: tan2024, lee2023, omar2022.

| Helper | Prompt file | Model | Reads | Writes |
|---|---|---|---|---|
| Reader, 3 papers each | `reader.md` | `haiku` | `papers/` | `helper_out/<id>.json` |
| Pairing, 3 papers each | `pairing.md` | `sonnet` | `pairing_in/` | `pairing_out/<id>.json` |
| Verifier, about 10 papers each | `verifier.md` | `opus` | `verify_in/` | `verify_out/<id>.json` |
| Synthesis paragraph | `synthesis.md` | `opus` | `synth_in/` | `synth_out/synthesis.txt` |
| Gap writer | `gap_writer.md` | `sonnet` | `gaps_in/` | `gaps_out/gaps.json` |
| Gap checker (a different helper) | `gap_checker.md` | `opus` | `gaps_in/`, `gaps_out/` | `gaps_check/verdicts.json` |
| Deep checker, up to 3 papers each, only on request | `deep_check.md` | `opus` | `papers/`, `deep_in/` | `deep_out/<id>.json` |

The synthesis and gap helpers take no paper ids. If a helper cannot read the skill folder, copy
`prompts/` into the working folder first. `scripts/prepare_helper_inputs.py`
builds every `*_in/` folder. Helpers write their files and reply in one line;
scripts merge them, so nobody re-types a cell. Tell the user if a reader's reply
has a `note:` line (a paper with text aimed at AI readers).

The verifier gets only the cells, the quotes and the text around each quote, never the reader's reasoning. Run
independent batches in parallel. When a helper fails or returns nothing, look
for its files first (it may have finished writing), retry once on the same
model, then do that batch in the session and say so.

## When helpers run

**The rule is fixed. Count the papers and look at each paper's `source_basis`;
never count tokens or prices.**

| Papers | What runs |
|---|---|
| 1 full-text paper | The chat reads it itself with `prompts/reader.md` and checks the overclaims in the same pass. The `opus` verification still runs as a helper |
| 2 or more full-text papers | Reading helpers, pairing helpers, then the verification helper (and synthesis) |
| Abstract-only papers, any number | The chat reads them itself: an abstract is too short to repay a helper's start-up |

Verification never depends on the paper count: it always runs apart from the
reader, as a helper where there are helpers and as a separate pass where there
are none. A helper has its own model and workspace, so a chat on Sonnet, Opus or
Fable can have Haiku read while the paper text never fills the chat. A chat set
to Haiku would also run the conversation and the checks on Haiku, which is
untested: recommend Sonnet or Opus for the chat.

## Check for helpers first, and tell the user if there are none

Helpers need the `Agent` tool. If this session does not have it, or a first
helper call fails because helpers are unavailable, say this once, before
starting:

> This chat can't start helper agents, so every step runs on the model you
> picked for this chat, and the per-step models in this skill don't apply.
> The checks still run, as separate passes.

Then run every step in the session, in the same order and with the same prompt
files, and write the same output files (`helper_out/`, `pairing_out/`, `verify_out/`,
`gaps_check/` and so on), so the scripts work unchanged: save the text, collect quotes, draft, run `check_evidence.py`, then verify
each cell against its quotes as a **separate pass after all cells are drafted**,
reading the quotes again rather than recalling the paper.

Helpers are known to work in Claude Code (terminal, desktop Code area, and cloud
sessions, including from the mobile app). For ordinary claude.ai chat and Cowork
the documentation does not say, so check the tools instead of guessing.
