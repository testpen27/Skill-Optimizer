# Dated tells: vocabulary by era, retired patterns, per-model habits

Read this before treating any word list or typographic habit as current. Tells change with each model generation, so a word that was a giveaway in 2023 may say only that the text is from 2023 — or nothing at all, since human writing has been absorbing these habits since 2022.

Two rules follow. First, date the text before you flag its vocabulary: a 2024 draft full of 2024 words is unremarkable. Second, flag the literal word rather than its synonyms, and check the sense — "underscore" can mean a typographic mark or a film score, and "key" is an ordinary noun.

## Vocabulary by model era

From Wikipedia's *Signs of AI writing* (revision of 21 December 2026), which tracks which words peaked with which generation. One or two of these in a piece is coincidence. Many, repeatedly, in post-2022 text is among the stronger tells in the catalogue.

| Era | Words that peaked then |
|---|---|
| 2023 – mid-2024 (GPT-4) | additionally, boasts, bolstered, crucial, delve, emphasizing, enduring, garner, intricate/intricacies, interplay, key, landscape, meticulously, pivotal, underscore, tapestry, testament, valuable, vibrant |
| Mid-2024 – mid-2025 (GPT-4o) | align with, bolstered, crucial, emphasizing, enhance, enduring, fostering, highlighting, pivotal, showcasing, underscore, vibrant |
| Mid-2025 – mid-2026 (GPT-5) | emphasizing, enhance, highlighting, showcasing — plus the outlet-cataloguing vocabulary in tell 8 |
| Mid-2026 onward (labelled GPT-6 on the page) — **provisional** | challenge, clearer, dependable, echoed, foster, leverage, matters, multifaceted, practical, prioritize, quietly, steady, universally — with more periods and commas and shorter sentences held to about 8–20 words |

Notes that matter when applying this:

- *Delve* was the famous 2023 tell and dropped off sharply through 2025. Finding it now dates a text more than it identifies one.
- The vocabulary has shifted from ornamental adjectives toward notability-justifying phrasing, and then, from 2026, toward phrasing about what sources identify, list or establish (tells 3 and 8). An audit that only looks for *tapestry* and *vibrant* will miss current output entirely.
- The mid-2026 row is the weakest in the table. The page cites a single product-review site for it and tags that citation as a possibly unreliable source; a banner under the list says the page has no examples of 2026 vocabulary yet. Most of the words are everyday ones. Use the row to recognize a cluster, never to flag a word, and say that it is provisional if you cite it.
- The page removed *key* (as an adjective) from its main watch list in this revision, though it remains in the GPT-4 era list. It was always a poor single-word signal.
- Several supposedly retired words — *intricate*, *interplay*, *tapestry*, *testament* — are still reported in current output. Treat the table as a guide to peaks, not to extinction.
- Grok is idiosyncratic: pseudo-scientific vocabulary (*causal*, *empirical*, *correlate*) and still-heavy *underscore* as of 2026.

## Disclaimers by era

The page now dates the different ways a model hedges about its sources, which makes them one of the better tools for dating a text. Tell 3 in `tells.md` covers how to weigh them.

| Era | Shape | Typical wording |
|---|---|---|
| 2022–2023 | Knowledge-cutoff statements | "as of my last knowledge update", "up to my last training update" |
| 2023–2024 | Didactic disclaimers | "it's important to note", "it is crucial to differentiate", "may vary by jurisdiction" |
| 2024–2025 | Gap speculation | "while specific details are limited", "not widely documented", "in the provided search results", then what the missing fact "likely" is; "maintains a low profile" |
| Mid-2026 onward | Corrective framing | "should be treated as… rather than…", "does not by itself establish that…", "should not be confused with" |

The page says the last row is extremely uncommon, verging on unheard-of, in AI output before mid-2026, and that text containing it from before July 2026 is far less likely to be AI-generated. The ranges are the page's own and it calls its dates approximate: one of its "2024–2025" examples is from 2026, and older models stay in use for years.

## Retired or fading patterns

Useful for dating a text or auditing an archive, not for judging current output. The first three were moved to the page's historical list in its December 2026 revision, each with a date range. The page notes that many older models are still in use because they cost less or nothing, so every pattern here still turns up, only much less often.

- **Promotional and advertisement-like language** (2023–2025): *boasts a, vibrant, rich, profound, enhancing, showcasing, exemplifies, commitment to, natural beauty, nestled, in the heart of, groundbreaking, renowned, featuring, diverse array*. Older models could not hold a neutral tone and drifted into press-release or travel-guide prose even when asked for something encyclopedic. The page says the blatant version became less common from around 2024 and is no longer common in newer output unless the user asks for it. What remains is promotional *selection* (leading with awards, cataloguing coverage) in neutral-sounding prose; that is tells 7, 8 and 19, which are current.
- **Knowledge-cutoff statements** (2022–2023): "as of my last knowledge update", "up to my last training update", sometimes with the cutoff date. From fixed-cutoff models such as GPT-3.5 and GPT-4, which could not report on anything after their last training update and often said so.
- **Em dash overuse** (2022–September 2026): the page's reasoning is that vendors tuned the habit out and that the latest models, from September 2026, are increasingly hard-coded to avoid em dashes entirely. The exception it records is Claude, which a July 2026 study found still used more than professional writers. See tell 26, including the page's uncited claim that the suppression has flattened punctuation overall.
- **Gap-speculation disclaimers** (2024–2025): see the table above. Fading, not gone.
- **Didactic disclaimers** (2023–2024): "it's important to note", "it's worth noting", "may vary by jurisdiction". Common enough in early models that OpenAI's own GPT-4 documentation used them as examples of partial refusals. The page now files these as the oldest form of its hedging-disclaimer sign instead of as a separate historical indicator.
- **Section summaries and tidy conclusions**: "In summary", "Overall", "In conclusion", plus a restatement at the end of each paragraph. Wikipedia files these as characteristic of older models, still observed after 2024 but much less. They are also what school essays, executive summaries, and legal memos teach, so in those genres they are conventions rather than tells.
- **Prompt refusals**: an apology and an "as an AI language model" disclaimer before an alternative.
- **Abrupt cut-offs**: text stopping mid-generation at a token limit. Also caused by a mangled copy-paste.
- **Outdated access dates** on citations, older than the edit that added them. Newer tools rarely do this, and legitimate old access dates exist.
- **Elegant variation**: conspicuous synonym cycling for one referent across a passage — protagonist, main character, central figure — caused by older models' repetition penalties. Careful: writers taught to avoid repetition, including many educated outside English-speaking countries, do this naturally.

## Per-model habits

Models have distinct idiolects, so "sounds like AI" usually means "sounds like the model I use". Worth checking which one the user has in mind.

- **ChatGPT and Grok** lean harder on broader-context framing — the trend, the debate, the legacy. **Gemini and Claude** run more concise by default. Both statements come from the page's one worked comparison, which used late-2024 models (GPT-4o, Grok-Beta, Gemini 1.5 Pro, Claude 3.5 Sonnet), so treat them as a starting assumption about current versions and not as a measurement.
- **ChatGPT** is described by the page as *historically* the most widely used chatbot for Wikipedia edits, so it is a fair guess that the documented tells lean toward ChatGPT's habits. The mid-2026 corrective-framing disclaimers appear in examples disclosed as ChatGPT and as Claude output.
- **"Y rather than X"**: called a Grok habit in the page's September 2026 text, and a habit of recent LLM output generally in December.
- **Em dashes**: a July 2026 study found Claude the only current model using them more than professional human writers; ChatGPT used fewer by then, after deliberate tuning (GPT-5.1 is the version the page names). The page says the latest models, from September 2026, are increasingly hard-coded to avoid them altogether.
- **Curly quotes**: typical of ChatGPT and DeepSeek output, not of Claude or Gemini.
- **Copula avoidance** (tell 13): the page says it is observed in GPT and Gemini models.
- **Gemini** leaves two marks of its own when pasted: highlighted text in `<mark>` tags and bare bracketed number runs such as `[1, 2]` (tell 1).
- **Claude** has its own cluster of habits, catalogued as tell 24 in `tells.md`.

The page takes its model names and release dates from its own sources, including "GPT-5.6" for a July 2026 release and "GPT-6" for the mid-2026 vocabulary era, which do not obviously agree with each other. The eras are safer to rely on than the version labels.

## What this means for an audit

State the currency of what you flag. "Four instances of 2023-era vocabulary" and "four instances of current source-identification framing" are different findings about different texts, and a reader who can't tell them apart will over-read the first one.

Dating works in both directions. Travel-guide puffery, a stated knowledge cutoff, or a paragraph strung on em dashes suggests an older model or an older draft. Corrective-framing disclaimers and facts narrated as what a record "identifies" suggest 2026 output, and by the page's account are unlikely in AI text from before the middle of that year. If the text's known date and the era of its tells disagree, say so; that mismatch is itself worth a line in the audit.
