# Wikipedia:Signs of AI Writing — Full Summary

**Source:** https://en.wikipedia.org/wiki/Wikipedia:Signs_of_AI_writing
**Type:** Advice page from WikiProject AI Cleanup — explicitly **not** a Wikipedia policy or guideline. Shortcuts: `WP:AISIGNS`, `WP:AITELLS`, `WP:LLMSIGNS`. "Wikipedia:AI writing" redirects here. The sibling page on AI-written talk and discussion comments is now titled `Wikipedia:Signs of AI use in comments` (formerly `Wikipedia:Signs of AI-generated comments`), and there is now also a mainspace encyclopedia article, "Signs of AI writing", about this page.
**Basis for this document:** the full wikitext of revision 1392723742 (21 December 2026), retrieved 2026-12-22, read section by section against the previously summarized revision 1374292905 (11 September 2026). Since September the page has been reorganized. The **Style** and **Markup** material now lives on two subpages, `Wikipedia:Signs of AI writing/Style` and `Wikipedia:Signs of AI writing/Markup`, and the main page keeps only a short bullet summary of each. Both subpages were read from their wikitext on 2026-12-22 and are summarized in place below, so this remains a complete structural pass: every section and subsection of the main page and of both subpages is represented, in the page's current order. A list of what changed since September closes the document.

Per copyright caution, the page's many real, multi-sentence **illustrative examples** (pulled from actual Wikipedia edit diffs, talk comments, and drafts) are described or paraphrased here rather than quoted at length; "words to watch" lists (short functional word lists, not prose) are reproduced directly since they're the essay's core reference tool.

One thing is deliberately left out. The current wikitext contains a block that is hidden from readers (zero font size, positioned off-screen, marked `aria-hidden`) describing a spoof sign, "Avoidance of penguin comparisons". It is not part of the page as displayed and is not a real indicator; it looks like a trap for automated copies of the page. Do not treat it as a tell.

---

## Lead / Purpose

The page is a field guide to detect **undisclosed AI-generated content on Wikipedia**, built from real examples pulled from articles, drafts, comments, and other content. It explicitly cautions that:

- Not all text with these signs is AI-generated — LLMs are trained on human writing (including Wikipedia itself), and many of the same patterns show up in editorials, blogs, and fan fiction. A footnote adds that the guide is less useful for anything that is not informational writing, and that fiction has its own tells that are not listed.
- The list is **descriptive, not prescriptive** — it's observations, not house style rules (style rules belong in the Manual of Style, not here).
- **These are signs of a possible problem, not the problem itself.** Superficial issues (excess boldface, broken markup, citation quirks) can be easy to fix but may point to deeper, more serious policy risks (fabrication, undisclosed paid editing, etc.). The guide explicitly warns: don't just fix the surface signs and consider the matter closed — that can make the underlying problem *harder* to detect.
- Wikipedia's speedy-deletion criterion `G15` (now titled "Unambiguously LLM-generated pages") covers only the most objective signs; the rest of what's on this page is **not sufficient on its own** for speedy deletion.

New since September, the lead ends with a currency statement: **as of December 2026, the most common signs of newly AI-generated text on Wikipedia** (besides the unambiguous indicators) are Markdown, AI edit summaries, hedging disclaimers about source availability and usage, vague expression of connection or association, undue emphasis on identification in primary or tertiary sources, and chatbot communication left in HTML comments. The August 2026 banner asking for the page to be updated for the most recent models is gone.

## Caveats

### AI detection tools (`WP:AIDETECTION`, `WP:AIDETECTOR`)
Don't rely solely on detectors like GPTZero or Pangram — they beat random chance but have real error rates, and are vulnerable to paraphrasing, formatting/spacing changes, and models they weren't trained to recognize. A detector flagging text as AI-written is explicitly **not** a valid reason for G15 speedy deletion.

### Your detection ability (`WP:AIDETECTIVE`, `WP:LLMDETECTIVE`)
Human judgment alone is unreliable too. The section now points to a companion essay, `Wikipedia:Don't be quick to assume that text is AI-generated`.
- One 2025 study found human ability to tell LLM text from human text was no better than chance.
- Another (on German theses) found ~57% recognition of AI text and ~64% of human text — barely better than a coin flip.
- A 2025 preprint is now reported differently from September: a subset of "expert" annotators correctly identified **90% of AI-generated text and misidentified 3.3% of human-written text** as AI-generated, while participants who used LLMs little did only slightly better than chance in both directions. The earlier gloss, that an expert flagging ten pages will average about one false positive, has been removed.
- Human speech and writing are being influenced by LLM style (shown in podcasts and spoken language as well as text), so the two are becoming more similar. The page now adds that this is a lagging and patchwork process and that **the reverse is not true: LLM output is not becoming more like human writing.**
- The September remark that writers may consciously adjust their style to avoid AI accusations has been removed.
- The page links to a self-test: `Wikipedia:AI or not quiz`.

---

## Content
*(Shortcuts: `WP:AIWTW`, `WP:AI-ISM`, `WP:LLMISM`)*

Framing: LLMs statistically "regress to the mean" — they favor the most statistically common phrasing/fact across many cases, so specific, unusual, nuanced details get smoothed into generic, positive-sounding descriptions (e.g., a specific historical achievement becomes a vague "revolutionary titan of industry"). The page now adds a second cause: most LLM tools go through a further round of adjustment, reinforcement learning from human feedback, which tailors output toward the most broadly palatable prose. This loss of specificity, paired with inflated generic praise, is a core detectable signature.

### Undue emphasis on significance, legacy, and broader trends (`WP:AILEGACY`, `WP:AITREND`)
> **Words to watch:** *stands/serves as, is a testament/reminder, a crucial/pivotal/vital/significant/key role/moment, underscores/highlights its importance/significance, reflects broader, symbolizing its ongoing/enduring/lasting, contributing to the, setting the stage for, marking/shaping the, represents/marks a shift, key turning point, evolving landscape, focal point, indelible mark, deeply rooted, forms part of the wider, distinction [matters/is important] because*

LLM text puffs up a subject's importance by adding statements about how arbitrary aspects of the topic represent or contribute to something broader, and it does so from a distinct, easily identified repertoire. Sometimes a hedging preamble concedes that the topic is minor before insisting on its significance anyway. The examples are now grouped by date. The 2024–2025 group is unchanged (a statistics institute's founding described as "marking a pivotal moment"; a Cameroonian town's roads "solidifying its role as a regional hub"; an etymology note framed as reflecting an "enduring legacy"; an obscure aircraft engine that "saw only limited application" yet "contributes to the broader history" of aviation). New October and November 2026 examples are quieter: a traditional office said to form "part of the wider history" of women's political participation, a social media personality's work said to reflect "the growing influence" of regional personalities, and references in medieval writers "providing evidence of the … social significance" of traditional dress. Also still noted for biology articles: over-emphasizing a species' connection to its ecosystem, or belaboring a conservation status that is unknown.

New: **as of mid-2026, LLMs frequently attach these statements to hedging disclaimers or to mentions of identification in sources** (both described below), editorializing about how a particular fact, or a subject's mere appearance in a source, signifies importance. The examples are a sentence saying that a place's continued appearance in ancient itineraries "reflects the importance" of the location, and one that first warns a figure should not be treated as an exact census and then says the episode "indicates" how seriously a threat was regarded.

#### Claims that a topic has influenced discussions about related topics (`WP:ITSHAPESDISCUSSIONS`)
> **Words to watch:** *has/have shaped conversations/discussions/debate about*

Split out as its own subsection since September. Chatbots situate a subject amid broader "debates", or note its involvement "in public discussions" about other topics. These claims often follow the rule of three: "this has started discussions about X, Y, and Z". The examples are the 2025 article on a "deadbot" service (which "generated debate", "shaped emerging policy discussions" and "prompted broader reflection", each time about a triad of abstractions) and a November 2026 draft biography whose subject "contributed to wider discussions" and whose articles "remained part of debates" in later decades.

### Undue emphasis on notability, attribution, and media coverage (`WP:OVERATTRIBUTION`, `WP:AIATTR`)
> **Words to watch:** *independent coverage, local/regional/national/[country name] media outlets, music/business/tech outlets, trade publications, cited/featured/profiled in*

Renamed from "Canned emphasis on…". LLMs try to prove notability by hitting readers over the head with claims of it, cataloguing *what kind* of sources covered a subject rather than summarizing what the sources say, and often misattributing their own superficial analysis to the source. **The page now dates this: it is most common in text from AI tools released from mid-2025 to mid-2026** (September's wording was "2025 or later"). It remains distinct from ordinary press-release language because the focus lands on the sources' own characteristics (contents, availability in public searching, classification) rather than on the subject. LLMs asked for a Wikipedia article also echo the notability guideline's own wording, such as "independent coverage", as if the context between the edit and its justification had collapsed; a footnote compares this to the way Claude's reasoning can seem to leak into its conversational output. The phrase "written by a leading expert" has been dropped from the watch list, and the "active social media presence" material has moved to its own subsection below. Examples from 2025 include a biography listing the magazines its subject was "featured in" and a restaurant "mentioned in" news coverage through a reference that did not exist; a November 2026 draft says its subject's journey has "been extensively documented across" a list of eight national and regional outlets.

#### Undue emphasis on identification by primary or tertiary sources (`WP:AIDENTIFY`, `WP:AIIDENTIFY`)
> **Words to watch:** *Databases/records/listings/filings/materials identify/list/describe [article subject] as..., was identified by [source] as [fact]..., is listed in, their professional profile lists*

New section. When a subject is mentioned in primary or tertiary sources (official websites, databases, historical records), **AI-generated text from 2026 on** over-stresses the existence and contents of those sources. The emphasis falls on how the source *identifies* the subject or a fact about them, usually in a stilted and formulaic manner, and **the indicator is stronger when the fact identified is trivial or uncontested.** The examples, from July to October 2026, are a draft biography that repeatedly narrates what the subject's "institutional curriculum vitae" records or lists; a long draft in which nearly every sentence takes the form "[publication] reported on… The article identified him as…" or "[newspaper] quoted him concerning…", year after year; a sample page saying a person's "personal website identifies him as" a retired civil servant; and an article saying a politician's "parliamentary biography records that" he held an office.

#### Undue emphasis on online presence
> **Words to watch:** *maintains an active / a strong digital presence, social media presence*

Now a subsection of its own. In articles about people or organizations that use social media, LLMs often note that the subject "maintains an active social media presence" or similar — wording the page calls particularly idiosyncratic to AI text and relatively uncommon on Wikipedia before about 2024. One 2025 example (a shopping mall) and two from November 2026 (a society and a football club).

### Superficial analyses (`WP:SUPERFICIAL`)
> **Words to watch:** *highlighting/underscoring/emphasizing…, ensuring…, reflecting/symbolizing…, contributing to…, cultivating/fostering…, encompassing…, enhancing…, valuable insights, align/resonate with*

Chatbots insert superficial analysis of information, often about its significance, recognition, or impact, typically by tacking a present-participle ("-ing") phrase onto the end of a sentence, sometimes with vague attribution to third parties. On Wikipedia this functions as unattributed synthesis or opinion. Newer RAG-based chatbots may attach these to a real named source ("Roger Ebert highlighted the lasting influence") regardless of whether that source said anything like it. The prose is unchanged since September; the examples run from 2023 to 2025, plus a July 2026 AI-noticeboard comment in which a chatbot offers three rewrites of the same sentence, each ending in the same kind of "-ing" clause.

### Vague expression of connection or association (`WP:AICONNECT`, `WP:AIASSOCIATION`, `WP:AISSOCIATE`)
> **Words to watch:** *in connection with/to..., connected with/to, in association with..., associated with*

**Moved here from "Language and grammar", and now named in the lead as one of the most common current signs.** Instead of directly stating a relationship ("X was CEO of Y"), LLMs allude vaguely to two things being "associated" or "connected" ("sources identified X as being associated with leadership of Y"). The pattern is often combined with promotional buzzwords and generic AI vocabulary ("particularly associated", "widely associated"), sometimes repeated over and over in one draft. Older examples run from March 2025 to June 2026 (a patent draft using "associated with" or "in connection with" in four successive sentences; a body of scholarship "associated principally with" three named authors). A July 2026 draft about a musician uses the construction five times: he "is associated with" an orchestra, "became associated with" music education in a town, material "associated with" the ensemble documents its tours, and so on.

### Vague attributions and overgeneralization of opinions (`WP:AIWEASEL`, `WP:AIOVERGEN`)
> **Words to watch:** *industry reports, observers have cited, experts argue, some critics argue, several sources/publications* (when only a few are cited), *such as* (before a list that is in fact exhaustive)

Classic weasel-wording: attributing opinions to vague, uncounted authorities, or exaggerating how many sources back a claim. The page spells out three forms: presenting views from one or two sources as widely held; mentioning multiple "reviewers" or "scholars" while citing one person; and implying a list of examples is non-exhaustive when the sources give no hint that other examples exist. **The section now carries an "outdated examples" banner**, which says the examples may not reflect current models and that the sign should move to Historical indicators if no recent examples can be found. Most examples are from 2025 ("researchers and conservationists", "described in scholarship", "toy industry publications such as" two named outlets); one July 2026 example has a politician "frequently mentioned" as a contender and unnamed "media outlets" noting his efforts, each backed by a single citation.

### Outline-like conclusions about challenges and future prospects (`WP:FACESCHALLENGES`)
> **Words to watch:** *Despite its... faces several challenges..., Despite these challenges, Challenges and Legacy, Future Outlook*

A rigid formula: articles get a "Challenges" (or "Challenges and Future Directions") section opening with "Despite its [positive traits], [subject] faces challenges..." and closing with either a vaguely upbeat assessment or speculation about future initiatives — often paired with a separate "Future Prospects" section. The essay stresses this sign is about the **rigid template**, not merely discussing real challenges. Unchanged since September apart from formatting; examples span 2023 to July 2026 (economic law, energy, transit, and a Spanish-fashion draft with a "future challenges" heading), all following essentially the same shape.

### "Awards and recognition" section
Section headers in the generic "X and Y" pattern are common in (but not exclusive to) AI-generated articles, and "Awards and recognition" (or just "Recognition") is called out as a near-ubiquitous instance, tied to the broader focus on legacy and the tendency to allude vaguely to "coverage" or "recognition". The page says this exact wording is much more common in AI-generated articles than in human writing, even when compared against articles tagged as promotional.

---

## Language and grammar

Framing: AI text shows consistent syntax, word-choice and sentence-construction patterns regardless of topic, giving it an identifiable "voice", and it struggles to match some patterns characteristic of human writing. Some models deviate more than others; GPT‑4o, which ChatGPT used from May 2024 to August 2025, varied from human writing more than its contemporaries.

### High density of "AI vocabulary" words (`WP:AIVOCAB`, `WP:AIWORDS`, `WP:AILEXICON`)
> **Words to watch:** *Additionally* (esp. sentence-initial), *align with, boasts* (meaning "has")*, bolstered, crucial, deep dive, delve, emphasizing, enduring, enhance, fostering, garner, highlight* (as a verb)*, interplay, intricate/intricacies, landscape* (abstract noun)*, meticulous/meticulously, pivotal, robust, showcase, tapestry* (abstract noun)*, testament, underscore* (as a verb)*, valuable, vibrant*

*Key* (as an adjective), which had carried a citation-needed tag, has been removed from this list, though it still appears in the 2023–mid-2024 era list below. Multiple studies show LLMs overuse specific words, a pattern that surged after 2022; these words tend to co-occur (find one, expect others). One or two appearing in an edit may be coincidence — many, repeatedly, in a post-2022 edit is one of the **strongest tells**. The overused set shifts by era, and the page now lists four eras:
- **2023–mid-2024 (GPT‑4):** *Additionally, boasts, bolstered, crucial, delve, emphasizing, enduring, garner, intricate/intricacies, interplay, key, landscape, meticulously, pivotal, underscore, tapestry, testament, valuable, vibrant*
- **Mid-2024–mid-2025 (GPT‑4o):** *align with, bolstered, crucial, emphasizing, enhance, enduring, fostering, highlighting, pivotal, showcasing, underscore, vibrant*
- **Mid-2025–mid-2026 (GPT‑5):** *emphasizing, enhance, highlighting, showcasing*, plus the notability and attribution words above
- **Mid-2026 on (labelled GPT‑6 on the page):** *challenge, clearer, dependable, echoed, foster, leverage, matters, multifaceted, practical, prioritize, quietly, steady, universally* — with much more period and comma usage and shorter sentences held to a strict 8–20 word range. **This last entry rests on a single product-review website that the page itself tags "unreliable source?" (December 2026), and a banner under the list says the page has no examples of 2026 AI vocabulary yet.** Treat it as provisional.

*Delve* was the famous 2023–early-2024 ChatGPT tell, became less frequent later in 2024, then dropped off sharply in 2025. Grok is idiosyncratic, favoring pseudo-scientific words (*causal, empirical, correlate*) and still overusing *underscore* as of 2026. The essay cautions this is about literal overused words, not their synonyms, and that context matters (e.g., "underscore" can be a literal underline or refer to incidental music). The examples are still from 2024 and 2025.

### Avoidance of basic copulatives ("is"/"are" phrases) (`WP:AINOCOPULA`, `WP:AIREPRESENTS`)
> **Words to watch:** *serves as/stands as/marks/functions as/operates as/represents [a], boasts/features/maintains/offers [a], refers to*

LLMs replace simple "is"/"are" constructions with fancier verbs (*serves as a* instead of *is a*), a pattern observed in GPT and Gemini models, and prefer marketing verbs (*features, offers*) over neutral *has*. One study found a >10% drop in "is"/"are" usage in academic writing in 2023; a similar decline is seen on Wikipedia (controlling for lead-sentence structure). Additions since September: in more recent output the constructions are **more elaborate and shade into vague connection**, such as "ventured into politics as a candidate" for "was a candidate", or "began his career as" for "was"; the pattern is particularly visible in **AI copyedits**, which "improve" text this way; and the study above found that when GPT‑3.5 was asked to "revise the following sentence" across 10,000 abstracts, *is* and *are* appeared less often afterwards. In lead sentences LLMs may write "refers to" as though the article were about the term. **The section now carries the "outdated examples" banner**; its two before-and-after examples are from 2023 and 2024.

### Negative parallelisms (`WP:AIPARALLEL`)
When describing a subject, LLM output often reads as though correcting a misconception, contrasting one trait against another. Common among human writers too, especially in "myths busted" listicles, but stereotypically an AI sign. Three named variants:
- **"Not just X, but also Y"** — "not only... but...", "it's not just..., it's...". The 2024–2025 examples are talk-page and deletion-discussion comments. Two 2026 examples are from articles: a film said to adapt a legend "rather than simply retelling" it, with popularity deriving "not only from" its animation "but also from" its relevance; and a list of review summaries that each take the form "[critic] praised A but questioned B". A separate example shows the pattern split across two sentences with "however".
- **"Not X, but Y"** — a stronger form flatly denying the first trait: "it's not..., it's...", "no..., no..., just...". Examples unchanged (an art-criticism draft and a deletion-discussion comment, both 2025).
- **"Y rather than X"** — the same contrast reversed. **September's text called this particularly common in Grok output; the page now calls it particularly common in recent LLM output generally.** A second example has been added to the Grokipedia one: an October 2026 software article that says the tool "acts as an interface… rather than introducing a new" one, and "a bridge… rather than a replacement". This variant is also the usual vehicle for the mid-2026 hedging disclaimers described below.

### Leads treating Wikipedia lists or broad article titles as proper nouns
**Moved here from "Content".** When an article's title isn't a proper name (e.g., a list article), AI-written leads sometimes define the title itself as though it were a standalone real-world entity ("**Catchment area (health)** refers to...", "**EuroGames editions** is the chronological list..."), less naturally than the Manual of Style allows. Two November 2026 drafts have been added, both opening "[descriptive title] refers to…".

### Rule of three (`WP:RO3`)
LLMs overuse tricolon structures ("adjective, adjective, adjective" or "phrase, phrase, and phrase"), often to make superficial analysis look more thorough. Flagged as a stronger signal in contexts where humans rarely bother with such flourishes (e.g., edit summaries). Illustrated with the canned-format Markdown list from a 2024 edit about rotary saws, and now also a June 2026 film article that stacks two triads in one sentence (what the film "preserves" and what it "reshapes" them through).

---

## Style

The main page now carries only a summary, with detail on the subpage `Wikipedia:Signs of AI writing/Style` (shortcut `WP:AISIGNS/S`). The summary lists: title case instead of sentence case in section titles; overuse of boldface in prose, sometimes with misused asterisks; frequent inline-header vertical lists; incorrect heading levels (a level 1 heading containing the article title, or level 1 headings throughout); emoji at the start of section titles or list entries; and curly quotation marks and apostrophes instead of straight ones. Em dashes are no longer here (see Historical indicators), and thematic breaks have moved to the Markup subpage.

The subpage's sections, in its order:

### Title case (`WP:AITITLECASE`)
AI strongly tends to capitalize all main words in section headings (Title Case), contrary to Wikipedia's sentence-case convention.

### Overuse of boldface (`WP:AIBOLD`)
Bolds phrases excessively and mechanically — inherited from readmes, fan wikis, how-tos, sales pitches, slide decks and listicles — sometimes bolding every instance of a chosen term in a "key takeaways" style. Some newer models or apps are instructed to avoid this. A May 2026 draft biography has been added in which every award, employer and job title is bolded.

### Inline-header vertical lists (`WP:AILIST`)
A distinctive list format: a bullet/number marker followed by an inline **bolded header**, then a colon, then descriptive text. Bullets may render as a literal •, -, –, #, or emoji character instead of proper wikitext list markup; numbered lists may use literal "1." instead of wikitext numbering. Copy-pasted plain text can also lose line breaks. Examples from 2024 to March 2026 (deletion-discussion comments, an article on a Cold-War-era weapon project, an SEO-terminology draft, a page-protection request whose bolded labels ran together without line breaks). In some cases no punctuation separates the label from its text; the page distinguishes this from the ordinary bolded "Keep" or "Delete" in deletion discussions.

### Heading errors
- **Title heading:** chatbots prepend a heading repeating the article's own title, since they don't picture the page title as already displayed.
- **Skipping heading levels:** AI tends to skip level-2 (`==`) headings and start at level-3 (`===`), against accessibility conventions, which makes it very unlikely in a manually formatted page.
- **Overuse of level 1 headings:** level-1 headings (`=`) are very rare on Wikipedia; AI sometimes uses them throughout, possibly from translating Markdown's `#`.
- **Headings only containing other headings:** a heading whose only content is more (sub)headings, with no prose under it.

All four are illustrated from one August 2026 draft about a children's YouTube channel.

### Emoji as formatting (`WP:AIEMOJI`)
Chatbots have decorated headings and bullets with emoji, almost always in talk comments and edit summaries — rarer now but still seen. Examples include an emoji-heavy user page, a village-pump comment structured around emoji-labeled sections, and a new October 2026 user page whose three lines each begin with an emoji and a label.

### Unusual use of tables (`WP:AITABLE`)
AI sometimes generates small, minimally formatted wikitables that would read better as prose or an infobox — a two-column "key statistics" table, a table of four managers and their titles, comparison tables of cultural artifacts. Sometimes Markdown table syntax leaks into a wikitable, rendering as an obvious garbled mess.

### Curly quotation marks and apostrophes (`WP:AICURLY`)
ChatGPT and DeepSeek typically output curly quotes (" " / ' ') and curly apostrophes instead of straight ones, sometimes inconsistently mixed within one response. Explicitly **not proof by itself** — curly quotes are standard in Chicago Manual of Style-edited prose and professionally typeset works, are auto-applied by Microsoft Word's "smart quotes", by macOS and iOS system-wide, and by tools like LanguageTool, and can be carried in from a page title by citation tools. Some Wikipedia custom fonts render curly and straight apostrophes identically, and Gemini and Claude models typically do *not* use curly quotes. Unchanged since September.

---

## Communication intended for the user

### Collaborative communication (`WP:CERTAINLY`, `WP:COLLABCOMM`, `WP:AIDRAFTNOTES`)
> **Words to watch:** *a Wikipedia-style article, I hope this helps, Of course!, Certainly!, You're absolutely right!, Would you like..., is there anything else, let me know, more detailed breakdown, here is a*

Text meant as chatbot-to-user correspondence, prewriting or advice gets pasted instead of article content. **The page now stresses that it may sit inside HTML comments, visible only when editing the source**, and the lead lists chatbot communication in HTML comments among the most common current signs. (September's remarks that chatbots mention that the text is "for Wikipedia" and that their advice is often wrong have been cut from this section; "a Wikipedia-style article" has joined the watch list instead.) Examples from 2023–2025: a chatbot's sign-off, the user's own follow-up prompt and the chatbot's cheerful reply all pasted into a list article; advice on how to word a controversy section neutrally; a "here's a template for your user page" message; a passage recommending which photographs and maps would enrich the article; a "final important tip" about signature markup that cuts off mid-sentence; a user-talk message instructing the reader to list their areas of interest. From 2026: emoji-studded step-by-step coaching on how to create a sandbox page, pasted into that sandbox; the "before creating a real Wikipedia page" checklist of what a YouTube channel should have first; and an October 2026 draft whose every section opens with a hidden drafting note to the author (expand the lead once the body exists, attribute a claim to the subject's own accounts, do not silently pick one of three founding dates, use primary sources for what was said and not for why it matters).

### Hedging disclaimers about source availability and recommended usage (`WP:AIDISCLAIMER`)
> **Words to watch:** *[claim] should be [treated/presented] as... rather than..., based on available information, ...does not [by itself] establish that..., While specific details are limited/scarce..., not widely available/documented/disclosed, ...in the provided/available sources / search results...*

**Rewritten and split by era.** Chatbots try to fill perceived gaps by drawing attention to the gaps, or add cautionary disclaimers; how they do it varies by model and year. The knowledge-cutoff statements that used to share this section are now a historical indicator.

#### Mid-2026–present
Modern chatbots frequently include disclaimers about how sources should be used, or other "corrective framings". At least three patterns are known:
- a negative parallelism, usually with "rather than", warning that a source or claim should be treated as something speculative, subjective, symbolic or partial rather than something definitive, verified or complete;
- a caution that the available information does not establish some firm conclusion;
- a disambiguation saying the topic "should not be confused" with another (the page marks this one as less reliable than the other two).

**The page calls this pattern extremely uncommon, verging on unheard-of, in AI output before mid-2026**, roughly coinciding with the July 2026 release it names as GPT‑5.6, and says an edit containing these disclaimers that predates July 2026 is far less likely to be AI-generated. Examples from August to October 2026, two of them disclosed as ChatGPT or Claude output: claims of a miracle that "should be treated as" religious tradition "rather than as" an archaeological explanation; a website said to describe systems as "undergoing testing and evaluation, rather than validated"; guidance that "does not establish" a park has a particular problem; cultural interpretations that "should be distinguished from" peer-reviewed research.

#### 2024–2025
From roughly 2024 to 2025, LLM text often included highly formulaic disclaimers that expected information was not publicly available, or not found in web searches or in the user's text, often followed by what the missing information "likely" is and why it matters. The page stresses this is **entirely speculative** (including the claim that something is "not documented") and may be fabricated. About a person's private life, the stock line is that they "maintain a low profile" or "keep personal details private". Examples: details that "aren't widely documented", information "limited in the provided search results", "based on available information", and a draft about an underground artist that infers lyrics it admits it could not find (dated 2026 on the page, despite the heading).

#### 2023–2024 (`WP:DIDACTIC`)
The didactic disclaimers that used to be a historical indicator now sit here as the oldest form. Older LLMs (~2023) added disclaimers about things being "important to note", often as advice to an imagined reader about safety or controversial topics, or disambiguating things that vary by locale or jurisdiction; several appear in OpenAI's GPT‑4 system card as examples of "partial refusals". The examples use "it's important to note… may vary", "it is crucial to differentiate… to prevent confusion", and "it's important to remember". The separate words-to-watch box for this sign has been dropped.

### Phrasal templates and placeholder text (`WP:AIPLACEHOLDER`)
Chatbots generate Mad-Libs-style fill-in-the-blank templates for the user to complete, and users sometimes forget to fill them in — leaving bracketed placeholders like `[Describe the specific section...]`, `[Your Name]` or `[Entertainer's Name]` in live content. The page now notes that non-LLM preload templates for drafts also exist. Newer examples: an August 2026 draft with "(Add your channel URL here)" and "(If available)" in its external links, and an October 2026 noticeboard report in which each allegation is followed by "Evidence to be supplied:" and a bracketed description of the evidence.

#### Date placeholders
Now a subsection. LLMs may insert placeholder dates, the year followed by `-xx-xx`, into citation fields, particularly `access-date` and rarely `date`, producing errors.

#### URL placeholders
Now a subsection. Historically, LLMs have filled citation URL fields with strings such as `INSERT_SOURCE_URL_##` or `INSERT_WEBSITE_URL_HERE` (examples from December 2025 and February 2026). New: although the bare address `example.com` is a legitimate placeholder in many templates drafters use, **links to subpages of it** (`example.com/source1`, `/source2`…) could indicate LLM use — shown in a 2025 draft filmography table and an August 2026 company draft that also leaves `[Year]` and `[Founder Names]` unfilled.

### Editing instructions/annotations in HTML comments
> **Words to watch:** *[Add/Check/Verify/Confirm]... ...before [publishing/publication/submitting], Editor/drafting/submission note, ...after the draft is accepted, ...once confirmed/available, source audit*

New section, built partly from material that sat under collaborative communication and placeholders in September. Chatbots commonly leave instructions in HTML comments asking the editor to fact-check a statement, add sources, replace placeholders, or follow some procedure before publishing or submitting; they may also annotate the text they added, often about notability or reliable sourcing. These comments appear inline, as short statements before headers, as large blocks before the article text, or all three, and are often highly verbose, with their own subsections and dividers. That they survived into a published page casts doubt on whether the editor followed them or saw them at all. Examples: an April 2026 note beginning "Delete this section before submission" and coaching the editor on how to answer a reviewer; and a May 2026 draft opening with a block of comments and numbered "submission notes" that tell an editor with a conflict of interest how to disclose it (and get the procedure wrong). Infobox edits may contain comments that a field should be added if or when sources are available ("Add if available with citation"), or instructions to upload images; the page cautions to check first whether the comment is predefined boilerplate from the infobox template itself (e.g., "Add spouse if reliably sourced").

---

## Markup irregularities

Renamed from "Markup"; the main page now carries only a summary, with detail on the subpage `Wikipedia:Signs of AI writing/Markup` (shortcut `WP:AIMARKUP`). The summary lists: Markdown (asterisks for bold, number signs for headings, `---` or `----` as section dividers, `[text](url)`-style links, and, "most unambiguous of all", text wrapped in triple-backtick code blocks often prefaced with "wikitext"); chatbots exposing their internal citation data structures, an unambiguous indicator with a different pattern for every chatbot; and other bugs such as nonexistent categories and templates.

The subpage's sections, in its order:

### Use of Markdown (`WP:MARKDOWN`, `WP:AIMARKDOWN`)
Wikitext is a niche markup language mostly unknown outside Wikipedia/MediaWiki; chatbots default to Markdown instead, because their system prompts often instruct Markdown formatting (the essay quotes Anthropic's November 2024 Claude Sonnet 3.5 system-prompt language as an example). Markdown syntax conflicts with wikitext throughout. When asked to convert to wikitext, the result is often rudimentary or broken, and may be wrapped in a Markdown fenced code block (`` ```wikitext ``) that gets copy-pasted along with the content; a further subpage, `Wikipedia:Signs of AI writing/Wikitext wrapped in Markdown code blocks from chatbots`, documents this footprint. Faulty wikitext mixed with Markdown is a strong indicator, especially in a fenced code block, but Markdown **alone** is not: developers, researchers and users of Reddit, Discord, Slack, Obsidian and GitHub write it natively, some ordinary apps (iOS Notes, Google Docs, Windows Notepad) now support it, and new editors may simply assume Wikipedia does too. Four subsections are new or newly separated:
- **Misuse of asterisks (`WP:AIASTERISK`):** `**double asterisks**` around text meant to be bold. A September 2026 sandbox bolds every date and duration this way.
- **Misuse of number signs (`WP:AIHASHTAG`):** `##` or `###` for headings, which MediaWiki renders as a numbered list. A June 2026 talk comment contesting a deletion uses `###` headings with emoji.
- **Unusual link formatting (`WP:AILINK`):** external links written `[text](url)` instead of wikitext's `[url text]`, as in an October 2026 help-desk comment listing three sources this way.
- **Thematic breaks between sections (`WP:AIBREAK`):** a `----` or `---` rule between every section. New exception: default Articles for Creation submissions use `---` to separate the submission template from the article text.

### Broken wikitext
Because chatbots aren't fluent in wikitext and templates, they can produce badly garbled syntax — illustrated with a severely mangled `AfC submission` category tag full of duplicated timestamp text. Two new subsections:
- **Omission of colon-letter strings (`WP:AINOCOLON`, `WP:AILINKFAIL`, `WP:AIDEFAULTSORT`, `WP:CATEGORYPEOPLE`):** when LLM output is copied, a colon and the word after it can go missing, so `{{DEFAULTSORT:Surname, Firstname}}` becomes `{{DEFAULTSORT, Firstname}}` and `[[Category:Living people]]` becomes `[[Category people]]`. Only letters after a colon are affected; "Category:1985 births" comes through. The same fault makes users drop the first word of a draft's title and write a bare "WP" where they meant a policy shortcut. Examples from June to October 2026.
- **Entire articles wrapped in `<nowiki>` tags:** depending on how ChatGPT presents text in its interface, a copy can carry HTML as well as plain text, and VisualEditor then escapes all the markup. If a whole article sits inside `<nowiki>` tags, it was almost certainly pasted in full from somewhere, most likely ChatGPT.

### Internal formatting and reference markup bugs (`WP:OAICITE`)
Chatbot-internal citation and formatting metadata sometimes leaks into pasted text — an unambiguous indicator, with per-tool signatures:
- **ChatGPT:** `:contentReference[oaicite:N]{index=N}`; `oai_citation` markers; source chips of the form `Example+1` (as in "Wikipedia+1" trailing a sentence); `citeturn0search0`-style markers with increasing index numbers, sometimes hidden inside Unicode Private Use Area characters or reduced to a bare number, first observed in February 2025 and occasionally appearing as a reference name; `iturn0image0` for image sets, and rarer `turn0news0` and `turn1file0` variants; and `({"attribution":{"attributableIndex":"X-Y"}})` JSON fragments.
- **Gemini (`WP:STARTSPAN`):** reference markers such as `[1, 2]` or `[3, 12, 13]`, sometimes prefaced with "cite" as in `[cite: 2, 6]`; `[span_N](start_span)` / `(end_span)` bug markers; and, in VisualEditor, URLs carried into the brackets alongside the numbers. New subsection, **Unusual text highlighting (`WP:AIHIGHLIGHT`):** text pasted from Gemini into VisualEditor may be wrapped in HTML `<mark>` tags and render highlighted, apparently a vestige of Gemini's "Double-check response" feature. Four examples from May to October 2026, each highlighting the descriptive phrase of an opening sentence.
- **Grok (`WP:GROKCARD`):** `<grok-card data-id="...">` XML-style tags, and `grok_render_citation_card_json` blocks.
- **DeepSeek:** lenticular-bracket and dagger markup like `【85†L261-269】`.
- **Perplexity:** `[attached_file:1]` / `[web:1]` tags, and Amazon-S3 URLs containing `ppl-ai-file-upload`.
- **Unclassified:** `:::writing{variant="document" id="NNNNN"}` markers, seen since June 2026, also in other languages (`écriture{variante=...}`). New variants: `variant="standard"` (mid-November 2026) and `variant="chat_message"` with a `title` field; the marker has now turned up in an edit summary and in a Wikimedia Commons deletion request, and sometimes without the leading colons.

Each has real illustrative diffs, and the page includes ready-made search links for most of them.

### Non-existent or out-of-place categories (`WP:AIREDCAT`)
LLMs hallucinate plausible-sounding but nonexistent categories (they show up as red links), or use obsolete or renamed ones from their training data. The page now also mentions category redirects (such as the spammers' favorite, "Entrepreneurs") and the word-dropping breakage described above. Bad categories alone do not prove AI use, since new and returning human editors make similar mistakes, but they are valid corroborating evidence, and **the "Category people" form is called a strong AI tell**, because it depends on words being removed rather than on a coding slip.

### Non-existent templates
LLMs hallucinate plausible infobox or template names and parameters (an invented `{{Infobox ancient population}}` where a real editor would use `{{Infobox archaeological culture}}`), which render as red links or silently do nothing. New: they may use templates deleted after their knowledge cutoff (such as the old language-tag series), and a non-infobox example shows an invented `{{Update submission}}` template whose "reasons" field assures the reader that promotional prose was stripped out.

---

## Citations (`WP:AIFICTREF`)
*(See also: `Wikipedia:Fictitious references`, `Template:Failed verification`)*

### Broken external links
Several dead links (404s, nonexistent sites) in a new article/draft — especially ones absent from the Internet Archive — strongly suggest AI generation, since it's unlikely such a link was ever real. Caution: some broken links are innocent (accessible only via institutional proxies, mangled by bots, or truncated by human copy-paste).

### Complete citations with incomplete links
New section. LLMs tend to write a complete citation (author, title, date, publisher) whose link goes only to the website's home page rather than to the page the citation describes. The one example is a December 2026 article on an animated web series; one of its links also ends in a stray underscore. The page gives no guidance on how strong this sign is.

### Invalid DOI and ISBNs
Invalid ISBN checksums (flagged automatically by citation templates) and unresolvable DOIs can indicate hallucinated references.

### DOIs that lead to unrelated articles
LLMs can generate references with real-*looking* DOIs that actually resolve to unrelated papers. Illustrated with a fabricated pair of "Proceedings of the IEEE" citations about Ohm's Law (paraphrased, not quoted) — one falsely attributed to an author who had been dead 30+ years at the claimed publication date, the other pointing to an issue with no matching article. Caution: a similar-looking but unrelated 2018–2023 VisualEditor bug caused *human* editors to accidentally insert low-numbered PubMed citations (e.g., a rat-liver study cited in a Disney-films list) — these resemble AI hallucinations but generally aren't.

### Book citations without page numbers or URLs
Two patterns (each with a paraphrased fabricated example in the source): (1) a page-less citation to a real, plausible book, unverifiable as a result; (2) a citation *with* a page number to a real, findable book, where searching the actual text for a key term from the prose (e.g., a named philosopher) turns up nothing — a stronger tell when the book is well-known/frequently cited and the citation lacks a URL, since human editors citing books often link an online copy.

### Incorrect or unconventional use of references (`WP:AICITESTYLE`)
Covers various malformed reference reuse: e.g., an early AI tool correctly finding one real source but citing it via a broken/irrelevant PubMed-style reused-reference syntax; and chatbots using a `↩` return-arrow character around footnotes (a web-article convention, not a wikitext one) — including one draft literally leaving in the chatbot's own "Would you like help formatting and submitting this...?" line under a "References" heading.

### `utm_source=` tracking parameters (`WP:UTMSOURCE`)
ChatGPT may leave `utm_source=openai` or `utm_source=chatgpt.com` in cited URLs; Microsoft Copilot leaves `utm_source=copilot.com`; Grok leaves `referrer=grok.com`. Gemini/Claude do this far less often. Flagged as **near-definitive proof of that specific tool's involvement** in finding the source (Google very rarely indexes pages that still carry this parameter) — though not proof the *prose itself* was AI-written, since some editors use AI only to find citations for otherwise human-written text (checkable via edit history). A November 2026 example has been added in which four bare-URL references all carry the ChatGPT parameter.

### Named references declared but unused in the article body
A common LLM referencing bug: `<ref name="x">...</ref>` entries listed inside a `<references>` block that are never actually cited inline in the prose, producing a visible Wikipedia "Cite error" — illustrated with two broken drafts from 2025. LLMs can also cite named references that are never defined, though that can result from copy-pasting between articles. **The section now carries the "outdated examples" banner.**

---

## Comment-specific indicators (`WP:AICOMMENT`)
*(Full detail lives on the sibling page `Wikipedia:Signs of AI use in comments`; this section is a summary pointer. See-also links now include `Wikipedia:Identifying LLM unblock requests` and `Wikipedia:The LLM-written ANI report`.)* Comments and nominations suspected of being pasted from an LLM may be collapsed, or now closed entirely, under the talk page guidelines. Beyond article-writing tells, editors pasting AI-generated *comments* tend to also: misquote policies or cite made-up (occasionally empty) shortcut codes; transclude maintenance banners just for mentioning them; write long comments divided into titled sections, in Markdown, plain text or subheadings; downplay their LLM use by claiming to have put some human effort into the work or that the words reflect their own thoughts; ask critics or other editors to say exactly what needs improving; dismiss AI-origin concerns as unsubstantiated speculation rather than "concrete" evidence; and urge critics to focus on improving content instead of its origin.

New paragraph: many LLM-generated comments **sound like a clerk or customer service representative** — claiming to have "carefully reviewed" the work, apologizing for any inconvenience they "may have" caused, and offering to resolve any specific issues if they are pointed out. The page suggests this is unsurprising given that AI writing assistants are marketed for use at work. The list of search links for stock phrases has been cut down to one.

---

## Edit summaries (`WP:AISUMMARY`, `WP:AISUMM`)

AI-generated edit summaries follow rigid templates uncommon to nonexistent before 2023; if the summary looks AI-generated, the edit itself likely is too (unlikely someone would bother with AI just for a one-line summary). The more a summary deviates from the pattern, the *less* likely it's AI. Common abbreviations like "ce" (copy edit) are not signs. Older AI summaries (first-person, with the vocabulary, emoji and list-formatting tells of older output) have given way to newer ones that are exhaustively procedural about the editing process and policy compliance. The lead now lists AI edit summaries among the most common current signs.

- **General examples:** several real summaries spanning 2023–2026, including one bizarre case where a leftover Claude conversational reply ("That last sentence is the killer...") got pasted directly into the edit-summary field.
- **Canned assurance of adherence to policies/guidelines:**
  > **Words to watch:** *ensured that… adheres to, refined, enhanced, enriched, streamlined, improved, in compliance/complies with, Wikipedia [guidelines/style/standards], revised, verifiability, neutrality, neutral tone, encyclopedic tone, clarity, flow*
  AI summaries reassure the reader, to a nearly self-conscious extent, that the edit complies with policies, often invoking shortcuts such as WP:V and stating outright that these are Wikipedia's guidelines; the more assurances stacked in one summary, the stronger the sign. The human comparison has been rewritten: human editors are also notorious for over-citing guidelines, but rarely in edit summaries, and when they do the summary is either plainly addressed to another editor ("Please cite a reliable source for this, see WP:CITE") or vague and terse ("Made the tone a bit more neutral"), not a lengthy justification. Humans are also unlikely to spell out that an edit to Wikipedia is *for* Wikipedia.
- **"Preserved"/"retained"/"avoided" procedural language:**
  > **Words to watch:** *preserved/preserving, retained/retaining, avoided/avoiding, ensured/ensuring, aimed/aiming to*
  Unusual for a human summary to describe what *wasn't* changed — but expected from an AI prompted to edit X and Y while specifically preserving Z. Typically paired with the canned assurances: "Revised [section] to improve [neutrality] while preserving [whatever]".
- **Overemphasis on presence/reliability of citations:**
  > **Words to watch:** *with sourced [information/content/infobox/details], added verified [information/content/etc], with [independent/reliable/secondary/third-party/peer-reviewed] sources*
  Mirrors the article-level notability sign. Summaries proclaim at length that the article was "expanded with sourced information" or that the edit "added independent reliable sources", often listing them in parentheses and going into exhaustive detail about how the sources are classified. Humans who mention citations note them briefly and move on ("Added a source for Kismet").
- **Overemphasis on parameter/template names and markup idiosyncrasies:** itemizing exact infobox/template parameter names and raw markup syntax — a level of granular detail unlikely from a human, especially a new one, unless they are using a tool such as AutoWikiBrowser, whose summaries are recognizable boilerplate.
- **Reference to AfC review:** explicitly stating an edit addresses reviewer feedback — a fact so obvious a human usually wouldn't bother stating it.

---

## Miscellaneous (`WP:AIMISCELLANEOUS`, `WP:LLMMISCELLANEOUS`)

- **Pronounced shift in writing style:** a sudden jump to flawless grammar unlike an editor's other writing (especially if the older writing predates November 2022) suggests AI use; an editor who has used AI for several years will show a style that tracks contemporaneous AI tools, year by year; and consistent style across pre- and post-2022 edits argues against AI. **The September sub-sign about a mismatched variety of English** (an editor tied to Indian English suddenly writing American English), with its caveats about non-native speakers and code switching, **has been removed.**
- **"Submission statements" in AfC drafts:** at least one LLM inserts a "reviewer note" inside a draft explaining why the subject is notable and why the draft meets the guidelines — which mainly tells reviewers the draft is LLM-generated. Two examples now: a 2025 note itemizing the subject's claims to notability, and an October 2026 statement disclosing that AI was used "only to check promotional terms" while assuring full compliance with guidelines.
- **Pre-placed maintenance templates (`WP:AIDECLINE`):** a draft arriving with an AfC review template already set to "declined", with no reviewer reasoning, because the LLM supplied the template itself; the creator then asks at the help desk why the draft was declined without feedback. The page calls a content-free "submission declined" header a **strong** indicator. Also implausible maintenance or protection templates already present on a new page. Two more examples (December 2025, May 2026).
- **Canned user pages (`WP:AIUSERPAGE`):** rigidly formatted AI-generated user pages with headers like "About Me", "My Interests", "Let's Connect!", heavy on emoji and bold — or, less ambiguously, attempted Markdown bold that didn't render.
- **Permissions gaming:** AI's ability to churn out plausible-looking edits quickly makes it a common tool for building up edit count to unlock higher user-access levels before pursuing spam or vandalism — but the sign runs in one direction only: rapid AI-assisted editing alone is *not* evidence of gaming.
- **Differences between LLMs:** each model and version has an idiolect, and what is typical for GPT‑5 is not necessarily characteristic of GPT‑4 or Gemini. The page's one worked comparison is of late-2024 models (GPT‑4o, Grok-Beta, Gemini 1.5 Pro, Claude 3.5 Sonnet): ChatGPT and Grok lean more into "broader context" framing than Gemini and Claude, whose responses tend to be more concise (Grokipedia articles are cited as notably long). ChatGPT is now described as *historically* the most widely used chatbot for Wikipedia edits.
- **Biases in content (`WP:AIBIAS`, `WP:LLMBIAS`):** rewritten. The September subsection on pro-authoritarian bias is gone. The section now says only that LLM bias follows from what a model was trained to do and on what data (for example, a skew toward Western countries from mostly Western sources), from model design and systems of prioritization, and from hallucination where the model knows less about a lesser-used language (Azerbaijani is the example given).

---

## Signs of human writing (`WP:HUMANSIGNS`)

- **Age relative to ChatGPT's launch (Nov 30, 2022):** text added before that date can have AI use safely ruled out (tools like "Who Wrote That?" or WikiBlame can date when specific text was inserted). Some older writing shows some of these signs by coincidence, given Wikipedia's size.
- **Ability to explain one's own editorial choices:** a human who made a real mistake (e.g., a bad URL) can usually explain how it happened; inability to account for an error is more suspicious.
- **Syntax (`WP:AISYNTAX`, `WP:LLMSYNTAX`):** AI defaults to a stiffly "formal, neutral, encyclopedic" register and avoids certain constructions that are common — and sometimes Manual-of-Style-preferred — in human Wikipedia writing, based on ~25 years of observed editing patterns:
  - Simple *is*/*has* phrasing ("there is a", "it has a")
  - Plain words over their complex, stiff or euphemistic synonyms (*wrote* vs. *authored*, *moved* vs. *relocated*, *used* vs. *utilized*, *tried* vs. *attempted*, *died* vs. *passed away*)
  - Superlative or definitive statements ("one of the best", "is the only", "was the first")
  - Qualifiers and intensifiers ("very", "perhaps", "tends to") — the page has dropped the word "hedging" from this item, which avoids confusion with the hedging disclaimers it now lists as an AI sign
  - Isolated wordy constructions ("as a result of", "in order to", "all of the", "a part of", "the fact that")

---

## Ineffective indicators

Explicitly listed as **unreliable or even backwards** signals — false AI accusations can drive off new editors and foster suspicion, so the essay warns against confirmation bias and the Dunning–Kruger effect here:
- **Perfect grammar** — plenty of human editors are skilled/professional writers.
- **Mixed casual/formal or "clinical + emotional" register** — can reflect a technical-field writer, youth, playfulness, neurodivergence, or just multiple human editors on one page.
- **"Bland"/"robotic" prose** — LLM output has specific traits and skews positive and verbose by default; these don't always read as "robotic" to people unfamiliar with them.
- **"Fancy"/academic/formal prose generally** — AI overuses *specific* words, not formality as a whole.
- **Transition words in isolation** (*Additionally, Consequently, Notably*) — older AI text overused a few of these, but only a few are actually AI-associated, and the pattern has plenty of precedent in ordinary human essay-writing.
- **Unsourced content** — over 570,000 Wikipedia articles are tagged as needing citations, mostly pre-dating LLMs; meanwhile modern AI chatbots often *do* add citations (just not necessarily accurate ones).
- **Bizarre wikitext** — most AI wikitext bugs are covered on the Markup subpage; other "random" glitches (like stray `<span>` tags) more often trace to browser-extension bugs, a known content-translation-tool defect, or VisualEditor mistakes.
- **Correct wikitext** — normal for anyone using the visual editor or checking the preview button, even for complex templates.
- **Identical paragraphs in multiple articles** (new) — more likely boilerplate that was pasted, substituted or transcluded than anything generated.

---

## Historical indicators
*(Common in text from older AI models, much less frequent in newer ones — still useful for finding older undetected AI content. The page notes that its dates are approximate. Three signs have been moved here since September, each now with a date range in its heading.)*

- **Promotional and advertisement-like language (2023–2025) (`WP:AIPUFFERY`, `WP:AIPEACOCK`):** moved here from "Content".
  > Words to watch: *boasts a, vibrant, rich, profound, enhancing, showcasing, exemplifies, commitment to, natural beauty, nestled, in the heart of, groundbreaking, renowned, featuring, diverse array*
  Older LLMs had serious problems keeping a neutral tone: even when prompted for an encyclopedic style, output tended toward press-release or travel-guide prose, though it avoided outright superlatives like "the best". **The blatant promotional tone became less common from around 2024 and is no longer common in newer output unless the user asks for it.** AI-generated articles are still often "promotional" in the conflict-of-interest sense, or in what they choose to include (awards, for instance), but the prose itself is less likely to be. The four examples (2023–2025) are the same as in September: a town "nestled" in a "breathtaking" region with a "rich cultural heritage", a tourism corporation as "gateway" to a state's attractions, an airline chief executive's "commitment to sustainability", and a concept car whose every design feature "enhances" or "reinforces" something. The named subtypes (cultural heritage, press release) have been dropped.
- **Statements about knowledge cutoffs (2022–2023) (`WP:AICUTOFF`):** split off from the disclaimers section and moved here.
  > Words to watch: *Up to my last training update, as of my last knowledge update*
  Older fixed-cutoff models such as GPT‑3.5 and GPT‑4 could not report on anything after their last training update and often said so, sometimes naming the cutoff date. The example is a November 2023 article that states a January 2022 knowledge cutoff outright.
- **Section summaries (`WP:CONCLUSION`, `WP:INCONCLUSION`):** older LLMs writing long output often added a "Conclusion" section or restated the core point at the end of paragraphs. New: many of these older models are still in use because they cost less or nothing, so the sign is still observed after 2024, just much less.
  > Words to watch: *In summary, In conclusion, Overall*
- **Prompt refusal:** older chatbots sometimes declined a request outright with an apology and an "as an AI language model" disclaimer before offering an alternative — now increasingly rare.
  > Words to watch: *as an AI language model, as a large language model, I cannot offer medical advice, but I can..., I'm sorry*
- **Overuse of em dashes (2022–September 2026) (`WP:AIDASH`):** moved here from "Style", as the September revision's banner had proposed. LLM output has been much more disposed to use em dashes than nonprofessional human writing of the same genre, in places where humans would use commas, parentheses or colons, in a formulaic "punched up" way, and usually with spaces around the dash. Most useful in combination with other signs, and much more common on discussion pages than in articles. Some companies tuned newer models to suppress the habit, notably OpenAI's GPT‑5.1, and a July 2026 study found only Claude, among contemporary models, used em dashes *more* than professional writers, with ChatGPT using fewer. **New paragraph:** em dashes are still produced, because many users are not on the latest models, but the latest models (September 2026 onward) have increasingly been found to be hard-coded not to use em dashes at all. The page says this has the side effect of removing other punctuation too, so that overall variety has dropped, commas and periods are now more frequent than even in human text, and "that has become its own sign of AI writing" — a claim that carries a citation-needed tag dated October 2026. The three examples are all from 2025.
- **Abrupt cut-offs:** older tools (notably ChatGPT) would stop mid-generation after a token limit, requiring the user to click "continue" — though this can also result from a malformed copy-paste, or indicate a copyright violation rather than AI use.
- **Outdated `access-date` parameters:** citations with an access-date suspiciously older than the edit itself — though newer chatbots rarely make this mistake, and legitimate old access-dates do occur (copied citations, offline work, batch merges).
- **Lexical diversity / elegant variation (`WP:AIELEVAR`):** older models' repetition penalty caused them to avoid reusing the same word, producing distractingly varied synonyms for one referent across a passage — observed both pre/post-2023 on Wikipedia broadly and in GPT-4o-mini/Gemini-1.5-Flash-generated comparison text. The tell may not apply when a user adds AI text in several separate edits. Caveat: some non-native English speakers (the essay notes Italian-schooled writers as an example) are also taught to avoid word repetition, independent of AI use.

(The didactic disclaimers that were listed here in September are now the "2023–2024" subsection of the hedging disclaimers sign, above.)

---

## See also / References (as listed on the page)
- `Template:Looks AI-generated`
- `Wikipedia:Artificial intelligence resources`
- `Wikipedia:Artificial intelligence`
- New: `User:Guy Macon/AI Slop Detection` and `User:Athanelar/Chatbot transcript analyses`
- Further reading: Sam Kriss, *"Why Does A.I. Write Like … That?"*, The New York Times Magazine (Dec 3, 2025)
- External links: *CanYouPasstheTuringTest.com*; *Tropes – AI Writing Pattern Directory*; new, an *AI detector comparison* on the Wiki Education Dashboard (December 2026)

The article cites a substantial body of external research throughout (Juzek & Ward 2025 on "delve"; Kobak et al. 2025, *Science Advances*, on excess vocabulary in biomedical writing; Reinhart et al. 2025, *PNAS*, on grammatical/rhetorical style variation; Russell, Karpinska & Iyyer 2025, ACL, on human detection accuracy; Geng & Trotta on "is/are" decline and human-LLM co-evolution; Huang et al. on Wikipedia-specific LLM impact; a July 2026 Economist study on em-dash usage by model; among others) — all inline-cited in the original wikitext. New since September: "AI Tells" by Druck, Paredes and Smith (Graphite, 16 September 2026), cited for the mid-2026 "corrective framings" and for the statement that LLM output is not converging on human writing; and the product review cited for the mid-2026 vocabulary list, which the page tags as possibly unreliable.

---

## What changed since the September 2026 revision

For anyone comparing against an audit made with the earlier summary:

1. **Reorganized:** Style and Markup moved to subpages; "Vague expression of connection or association" moved from Language to Content; "Leads treating… titles as proper nouns" moved from Content to Language.
2. **Reclassified as historical, with date ranges:** promotional language (2023–2025), knowledge-cutoff statements (2022–2023), em dash overuse (2022–September 2026).
3. **New signs:** claims that a topic has shaped discussions; identification by primary or tertiary sources (2026 on); mid-2026 "corrective framing" disclaimers; editing instructions in HTML comments; complete citations with home-page links; URL placeholders on `example.com` subpages; and, on the Markup subpage, Gemini `<mark>` highlighting, dropped colon-letter strings ("Category people"), `[text](url)` links, and whole pages wrapped in `<nowiki>`.
4. **Re-dated:** notability padding is now "most common" in tools released mid-2025 to mid-2026; gap-speculation disclaimers are dated 2024–2025; a mid-2026 vocabulary era was added on a weak source.
5. **Generalized:** "Y rather than X" is no longer described as a Grok habit.
6. **Flagged as possibly outdated by the page itself:** vague attributions, copula avoidance, and unused named references.
7. **Removed:** the English-variety mismatch sign; the pro-authoritarian bias subsection; the "one false positive in ten" reading of the expert-annotator study; *key* and "written by a leading expert" from the watch lists.
8. **Added to the list of what not to rely on:** identical paragraphs in multiple articles (ineffective indicator).
