# Catalogue of tells

Tiered by signal strength. **Near-proof** tells identify a specific tool. **Strong** tells are rare in unassisted prose and carry the audit. **Moderate** tells are common in bad human writing too and count when they cluster. **Weak** tells prove nothing alone and should never lead.

Each entry carries a currency note. *Current* means observed in 2026 output. *Dated* means it marks older output and belongs in `dated.md`. *Community* means the entry comes from the community de-AI skills rather than Wikipedia's page, usually because it covers a genre Wikipedia does not. Where a note cites Wikipedia's page, it means the page as of its 21 December 2026 revision, which moved several signs to its historical list and gave them date ranges; `wikipedia-signs.md` has the full pass.

Before flagging anything, check two things: whether the pattern is a convention of the genre in front of you, and whether `human-signals.md` lists it as something not to flag.

## Contents

**Near-proof**
1. Tool markup and tracking fingerprints

**Strong**
2. Collaborative communication left in the deliverable
3. Hedging disclaimers about sources
4. Placeholders and unfilled templates
5. Fabricated specifics and citation integrity
6. Editorializing tail
7. Significance inflation
8. Notability padding and source-identification framing
9. Negative parallelism
10. Vague attribution
11. The faces-challenges template
12. Canned compliance assurance

**Moderate**
13. Copula avoidance
14. Vague association
15. Rule-of-three rhythm
16. Formatting by rule
17. Format-environment mismatch
18. List-where-prose-belongs
19. Stock section names
20. Definitional leads
21. Content-free both-sidesing
22. Staged run-ups and performed insight
23. One-line closers and negation chains
24. Claudish
25. Register inflation

**Weak**
26. Em dash frequency
27. Curly quotes and typography
28. Mechanical transitions
29. Individual vocabulary items
30. Cross-cutting: uniformity

---

## Near-proof

### 1. Tool markup and tracking fingerprints

*Current.* Chatbot-internal citation markers and tracking parameters pasted along with the text. Each belongs to one tool: OpenAI's `:contentReference[oaicite:N]`, `oai_citation` and `citeturn…` markers, and source chips such as "Wikipedia+1" trailing a sentence; Gemini's `[cite: 1]` and `[span_N](start_span)`; Grok's `<grok-card>` tags; DeepSeek's `【85†L261-269】`; Perplexity's `[web:1]` and `ppl-ai-file-upload` URLs; and `utm_source=openai`, `utm_source=chatgpt.com`, `utm_source=copilot.com`, `referrer=grok.com` on cited links. One marker has no known owner yet: `:::writing{variant="document" id="…"}`, also seen with `variant="standard"` or `variant="chat_message"` and sometimes without the leading colons.

Wikipedia's markup subpage added several since September 2026 that are worth knowing outside wikis too:

- Text wrapped in HTML `<mark>` tags, so that a phrase renders highlighted. This comes from pasting out of Gemini, apparently a leftover of its "double-check response" feature.
- Bare bracketed number runs such as `[1, 2]` or `[3, 12, 13]` with no reference list behind them, also from Gemini.
- A whole document wrapped in a fenced code block, often labelled with the target format (`` ```wikitext ``, `` ```markdown ``). The page calls this the most unambiguous Markdown sign of all.
- A whole document with its markup escaped (on Wikipedia, wrapped in `<nowiki>` tags), which means it was pasted in one piece from a rich-text source, most likely ChatGPT.
- Structured labels with the colon and the word after it missing, such as `[[Category people]]` for `[[Category:Living people]]`. The page calls this form a strong tell, because it comes from words being dropped in the copy and not from a typing slip.

**Why:** no human writes these. They come from the tool's own rendering layer.

**What it proves and doesn't:** that the tool touched this text. A tracking parameter on a citation shows the tool found the source, which is compatible with a human writing the prose. Say which, rather than letting one hit carry the whole audit. Three of the newer items prove less than the named markers do. Escaped markup shows the text was pasted whole from a rich-text source, which is not the same as showing a model wrote it. The dropped-colon labels are a strong tell in the page's words, not an unambiguous one. The bracketed number runs are the weakest item here, since numeric citation styles look the same; they count only when nothing in the document corresponds to the numbers.

**Fix:** delete the markup; strip the tracking parameter from the URL. Run `scripts/fingerprints.py` rather than scanning by eye, since Unicode private-use characters can hide some of these. The script covers `oai_citation`, the `citeturn…file…` form, `writing{variant=…}` without colons, `example.com/sourceN` and the drafting placeholders. It does not cover source chips such as "Wikipedia+1", `<mark>` tags, bare `[1, 2]` runs, code fences or escaped markup, which appear in ordinary text too; check those by eye.

---

## Strong

### 2. Collaborative communication left in the deliverable

*Current.* Text addressed to whoever ran the prompt, surviving into the finished piece. Three shapes:

- Wrappers: "Certainly! Here's a draft of your article", "I hope this helps", "Would you like me to expand on any of these points?" Also the wrapper that names the genre it was asked for, as in "here is a Wikipedia-style article".
- Advice: instructions, checklists, or coaching aimed at the requester rather than the reader. A draft article that pauses to tell the author what a page needs before submission; a report that explains how to present its own findings; a bio that advises on what to add once it's available.
- Hidden drafting notes: the same advice tucked where a reader won't see it but the file still carries it. On Wikipedia these are HTML comments; elsewhere look in document comments, speaker notes, code comments, alt text and metadata fields. Typical wording: "verify before publishing", "add a source once confirmed", "editor note", "drafting note", "submission note", "delete this section before submission", "source audit". They come inline, as a line before each heading, or as one large block at the top, and are often long, with their own subheadings and dividers.

**Why:** conclusive for AI involvement when present, though not proof about any particular person's honesty. The advice shape is easier to miss than the wrapper, because it reads as content until you notice it is talking to the wrong person. Wikipedia's page lists chatbot communication in HTML comments among the six most common signs in new AI text as of December 2026, and adds a second point: a note that survived into the published piece suggests the author did not act on it, or never saw it.

**Careful:** forms and templates ship with their own instructional comments ("add spouse if reliably sourced" in an infobox template, guidance text in a grant form). Check whether the note came with the template before counting it.

**Fix:** delete. If the advice contains a real requirement the piece should meet, hand it back to the author separately, and treat an unactioned "verify this" note as a list of claims to check.

### 3. Hedging disclaimers about sources

*Current in its newest form, with two dated ancestors.* The text draws attention to the limits of its own sources, or tells the reader how a claim ought to be taken. Wikipedia's page now splits this by era, and the era matters more here than for almost any other tell.

- **Mid-2026 onward: corrective framing.** The text instructs the reader on the status of a claim or a source. Three patterns, in the page's order of reliability:
  - a "rather than" contrast warning that something should be treated as speculative, traditional, symbolic or partial and not as definitive, verified or complete: "the account should be treated as family tradition rather than as documented history";
  - a caution that the available information does not establish a conclusion: "the listing does not by itself establish that the firm was active";
  - a disambiguation, "should not be confused with", which the page marks as less reliable than the other two.

  The page calls this pattern extremely uncommon, verging on unheard-of, in AI output before mid-2026, and says text containing it that predates July 2026 is far less likely to be AI-generated. It also lists these disclaimers among the six most common signs in new AI text as of December 2026. They often arrive fused to significance inflation (tell 7): a warning that a figure is not exact, followed by what the figure nonetheless "indicates".
- **2024–2025: gap speculation.** Retrieval-based models of those years announced that a search came up empty: "while specific details are limited", "not widely documented", "based on available information", "in the provided search results", often followed by a guess dressed as inference about what the missing information "likely" is. About people, the stock guess is that the subject "maintains a low profile" or "keeps personal details private". The page now dates this form to roughly 2024–2025, though one of its own examples is from 2026.
- **2023–2024: didactic disclaimers**, and **2022–2023: knowledge-cutoff statements** ("as of my last knowledge update"). Both are historical; see `dated.md`.

**Why:** the claim that something is undocumented is itself unverified, and the speculation that follows is invented. This is the tell that most often precedes a fabrication. The corrective framing is quieter but has the same root: the model is describing its own uncertainty about the sources, not anything the sources say.

**Careful:** the corrective framing is what careful scholarship sounds like. Historians, lawyers, auditors and systematic reviewers write "does not establish" and "should be read as" for a living, and Wikipedia's dating is a claim about wiki drafts, not about those genres. Count it when it is repeated, when it is attached to facts nobody would dispute, or when the caution leads straight into a claim of significance. A single, well-placed caveat in a methods section is not a finding.

**Fix:** state what the sources do not show, once, or cut the sentence. Never let a guess stand as a fact, and flag the surrounding claims for checking.

### 4. Placeholders and unfilled templates

*Current.* Slots the user never filled: `[Your Name]`, `[Describe the specific section]`, `[Year]`, parenthesized prompts such as "(Add your channel URL here)" and "(If available)", a claim followed by "Evidence to be supplied:" and a description of the evidence, and dates like `2026-xx-xx` in a citation's access date. In links, older tools left `INSERT_SOURCE_URL`-style strings, which Wikipedia's page now describes as historical; the current form is a made-up path on a reserved example domain, `example.com/source1`, `example.com/source2`. Comments suggesting that information be added later are covered under hidden drafting notes in tell 2.

**Why:** the model produced a fill-in-the-blank template and the user pasted it whole.

**Careful:** some document templates ship with their own bracketed prompts, and the bare address `example.com` is a legitimate placeholder in many of them. Check whether the placeholder came from the tool or from the form before flagging it.

**Fix:** delete or fill, and ask the author which.

### 5. Fabricated specifics and citation integrity

*Current.* Confident, precise, unverifiable detail: citations that look right but don't resolve, invalid ISBN checksums, DOIs that lead to unrelated papers, dead links absent from web archives, page-numbered citations to real books where the cited page says nothing of the kind, statistics with no source, quotations attributed to real people who never said them. A newer entry on Wikipedia's page is the complete citation with an incomplete link: author, title, date and publisher all present, but the link goes only to the site's home page and not to the item described.

**Why:** models generate the shape of evidence fluently. This is the tell with actual stakes — the others are aesthetic, this one is a correction or a retraction.

**Careful:** broken links and wrong-target citations also come from mangled copy-paste, institutional proxies, and editing-tool bugs. They are worth fixing either way. The home-page link is the weakest item in this entry: the page gives it one example and no statement of strength, and people cite a home page when a deep link has died. Treat it as a reason to check that the cited item exists.

**Fix:** never silently delete or "correct" these. Flag every one for verification, say explicitly which claims you could not confirm, and keep those flags in the output of a revision.

### 6. Editorializing tail

*Current.* A sentence states a fact, then appends a participial clause explaining what the fact means or represents.

> The bridge opened in 1932, **connecting the two boroughs and transforming commuter patterns across the region.**
> She published four novels in the decade, **cementing her reputation as a leading voice of the movement.**

Watch for: *highlighting, underscoring, reflecting, symbolizing, ensuring, contributing to, cultivating, fostering, encompassing, showcasing, enhancing.*

**Why:** the construction manufactures consequence without adding information, and the claim is usually unfalsifiable and unsourced. Retrieval-based models now attach these tails to a named real source, which makes them look attributed without being true.

**Fix:** cut at the comma. If the significance is real, it deserves its own sentence with evidence attached. Where a source is named, check whether the source said it.

### 7. Significance inflation

*Current, with dated vocabulary.* Every subject plays a vital role, serves as a testament, marks a turning point, leaves an indelible mark, reflects a broader shift, or is deeply rooted in something.

> Its architecture stands as a testament to the city's industrial heritage.
> This marked a watershed moment in the history of the sport.

Three current forms, from the December 2026 revision of Wikipedia's page:

- **Quiet inflation.** The subject "forms part of the wider history of" something, or its work "reflects the growing influence of" a trend. Also "this distinction matters because". No superlative anywhere, and the sentence still fits any subject.
- **Shaped the discussion.** The subject "has shaped conversations about", "contributed to wider discussions on" or "remained part of debates around" some neighbouring topics, usually three of them (see tell 15). The page gives this its own subsection.
- **The source as proof of importance.** As of mid-2026 the inflation is often fused to a hedging disclaimer (tell 3) or to a mention of how a source identifies the subject (tell 8): a place's continued appearance in old records "reflects its importance"; a figure "should not be treated as exact" but "indicates" how seriously something was taken.

**Why:** regression to the mean. Specific facts get smoothed into generic claims that would fit almost any subject. Swap the subject noun and the sentence still works; that substitutability is the diagnostic. Newer models do this more quietly than 2023 models did — less "the best", more "a key part of" — so calibrate to current output rather than to blatant superlatives.

**Dated relative:** blatant promotional language (*nestled in the heart of*, *rich cultural heritage*, *breathtaking*, *groundbreaking*, *commitment to*) is now on the page's historical list, dated 2023–2025. The page says the tone became less common from around 2024 and is no longer common in newer output unless the user asks for it, and that current AI text is "promotional" in what it chooses to include, such as awards, more than in its prose. See `dated.md`.

**Fix:** delete. Test by substitution.

### 8. Notability padding and source-identification framing

*Current, in two generations.* The text talks about its sources instead of its subject. Wikipedia's page now separates three shapes and dates two of them.

- **Outlet cataloguing** (most common in text from tools released mid-2025 to mid-2026). The text lists *what kind* of sources covered the subject instead of what they said: "independent coverage", "featured in regional media", "profiled in trade publications", "extensively documented across" a list of outlets. Still produced, but no longer the newest form.
- **Source-identification framing** (2026 onward, and one of the page's six most common signs as of December 2026). Each fact is narrated as something a record does: "the registry lists her as", "his institutional CV records that", "was identified by the directory as", "her professional profile lists". In long drafts it becomes a chain of "[outlet] reported on… the article identified him as…" sentences. The page says the emphasis is stilted and formulaic, and that the sign is stronger when the fact being "identified" is trivial or uncontested.
- **Online presence.** The subject "maintains an active social media presence" or "a strong digital presence". The page calls the wording particularly idiosyncratic to AI text and uncommon before about 2024.

("Written by a leading expert", listed here before, has been dropped from the page's watch list.)

**Why:** the model is trying to prove the subject deserves an entry rather than writing the entry, and it writes at arm's length from facts it has only met in a search result. The focus lands on the sources' characteristics rather than the subject's. Outside Wikipedia it shows up in bios, About pages, grant applications, and pitch decks.

**Careful:** attribution to a record is correct practice when a fact is contested, when the record is itself the subject (a legal filing, an archive study), or when sources disagree. The tell is attribution of things nobody would question, sentence after sentence. "Her university profile lists her as a professor of chemistry" is the tell; "she is a professor of chemistry" is the fix.

**Fix:** say what the coverage found, or cut it. A list of outlet types is not a claim. State uncontested facts directly and keep the citation as a citation.

### 9. Negative parallelism

*Current.* Three variants:

- *Not just X, but Y* — "it's not only a tool, it's a platform"
- *Not X, but Y* — the flat denial: "it's not a restaurant, it's an experience"
- *Y rather than X* — the reversal: "a bridge between the two systems rather than a replacement for either". Wikipedia's page described this in September 2026 as a Grok habit and now calls it particularly common in recent LLM output generally. It is also the usual carrier of the mid-2026 hedging disclaimers in tell 3.

Also appears split across sentences: "This does not mean every choice is equal. It means…" A milder relative in summaries of opinion gives every reviewer the same two-sided sentence: "praised the performances but questioned the pacing", over and over.

**Why:** the negative half names something nobody claimed, so the positive half sounds larger. Humans use "but" for real contrast.

**Fix:** assert the second half and drop the first.

**Careful:** one instance in persuasive copy is legitimate rhetoric. Flag at three or more, or when it appears in reference writing, documentation, or reportage, where it has no business.

### 10. Vague attribution

*Current, but under review.* Claims sourced to an unnamed collective: "some critics argue", "many experts believe", "observers note", "industry reports suggest", "described in scholarship", "media outlets have noted". Also counts when "several sources" turn out to be one or two, when plural "reviewers" or "scholars" are backed by one named person, and when "such as" introduces a list that is in fact everything the sources contain.

**Why:** the model needs a citation-shaped object and has none, so it produces the grammar of sourcing without the content. Distinct from a journalist's signposted anonymity.

**Currency:** Wikipedia's page now flags this section's examples as possibly outdated and says the sign should move to its historical list if no recent examples turn up. It still carries one example from July 2026. Keep flagging it, since the factual problem is the same whatever wrote it, but lean on it less as evidence about current models than on tells 3 and 8.

**Fix:** name the source or cut the claim. This is frequently where the piece's factual weak points are.

### 11. The faces-challenges template

*Current.* A section that opens "Despite its [positive traits], [subject] faces several challenges…", names generic obstacles, and closes on cautious optimism or speculation about future initiatives. Often paired with a "Future Prospects" or "Challenges and Legacy" heading.

**Why:** the tell is the rigid template, not the discussion of challenges. Real constraints described specifically are just content.

**Careful:** Wikipedia editors note this phrasing produces many false positives, because the shape is also taught in school and standard in consulting and grant writing. Weigh the whole template, not the phrase.

**Fix:** cut sections with no content; move grounded constraints into the body.

### 12. Canned compliance assurance

*Current.* A note attached to the work reassuring the reader that it follows the rules: "ensured the text adheres to the style guide", "refined for clarity, flow, and neutrality", "revised in compliance with your brief". Wikipedia documents this in edit summaries; the same habit appears in commit messages, pull request descriptions, cover emails, and submission notes.

**Why:** a human describing an edit is brief. When people cite a rule in a change note they are usually addressing someone ("please cite a source for this, see the style guide"), and otherwise they are vague and terse ("made the tone a bit more neutral"). The AI version is a lengthy justification that stacks generic improvements nobody bundles into one pass, and Wikipedia's page says the more assurances stacked in one note, the stronger the sign. Two related shapes: describing what was *not* changed — "preserved the original structure", "retained all citations" — which is natural for a model following instructions and odd for a person; and touting the sourcing — "expanded with sourced information", "added independent, reliable sources" — where a person would note the one source they added and move on. The page lists AI edit summaries among the six most common signs in new AI text as of December 2026.

**Fix:** replace with what actually changed, or delete.

---

## Moderate

### 13. Copula avoidance

*Current.* Simple *is*, *are*, and *has* replaced by fancier verbs: *serves as, stands as, functions as, operates as, represents, marks*; and the marketing set, *boasts, features, offers, maintains*. In an opening sentence, "refers to" treats the piece as being about the term rather than the thing.

More recent output uses longer versions that shade into vague association (tell 14): "ventured into politics as a candidate" for "was a candidate", "began his career as" for "was". Wikipedia's page says the pattern is observed in GPT and Gemini models and is particularly visible in AI copyedits, where a model asked to improve a text swaps out its plain verbs.

**Why:** measured, not impressionistic. Use of "is" and "are" dropped over 10% in academic writing from 2023, with a similar decline on Wikipedia, and one study found the words became rarer after a model was simply asked to revise a set of abstracts. It also runs directly against a human marker, so each instance costs the text twice.

**Currency:** the page now flags this section's examples (2023 and 2024) as possibly outdated, while its text describes the elaborate forms as recent. Treat the short forms as well established and the elaborate ones as the current shape.

**Fix:** *is*, *are*, *has*, *was*.

### 14. Vague association

*Current, and rising.* "Associated with", "in connection with", "linked to", "tied to" standing in for the actual relationship. "He was associated with the leadership of the company" hides whether he was the CEO, a board member, or a contractor. Often dressed with an adverb ("particularly associated with", "widely associated with") and repeated: Wikipedia's examples include drafts that use the construction four or five times in a few sentences.

**Why:** the model knows two things co-occur and does not know how.

**Weight:** the page's December 2026 revision names this among the six most common signs in new AI text. It stays in the moderate tier here because a single "associated with" is ordinary English and the page gives no statement of strength; what the page documents is repetition. Three or more in a short passage, or the phrase standing in for a relationship the sources state plainly, should be weighed like a strong tell.

**Fix:** name the relationship the source gives. If the source doesn't give one, keep the vague wording rather than inventing a role, and flag it.

### 15. Rule-of-three rhythm

*Current.* Triads as the default unit: three adjectives, three examples, three clauses, three bullets, repeatedly. A colon opening onto exactly three items is the most common shape.

**Why:** a real rhetorical device overused to the point of metronome. The tell is the consistency. It is a stronger signal in places where humans don't bother with flourishes, like a commit message or an edit summary. A current home for it is the "shaped the discussion" claim in tell 7, where the subject has prompted debate about three abstractions at once.

**Fix:** break the pattern, not the device. Make some lists two items, some four. Keep the triads that earn their rhythm.

### 16. Formatting by rule

*Current.* Bold applied mid-paragraph for emphasis rather than scanning, and to every repeated key term. Title Case On Ordinary Headings. Emoji as section markers. Bulleted lists where every item is a bold label, a colon, then a sentence. Headings whose only content is more headings. A heading at the top repeating the document's own title. Thin two-column tables that should be sentences.

**Why:** habits inherited from readmes, listicles, and sales decks, applied mechanically. The tell is decoration on every item, not decoration anywhere.

**Fix:** reserve bold for genuine scanning aids; sentence case unless house style says otherwise; convert label lists to prose when the labels carry no information.

### 17. Format-environment mismatch

*Current.* Markup that the destination doesn't render: raw `**bold**` or `##` headings in an email, a Word document, a CMS field, or a wiki; links written `[text](url)` where the destination has its own link syntax; `---` rules between sections; stray triple-backtick fences; heading levels that skip from the title straight to a sub-sub-heading.

**Why:** models emit Markdown by default because their instructions tell them to. Somebody pasted it somewhere Markdown is not the format. Wikipedia's page lists Markdown first among the most common signs in new AI text as of December 2026.

**Careful:** Markdown alone is weak. Developers, researchers, and anyone who lives in Slack, Discord, Obsidian, or GitHub write it by hand, and ordinary apps such as iOS Notes, Google Docs and Windows Notepad now accept it. The exception is a whole document wrapped in a fenced code block, which belongs under tell 1.

**Fix:** convert to the destination's formatting.

### 18. List-where-prose-belongs

*Current.* An argument fragmented into bullets that should have been three connected sentences. Bullets that are full paragraphs. Nesting two or three deep for simple material.

**Why:** lists are easy to generate and look organized, but they drop the connective reasoning between points, which is the argument.

**Fix:** convert to prose where items relate logically. Keep lists for enumerations, steps, and reference material.

### 19. Stock section names

*Current.* "Awards and recognition", "Challenges and Opportunities", "Impact and Legacy", "Key Takeaways" — the generic "X and Y" heading pattern, often over thin content.

**Why:** the template demands the section, so the section appears, and its contents are assembled to fill it.

**Fix:** cut sections with no material; name the remaining ones after what they contain.

### 20. Definitional leads

*Current.* The opening sentence defines the title as though it were a standalone entity: "Quarterly revenue analysis refers to…", "Team offsite planning is the process by which…".

**Why:** the model treats a document title as a term to gloss. Human writers start with the thing.

**Fix:** start with the content.

### 21. Content-free both-sidesing

*Current.* "While the technology offers significant benefits, it also presents notable challenges." "Critics and supporters alike have raised important points."

**Why:** models are tuned toward evenhandedness and produce its grammatical form even with nothing to balance. The sentence conveys nothing.

**Fix:** delete, or say what each side actually holds.

### 22. Staged run-ups and performed insight

*Community, current.* Announcing a point instead of making it: "Let's dive in", "Here's the thing", "Honestly?", "The real question is", "at its core", "what really matters". Also the version that argues with nobody: "This isn't about X", "To be clear, I'm not saying", "A tempting approach would be…", where the objection or alternative appears nowhere else.

**Why:** the run-up stages candor or depth; the phantom objection stages rigor. Neither adds a claim. Not on Wikipedia's page, because encyclopedic writing rarely offers the opportunity — these dominate blogs, LinkedIn, and essays.

**Fix:** delete the run-up and state the point. If the rejected alternative is one a reader would actually weigh, keep it and answer it properly.

### 23. One-line closers and negation chains

*Community, current.* A one-sentence paragraph restating the paragraph above it: "That's the real win." "Let that sink in." A row of fragments engineered as a drumroll: "No shortcuts. No magic. Just showing up." A reversal landed on a bare auxiliary: "The tool died; the data didn't."

**Why:** each asks the reader to pause on a claim instead of adding to it. One short sentence that carries a new fact is good writing; three same-shape beats in a row are a rhythm applied by rule.

**Fix:** cut the closer that repeats. Fold a chain of fragments into a sentence that states the claim. Keep the one that earns its emphasis.

### 24. Claudish

*Community, current, and relevant when auditing your own output.* A cluster of habits in current Claude prose:

- Colon-hinged sentences where the left side labels what the right side does: "The honest construction: …"
- Verbless fragments as paragraph openers: "Two things worth watching." "One caution."
- Stacked compression — a metaphor, a nominalized verb, and a packed phrase adjacent in one clause, so the reader decodes rather than reads.
- A tone of proving its reasoning rather than informing the reader: "the single most important correction", "that doesn't survive contact with the data".

**Why:** these are Claude's own defaults rather than generic LLM habits, and they are invisible if you are auditing with a ChatGPT-shaped checklist. Wikipedia's page notes that models have distinct idiolects; in its one worked comparison, of late-2024 models, Claude and Gemini ran more concise while ChatGPT and Grok leaned on broader-context framing.

**Fix:** fold the label into the sentence that does the work. Turn the fragment into a clause. Unpack one compressed unit per sentence.

### 25. Register inflation

*Current in shape, dated in vocabulary.* *Utilize* for use, *delve into* for examine, *leverage* for use, *navigate the complexities of*, *in today's rapidly evolving landscape*, *foster*, *robust*, *seamless*, *myriad*, *pivotal*, *comprehensive*.

**Why:** individually ordinary words. The tell is density plus mismatch with genre — "delve" in a doctoral thesis is unremarkable, "delve" in a text to a friend is not. Which words carry signal has changed with each model generation, so read `dated.md` before leaning on any list, and watch for the literal word rather than its synonyms.

**Fix:** plainer word, chosen against the register of the surrounding piece rather than from a blocklist.

---

## Weak

Use these only as corroboration. Never open an audit with one.

### 26. Em dash frequency

*Historical per Wikipedia (2022–September 2026), and model-dependent.* In its December 2026 revision Wikipedia's page moved em dash overuse to its historical indicators and dated it 2022 to September 2026. Its reasoning: vendors tuned the habit out (OpenAI's GPT-5.1 is the named case), a July 2026 study found Claude was the only current model using em dashes more than professional human writers while ChatGPT by then used fewer, and the latest models, from September 2026 on, have increasingly been found to be hard-coded not to use em dashes at all. The page adds that em dashes are still produced, because many people are not using the latest models.

So a heavy dash habit now points to older output or to Claude, and its absence points nowhere, which is exactly why it cannot carry an audit. What still means something: the dash used as an all-purpose connector several times a paragraph, replacing colons, parentheses, and commas indiscriminately, often with spaces around it. What means nothing: a dash used correctly.

The page also makes the inverse claim: that suppressing dashes has flattened punctuation generally, so that the newest output uses commas and periods more than human text does and little else, and that this "has become its own sign". The claim carries a citation-needed tag on the page. Record a long passage with no colons, semicolons, parentheses or dashes as an observation alongside uniformity (tell 30), not as evidence.

**Never** strip em dashes mechanically. Plenty of good writers love them, and de-dashed prose reads conspicuously de-dashed — which, if the page's claim holds, is now a tell of its own.

### 27. Curly quotes and typography

*Model-dependent.* ChatGPT and DeepSeek typically emit curly quotes and apostrophes, sometimes mixed inconsistently within one passage. Claude and Gemini typically do not.

This only matters where the authoring environment wouldn't produce them. Word, macOS, iOS, and most CMSs curl quotes for everyone, and Chicago style requires them.

### 28. Mechanical transitions

*Weak — demoted.* *Moreover, Furthermore, Additionally, However, That said, Notably, Importantly* at the head of sentences.

Wikipedia's page lists transition words in isolation among its ineffective indicators: only a few are genuinely AI-associated, and the habit has a long history in ordinary essay writing. Treat a pile of them as a clarity problem rather than as evidence.

**Diagnostic:** delete the transition. If the meaning is unchanged, it was filler. Cut the decorative ones, keep the load-bearing ones, and don't swap in different transitions.

### 29. Individual vocabulary items

*Weak, and dated.* *Delve, tapestry, boasts, testament, showcase, underscore, realm, landscape, journey, unlock, harness.* Single-word detection was always thin. Human writing is measurably converging on LLM style (Wikipedia's page now adds that this is slow and patchy, and that model output is not moving toward human writing in return), and each word's peak era has passed at a different time — see `dated.md`. Treat vocabulary as texture supporting a structural finding, never as evidence on its own.

The page's December 2026 revision adds a list for mid-2026 onward, made of plainer words: *challenge, clearer, dependable, echoed, foster, leverage, matters, multifaceted, practical, prioritize, quietly, steady, universally*. It rests on one source that the page itself tags as possibly unreliable, the page has no examples for it yet, and most of the words are too ordinary to flag one at a time. Do not cite it as established.

### 30. Cross-cutting: uniformity

*Weak as evidence, useful as an edit.* Paragraphs of near-identical length, sentences clustered around one length, every section the same depth, every example the same weight.

Human writing is lumpy. Writers over-attend to what interests them, run short when bored, digress, put a two-word sentence after a forty-word one.

**Careful:** Wikipedia's page lists "bland" or "robotic" prose among its ineffective indicators, because that impression is unreliable and is where confirmation bias does its work. Measured uniformity across a long piece is worth noting; a feeling that prose sounds robotic is not a finding. The page's weakly sourced note on mid-2026 output describes a specific version to measure: shorter sentences held inside a band of roughly 8 to 20 words, punctuated almost entirely with commas and periods (see tell 26). Count sentence lengths before saying so, and report it as an observation.

**Fix:** find the part the author cares about and let it run long. Cut the parts they don't. Uneven attention is what makes prose sound like a person.
