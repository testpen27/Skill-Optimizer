# Literature review matrix (LRM)

One row per paper, on the `LRM` sheet of the project workbook (`Matrix.xlsx`,
named after the topic). Columns, left to right:

| Code | Type | Authors | Title | Introduction | Methodology | Theory | Results | Discussion | Limitations and future research | Quartile |
|---|---|---|---|---|---|---|---|---|---|---|

- **Code**: P01, P02 ... assigned by the script after sorting in APA 7 order
  (first author's family name, then initials; a single-author work before
  multi-author works; undated first). Adding a paper renumbers the codes, so
  nothing else may refer to a paper by its code: use the paper's `id` or DOI.
- **Type**: Quantitative, Qualitative, Mixed-methods or Theoretical/Review,
  from what the paper itself states.
- **Authors**: APA 7 names with the year, `Tan, A. B., & Lee, C. D. (2024)`.
  The script builds this from the `authors` list and `year`.
- **Title**: the paper title, then the journal, volume(issue), pages and DOI
  link, in APA 7 form. Write the title in sentence case (capital after a
  colon, keep proper nouns and acronyms); Crossref keeps the publisher's
  capitals, so do not copy a Title Case title as it is.
- **Limitations and future research**: only what the authors themselves state
  (their limitations and the future work they propose). "Not explicitly stated"
  if the paper says neither. The reviewer's own idea of what is missing goes in
  the gap list on the `Summary` sheet, never here.
- **Quartile**: the Scimago (SJR) quartile, with year and subject area.

There is no column for how a paper was obtained (free, paid, database): the
user already has the papers and tracks where they came from in their search
record. Do not add one.

## Steps

1. **Collect the papers.** Take what the user gives you. Every journal paper
   should have a DOI; ask for it if missing. For a paper given only by DOI or
   link, open its publisher or repository page: if the full text is free to read,
   save the page or PDF and read that; if not, read the abstract, set
   `source_basis` to "abstract only" and ask the user for the PDF. Thesis, preprint and conference
   papers get "N/A (thesis/preprint/conference)" as quartile.
2. **Start `lrm.json`.** Format at the top of `scripts/build_lrm.py`. Put the
   DOI in each paper, and a short stable `id` (`tufekci2013`). Authors are
   `"Family, I. I."` strings. Two papers by the same authors in the same year
   get the APA 7 a/b suffix automatically.
3. **Check the citations against Crossref.**
   ```
   python3 scripts/crossref_check.py lrm.json --apply --write
   ```
   `--apply` copies Crossref's authors, year, journal, volume, issue, pages and
   ISSN into the file and reports what changed; without it, mismatches are
   only reported. The title is never overwritten. If the sandbox blocks
   `api.crossref.org`, scrape `https://api.crossref.org/works/<doi>` with
   Firecrawl, save each result as `<doi with / replaced by _>.json` in a
   folder, and add `--offline <folder>`. If the tool puts its result in a file, copy
   that file, checking that the DOI inside is the right one: the folder may hold
   results of other fetches. An arXiv DOI (`10.48550/...`) is registered with
   DataCite, not Crossref: without network, fetch `https://api.datacite.org/dois/<doi>`
   instead and save it the same way.
   The same lookup reads the record's **retraction and correction notices**
   (Crossref's `updated-by` field, fed by the Retraction Watch database) into
   `notices`. A retracted paper gets a red code cell and a red "RETRACTED
   <date>" line in its Title cell; a correction or expression of concern gets
   an amber line. Tell the user straight away if a paper is retracted and let
   them decide what to do with it. No notice means none was found, not a
   guarantee: Retraction Watch is most complete for retractions and less so
   for corrections. Unless the user says otherwise, the row stays, marked red, and the
   scripts leave the paper out of the synthesis and the gap list, because its findings
   no longer count as evidence (`--keep-retracted` on both scripts puts it back).
   It also reports a **preprint whose published version exists**, and `--check`
   later warns when the same work is in the list twice. Ask the user which version
   to keep; never merge or drop one yourself. Until they answer, the row cites the
   version that was read, and the published one is named beside it. arXiv records
   often lack that link, so search the title once for a published version.
4. **Look up the quartile.** For each journal paper:
   ```
   python3 scripts/scimago_quartile.py --issn <issn> --year <publication year> --category "<user's field>"
   ```
   Paste the printed line into `quartile`. It uses the paper's publication
   year, so say that to the user (Scimago quartiles move between years). If
   the sandbox blocks scimagojr.com, scrape
   `https://www.scimagojr.com/journalsearch.php?q=<issn without hyphen>&tip=iss`
   to find the journal id, scrape the journal page it links to
   (`journalsearch.php?q=<id>&tip=sid&clean=0`), save it, and pass it with
   `--journal-page`. The answer follows this order: (1) the category that matches the user's
   field, as it is; (2) if the journal has none for that year, the journal's
   **best quartile that year with its category named and "not in <field>"**,
   for example `Q1 (SJR 2025, Health Informatics; not in Education)`, so a
   reader sees at once that it is not the user's field; (3) `Unranked/Unavailable`
   only when Scimago has no such journal or no quartile that year; (4)
   `Unavailable (Scimago page not retrieved)` when the page could not be
   fetched: a failed lookup, never a ranking. Save a fetched page by copying the
   stored tool result with a script, never by retyping it, and check that
   `scimago_quartile.py --json` parses it.
5. **Read each paper, quotes first** (`reading-and-writing.md`). Save each text to
   `papers/<id>.txt` with `extract_text.py` and deal with its NOTE lines. Readers
   (`haiku`, 3 papers each, `prompts/reader.md`) write `helper_out/<id>.json`:
   ```
   python3 scripts/merge_papers.py lrm.json --from helper_out/
   python3 scripts/check_evidence.py lrm.json --papers papers --write
   ```
   The merge updates only the reading fields, so the Crossref-checked citation and
   the quartile survive. Fix every ERROR: add the verbatim quote if the paper
   states it, cut or narrow the cell if it does not. Results quoted from the
   abstract go back to a reader. A WARN that a group ("in men") is missing before a
   number usually means a real error: look at the passage and fix the cell. Then the overclaim pairing (`sonnet`,
   `overclaim-pairing.md`):
   ```
   python3 scripts/prepare_helper_inputs.py lrm.json --kind pairing --out pairing_in/
   python3 scripts/apply_overclaims.py lrm.json --from pairing_out/ --papers papers
   ```
   With one paper, or abstracts only, the chat reads and pairs by itself.
6. **Verify** (`opus`, `verifier-prompt.md`): every sentence against its quotes.
   ```
   python3 scripts/prepare_helper_inputs.py lrm.json --kind verify --out verify_in/ --papers papers
   python3 scripts/apply_verdicts.py lrm.json --from verify_out/ --narrow trim --papers papers
   python3 scripts/check_evidence.py lrm.json --papers papers --write
   ```
   Cuts remove the sentence, a narrow removes only the words the verifier named, and
   a rewording puts back the paper's own hedge or limit. Reread each sentence the
   script lists, fix by hand any rewording it refused, and settle every "CHECK THE
   GROUP" line from the paper before going on. Only then draft the table in
   chat for the user (same columns), so they can correct it before the workbook
   is built; go straight on if nobody can answer.
7. **Synthesis paragraph and gap list**, both from the verified rows.
   The paragraph (`opus`, `prompts/synthesis.md`) covers recurring theories,
   dominant methods, quartile balance and what the findings agree or differ on; it
   is the reviewer's synthesis, not any paper's claim, and holds no gaps:
   ```
   python3 scripts/prepare_helper_inputs.py lrm.json --kind synthesis --out synth_in/
   python3 scripts/apply_gaps.py lrm.json --synthesis synth_out/synthesis.txt
   ```
   The gap list (`gap-list.md`): a `sonnet` helper writes 3 to 8 gaps, a separate
   `opus` helper keeps, narrows or cuts each, and `apply_gaps.py` writes them. The
   `Summary` sheet shows them as the reviewer's reading of this set of papers.
8. **Build and look.**
   ```
   python3 scripts/build_lrm.py lrm.json --check
   python3 scripts/build_lrm.py lrm.json --out "<folder>/Matrix.xlsx"
   ```
   `--check` refuses a bad quartile or type label and warns about long
   cells, first-person wording, repeated openers, retracted papers and the same
   work entered twice (a preprint and its published version). The
   workbook has a `Summary` sheet (field, years, counts, the Crossref status of
   each paper, retraction notices, what each paper was read from, the synthesis
   paragraph and the gap list) and the `LRM` sheet, with a frozen header and
   filters. If the user asks where a cell comes from, answer from that paper's
   `evidence` in `lrm.json`: the quote, its section and its page. If
   the `xlsx` skill's `recalc.py` is available, run it on the file so the
   formula cells (the counts on `Summary`) carry values for previewers. Render
   or open the `LRM` sheet and look at it before sharing. If the paper list
   changes, rebuild the draft and the workbook together; the build replaces the
   `Summary` and `LRM` sheets and keeps any other sheets.
9. **Offer the deep check, once, after the workbook is shared.** Offer it only for
   the LRM, and only when at least one paper was read in full. Use a question card
   if the session has a tool for asking the user a question (`AskUserQuestion`);
   otherwise end the message with the question on its own line:

   > Do you want a deep check? A stronger model rereads each full paper against
   > its row and corrects what it can prove. It takes a few more minutes and
   > uses roughly half as much again as building the matrix did.

   Without helpers (no `Agent` tool) write "I reread" instead of "A stronger model
   rereads": it is then a second reading by the same model.
   The two choices are "Yes, run it" and "No, keep it as it is". Wait for the answer:
   **never run it unasked**, and never ask again after a no. If the user asked for it
   from the start, run it after step 7 and skip the offer.
   ```
   python3 scripts/prepare_helper_inputs.py lrm.json --kind deep --out deep_in/ --papers papers
   python3 scripts/apply_deep_check.py lrm.json --from deep_out/ --papers papers
   python3 scripts/check_evidence.py lrm.json --papers papers --write
   ```
   Between the first two commands, start the helper (`opus`, up to 3 papers each,
   `prompts/deep_check.md`; never the helper that verified the rows). The script applies a
   correction only if its quotes are in the paper and its words and numbers come from
   them. Settle each REFUSED line from the paper yourself. Its last line says whether the
   synthesis, the gap list or neither must be written again (step 7); then rebuild. Results
   cells may pass the 60-word aim after a deep check (up to about 90): leave them.
   Tell the user what changed: each major correction (before and after), the number
   of minor ones, and every "paper conflict", where the paper contradicts itself.
   A deep check finds more, not everything: never call the matrix error-free.

## What the workbook states about itself

The `Summary` sheet says how many citations were checked against Crossref and
which were not, lists any retraction or correction notices, shows what each
row was read from (full text, partial or abstract only, and any scanned pages or
tables that could not be read), counts the papers
whose abstract claims more than their body (those words appear in dark-yellow
text in the LRM, with a hover note quoting both), and says that
quartiles are SJR quartiles for the year and subject area shown, not Web of
Science (JCR) quartiles. If the user's faculty asks for JCR
quartiles, say that this skill checks SJR only. Do not edit
the numbers by hand; fix `lrm.json` and rebuild. The DOI is shown as text in
the Title cell (a cell hyperlink would flatten the italic journal name).
