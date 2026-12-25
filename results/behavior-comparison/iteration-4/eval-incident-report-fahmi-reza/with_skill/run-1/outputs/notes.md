# Working log (rev1, 25 December 2026)

## Sources actually read
- Full text (Firecrawl scrape): Government of Malaysia v Heidy Quah [2026] 3 MLRA 350, https://www.elaw.my/JE/01/JE_2026_9.html. Read the headnote, cases list and the passages cited, not every paragraph.
- Search excerpts and search-tool summaries only (Firecrawl search, WebSearch): everything else, including all news, NGO, law-firm and journal-listing sources.
- No judgment in the Fahmi Reza prosecution was read.
- Books (Habermas 1989; Siebert et al. 1956) cited from general knowledge, not opened in this run.
- Shreya Singhal: relied on as discussed in Quah. Citation AIR 2015 SC 1523 is from the Quah cases list.

## Access problems
- NIK's COM741 project files, Mkini model draft and Lexis downloads: not available.
- Firecrawl credits ran out after the first searches and one scrape.
- WebFetch could not resolve the news sites and Wikipedia (network allow-list), so no news page was opened.

## Could not be verified
- See "Still to verify" in draft.md.
- Charge wording: reports differ between "false" and "offensive".
- Pages of the reference URLs were not opened; some dates come from the URL or search summary.
- "Malicious Communications Act 1988, c. 27" and the Act 91 / Act 588 numbers: chapter and Act 91 numbers from general knowledge.

## Word count
Body prose (excluding headings, tables, table titles and notes, references): about 3,830. With headings and tables: about 4,275. Application (section 5): about 2,290.

## check_format.py output (exact)
```
34 references checked, 3 tables.
PASS: format OK
```

## Examiner self-review (1-5)
Issues 4; law accuracy/pinpoints 3 (no Fahmi judgment); Application depth 4; relatable cases 4; theory/comparison 4; verdict 4; structure/format 4. The criterion below 4 cannot be fixed without the judgment at [2020] 7 MLJ 399.

## Skill points unclear or not followed
- "Incident report" versus case report: the user asked for an incident report, but judgments exist. Used the incident layout (Background and Timeline; Current Status) with court reasoning in 5.1.
- Issues "tied to the court's leave questions or grounds": not possible without the judgment.
- Pinpoints for every statement about a judgment: none for Fahmi Reza, Sivarasa, Pung Chen Choon, Azmi Sharom, Syarul Ema.
- "Earlier cases ... check the judgment's list of cases referred to": not possible.
- Earlier cases must predate "the judgment under study": there are three; used dates before the 2018 verdict.
- No rule for subsequent convictions of the target, or for later law (Quah, 2025 amendment) beyond "Implications"; placed in 5.3.
- The build script only keeps a table title with its table if there is no blank line between them, and does not keep table rows together; set keep-with-next on rows with a small post-processing step. The title page says "ILAC Case Analysis", following the appendix command.
- Template numbers 5.2 as the minority; with no dissent, sections are 5.1 to 5.3.
- Saving to a claude/ project folder: the output folder was used.
