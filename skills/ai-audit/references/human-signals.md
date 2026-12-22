# Human signals, ineffective indicators, and what never to inject

Three lists. The first is evidence pointing away from AI, which belongs in every audit. The second is patterns that look like evidence and aren't. The third is the failure mode of the revision itself.

## Signs of human writing

From Wikipedia's *Signs of AI writing*, drawn from roughly twenty-five years of observed editing. LLM prose defaults to a stiffly formal, neutral register and avoids these constructions, even though they are ordinary and sometimes preferred by style guides. Their presence is evidence; their absence across a long piece is worth noting.

- **Plain copulatives.** "There is a", "it has a" — where a model would write "serves as" or "features".
- **Plain verbs over stiff ones.** Wrote rather than authored, moved rather than relocated, used rather than utilized, tried rather than attempted, died rather than passed away.
- **Superlative or definitive claims.** "One of the best", "is the only", "was the first". Models hedge these away.
- **Qualifiers and intensifiers.** "Very", "perhaps", "tends to".
- **Isolated wordy constructions.** "As a result of", "in order to", "all of the", "a part of", "the fact that". The page says isolated: one here and there, not prose padded throughout.

The fourth item needs care. Earlier versions of the page, and of this file, called it "hedging qualifiers". The page dropped the word in its December 2026 revision, and for good reason: it now lists *hedging disclaimers about sources* as one of the most common AI signs (tell 3 in `tells.md`). The two are different things. A small word that softens or strengthens the writer's own claim — "perhaps", "tends to", "very" — is the human marker. A sentence that instructs the reader on how far a source can be trusted — "should be treated as tradition rather than record", "does not by itself establish" — is the AI sign. Do not protect the second on the strength of the first.

Also evidence:

- **Age.** Text that existed before 30 November 2022 can be ruled out. If a document has version history, use it.
- **A writer who can explain their own choices.** Someone who made a real mistake can usually say how it happened.
- **Specific, checkable, slightly odd detail** — a street name, an exact figure, an aside about the lawyer upstairs from the dentist.
- **Unresolved tension or mixed feelings**, an argument that undercuts itself, a self-correction mid-sentence.
- **Era-bound references** — slang, memes, in-jokes that map to a particular year and subculture.

This list is the reason the rewriting rules forbid a mechanical de-AI pass. Cutting "in order to" to "to", deleting every "perhaps" and "very", and flattening superlatives removes exactly the markers that distinguish a human draft, which is worth knowing whether the goal is to pass as human or simply to write well.

## Ineffective indicators

Wikipedia lists these explicitly as unreliable, in some cases backwards. False accusations drive people away, and this is where confirmation bias operates, so do not build an audit on them.

- **Perfect grammar.** Plenty of writers are professionals.
- **Mixed casual and formal register**, or clinical prose next to emotional prose. Can indicate a technical writer, a young writer, playfulness, neurodivergence, or several authors.
- **"Bland" or "robotic" prose.** The impression is unreliable, and the actual tells don't always read as robotic to people who don't know them.
- **Formal or academic prose generally.** Models overuse specific words, not formality as such.
- **Transition words in isolation.** Only a few are AI-associated, and essay writing has used them forever.
- **Missing citations.** Most unsourced text predates LLMs, and current chatbots often do add citations, just not always accurate ones.
- **Odd markup**, which more often comes from editor bugs and extensions than from a model.
- **Correct markup**, which is normal for anyone using a visual editor or previewing their work.
- **Identical paragraphs across several documents** (added to the page in late 2026). More likely boilerplate that was pasted or pulled in from a shared template than anything generated.

Two further cautions on detection:

- **Automated detectors** beat chance but have real error rates, are defeated by light paraphrasing, and misfire on writers using a second language. A detector's verdict is not a finding.
- **Human judgment** splits: some studies put unaided readers at chance, and one on German theses found about 57% on AI text and 64% on human text. A 2025 preprint found that a subset of "expert" annotators, people who use LLMs often, correctly identified 90% of AI-generated text and wrongly labelled 3.3% of human-written text as AI, while people who rarely use LLMs did only slightly better than chance. Those are two separate rates: a tenth of AI text got past the experts, and about one human text in thirty was wrongly accused. (Earlier versions of the page, and of this file, read the 90% as one false accusation in ten; the page has withdrawn that reading and the figures do not support it.) One in thirty is still too many to treat any reader's impression as a finding, and most auditors are not the experts in that study.

The page also notes that human writing is drifting toward LLM style, slowly and unevenly, and that the reverse is not happening: model output is not becoming more like human writing. Two things follow for an audit, though the page does not spell them out. A tell fading from current output more likely means a vendor tuned it out than that models learned to write like people. And finding a known tell in human text will get more common with time, which is one more reason to weigh clusters and not single hits.

## Never inject

The rewrite has its own failure mode: reaching for a stock kit of "human" moves and installing a personality the author never had. That trades one detectable register for a louder one. A stress test of a widely used de-AI skill found exactly this, with generic phrasing replaced by a recognizable fragments-and-staccato voice.

None of the following may be added to a text that did not already contain it, even when the result scores clean:

- **First person the author never used.** "In my experience", "I'll admit". If the source has no *I*, the rewrite has no *I*.
- **Manufactured stakes.** "In a world where", "now more than ever".
- **Invented contrarianism.** "Everyone says X, but they're wrong" — unless the source argued it.
- **Performed candor.** "Let's be honest", "real talk", "here's the thing".
- **Added em dashes** for drama the content hasn't earned.
- **Staccato conversion.** Chopping ordinary sentences into fragments to manufacture rhythm. Vary sentence length by varying the sentences.
- **Invented specifics.** A number, name, date, tool, or mechanism the source never contained. This is the most tempting fix, because a concrete detail always reads better, and a fabricated one is worse than the vagueness it replaced. Flag the gap and leave it.

The test for any edit: did the information come from the source? Subtraction and sharpening are in scope — cutting filler, making an existing claim concrete, surfacing a buried point. Adding stance, personality, or fact is not.
