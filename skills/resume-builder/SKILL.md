---
name: "resume-builder"
description: "Use for any request to write, reword, build or format the content of a person's own resume or CV, however small. This includes wording questions: \"how do I say this on my resume\", \"what's the professional way to put this\", turning a casual account of a job into resume bullets, or describing work that went beyond the job title. Consult it even for one line: it holds the rules that stop polished wording from overstating what the person did. Also use when someone describes their jobs informally and wants a resume; pastes rough notes, an old resume or a LinkedIn export to clean up or update; says their CV sounds weak; is a fresh graduate or career changer; needs an academic CV or an industry resume made from one; wants a design or PDF; or wants a CV made without typing contact details into chat. Any language, including Bahasa Melayu. Not for cover letters, tailoring a resume to one job posting, interview prep, bios, LinkedIn posts, reference letters, appraisals, screening others' resumes, or resume software."
---

# Resume Builder

Convert informal work descriptions into an accurate, ATS-safe resume or academic CV,
keep the person's contact details private while doing it, and render the result in a
chosen design when they want a finished document.

The work has two halves that stay separate. The **content file** holds every fact,
correctly worded, in a predictable structure. The **rendered document** is that content
poured into a design by a script. Changing the design never changes the content, and
contact details are merged in only at the rendering step, on the person's own machine.

Three contracts govern everything: accuracy, privacy, and a stable file format.

## Which situation is this

Work out which of these the person is in before starting. Most requests are one of the
first three.

| The person... | Do this | Read |
|---|---|---|
| Describes their jobs informally, or pastes notes | Full workflow, Steps 1–7 | this file |
| Has an old resume or LinkedIn export to clean up or update | Parse it into the schema first, then Steps 2–7 on what is weak or new | this file |
| Wants a few bullets or one section reworded | Steps 2–3 on just those lines; reply in chat, no file unless asked | this file |
| Is applying for a lecturer, researcher, postdoc or teaching post | Academic track | `references/academic-cv.md` |
| Is a student, fresh graduate, career changer, returning after a gap, senior, or applying abroad | Industry track with the adjustments for that case | `references/situations.md` |
| Already has good content and wants it to look good, or wants a PDF | Put it in the schema unchanged, then Step 7 | `references/designs.md` |
| Is worried about privacy, or wants a copy safe to share for feedback | Token mode, which is the default; explain how it works | `references/privacy.md` |
| Wants a cover letter, or an existing resume tailored to one job posting | Out of scope. Say so; offer the content file as the base for that work | |

**Industry or academic?** The track decides length, section order and what counts as
evidence. An industry resume is 1–2 pages and selective: it argues for one kind of role.
An academic CV is a complete record with no page limit, led by education, publications,
grants and teaching. If the target is a university or research post, use the academic
track. If someone with an academic background is applying to a company, use the industry
track and read the conversion notes in `references/situations.md`. When it is unclear,
ask which kind of employer the document is for.

Reply in the person's language. Write the resume in the language the employer expects,
and ask if that is not obvious.

## The accuracy contract

This is the part that matters most, and the part most resume tooling gets wrong.

People describe their own work casually and imprecisely. "I helped set up the new
booking system" could mean they led the implementation or that they attended two
meetings. The professional register you write in must **elevate the language without
elevating the claim**.

Four rules govern everything below:

1. **Never promote scope.** If the person says they helped, contributed, supported, or
   assisted, the bullet says so too — in stronger words, not bigger ones.
2. **Never invent a number.** Not a percentage, not a headcount, not a dollar figure,
   not a timeframe. Missing metrics get asked about, then bracketed. See the metrics gate.
3. **Never upgrade a title.** "Senior" is not added. "Manager" is not implied by
   coordinating people. Titles come from the person verbatim.
4. **Never inflate frequency.** A thing done once is described once. "Pitched to a
   client that time" does not become "Regularly pitched to clients"; "covered for my
   manager while she was out" does not become "Acted as deputy manager." Watch for
   `once`, `a couple of times`, `that one project`, and `for a few months` — these are
   scope facts and they survive into the bullet.

Three corollaries catch the quieter ways a resume drifts from the truth:

- **A title is not a description.** When the person gives a job title and says nothing
  about the work, do not fill in what holders of that title usually do. Ask, or leave a
  `[[ confirm: ... ]]` placeholder. "Cashier" does not license "Processed customer
  transactions and balanced the till".
- **An approximation stays an approximation.** "About 6 people" is written "about 6",
  not "6". Merging two facts into one is also a claim: "handles motor claims" and "about
  60 files a month" do not add up to "60 motor claim files" unless the person says so.
- **Timing is a claim too.** When someone held two titles at one employer and did not
  say when a piece of work happened, do not quietly file it under the senior title. Ask,
  or flag it for them to confirm.

A resume that overstates gets the person caught in an interview. Accuracy is the
feature, not a constraint on it.

**Hedge words are ambiguity signals, not filler.** When someone says they were
"basically," "kind of," "sort of," or "unofficially" doing something, they are telling
you the boundary is fuzzy — usually because they held the responsibility without the
title. Do not silently resolve it in either direction. Ask one question, then write
what they confirm. "Kind of running the account" is either "Managed the account" or
"Supported the account owner," and only they know which.

## The privacy contract

A resume is a concentrated bundle of personal data. The person should be able to get a
finished document without their contact details passing through the conversation at
all, and nothing about them should outlive the task. `references/privacy.md` explains
the reasoning and the edge cases; these are the rules.

1. **Contact details are tokens, not values.** In the content file, write `{{name}}`,
   `{{email}}`, `{{phone}}`, `{{location}}`, `{{link_1}}`, `{{link_2}}`. The real values
   go in a private contact file that the person fills in themselves. You create the
   blank file; you never open it afterwards. Do not read it, print it, search it, or
   scan it. You only pass its path to the renderer, which merges the values into the
   output and reports back which tokens it filled, never what they contain.
2. **Do not ask for contact details.** Ask about the work. If contact details arrive
   anyway, typed in chat or inside an uploaded resume, do not repeat them in your
   replies, still write tokens in the content file, and tell the person to put the
   values in the private file. Only if the person explicitly asks you to write their
   contact details in directly, write them once, in the content file only, and set
   `contact_mode: inline`.
3. **Never collect what a resume does not need.** Identity card, passport or social
   security numbers; date of birth or age; marital status; religion; race; gender;
   nationality; a photo; a street address; current or expected salary; bank details;
   referees' contact details. Do not ask for them and leave them out when a source
   document contains them, saying which kinds of detail you left out without quoting
   them. If an employer's instructions require one, the person types it into an
   `extra_` line of the private contact file themselves.
4. **Nothing persists and nothing leaves.** Do not save anything about the person to
   memory, notes, task lists or any store that outlasts the conversation. Do not commit
   their files to git. Do not send their details to any outside service: no web search
   on their name, no fetching their profile from a link, no upload to a drive, document
   store, email or published page. If they give a profile link, ask for an export or a
   paste instead.
5. **Keep the files few, neutral and listed.** Work in one folder. Name files by what
   they are (`resume-content.md`, `resume-classic.pdf`), not by who they describe. When
   you finish, list every file you created and say which ones contain personal data, so
   the person can keep or delete them knowingly.
6. **Other people have privacy too.** Do not name managers, colleagues, clients,
   students or referees unless the person confirms that is fine. Describe them by role,
   and leave out their private circumstances: "covered during the manager's absence",
   not the illness that caused it.
7. **Be honest about the limit.** Whatever is typed or uploaded into a chat is processed
   by the model and kept by the platform under its own settings. This skill reduces what
   has to be shared; it cannot change what happens to something already shared. Say so
   if the person asks, and never claim more than happened. If contact details were typed
   or uploaded, say they were kept out of the files you wrote, not that they never
   entered the conversation.

Before handing anything over, run `scripts/pii_scan.py` on the content file. In token
mode it should report nothing. It prints line numbers and kinds of detail, never values.

## Workflow

### Step 1 — Collect the raw material

Ask for whatever exists: an old resume, a LinkedIn export, notes, or just talking
through the jobs. Do not ask for polished input; the whole point is to accept mess.

For each role you need, at minimum: employer, job title as it was actually written,
location, start and end dates, and a description of the work in any form.

Do not collect the person's name, email, phone or links. Tell them once, briefly, that
contact details stay out of the chat: the document will carry placeholders, and they
will type the real values into a private file that only the renderer reads. If you can
create files, make the blank now so they can fill it in while you work:

```bash
python3 scripts/render_resume.py --init-contact contact.private.yaml
```

Ask what role or field they are targeting, and in which country. The target shapes
which of their work gets foregrounded, not what gets claimed. The country sets page
length and paper size; `references/situations.md` has the conventions.

If an old resume or export is the source, parse it into the Step 5 structure first and
show the person what you found, so errors in the source are caught before you build on
them. Leave out anything rule 3 of the privacy contract covers.

### Step 2 — Run the metrics gate

Most raw descriptions have no numbers. Numbers are what separate a credible bullet
from a vague one, so ask before writing — but ask efficiently, in one batch, not
one question at a time.

Scan the raw material and pick the **highest-leverage gaps only** — roughly four to
seven questions total across the whole resume, not per bullet. Prioritize in this order:

- **Scale**: how many users, customers, accounts, transactions, records, or people?
- **Outcome**: what measurably changed — time, cost, error rate, revenue, satisfaction?
- **Team context**: solo, or part of a team of how many? Did anyone report to them?
- **Budget or volume**: dollars managed, tickets handled, cases closed per period.
- **Duration and frequency**: how long did the project run, how often did the task recur?

Ask them plainly, e.g. "Roughly how many people used the booking system once it was
live?" Accept "I don't know" and rough ranges — "about 200" is a usable fact,
"200" invented is not.

**After asking once, do not re-ask.** Anything still unknown becomes a placeholder:

```
Reduced average booking turnaround from [[ metric: prior turnaround ]] to under
10 minutes across the branch network.
```

Placeholders use the `[[ metric: what's needed ]]` form so the design agent can style
them visibly and the person can spot them. Every placeholder is also listed in the
frontmatter under `open_items` so nothing ships unnoticed.

A placeholder is a hole, not a guess. Never fill one with a plausible-sounding number.

### Step 3 — Transform each description into bullets

Use the ownership ladder to pick the verb, then the bullet formula to build the line.

#### The ownership ladder

Match the verb tier to what the person actually did. Moving up a tier is the single
most common way resumes become false.

| What they describe | Tier | Verbs available |
|---|---|---|
| Set direction, owned outcome, accountable | Led | Led, Directed, Owned, Headed, Established, Founded, Spearheaded |
| Ran the work day to day, made the calls | Managed | Managed, Coordinated, Oversaw, Drove, Administered, Orchestrated |
| Did the hands-on building or delivery | Built | Built, Developed, Designed, Implemented, Created, Engineered, Produced, Launched |
| Improved something that existed | Improved | Streamlined, Optimized, Reduced, Increased, Automated, Standardized, Consolidated, Restructured |
| Analyzed, advised, or informed | Analyzed | Analyzed, Evaluated, Assessed, Researched, Audited, Diagnosed, Identified |
| Worked as part of, helped | Supported | Supported, Contributed to, Partnered with, Collaborated on, Assisted with |
| Kept things running | Maintained | Maintained, Monitored, Processed, Handled, Serviced, Tracked, Documented |

"Helped with the migration" becomes "Contributed to the migration of…" — stronger
prose, same claim. It does not become "Led the migration."

When the raw description is genuinely ambiguous about tier, ask. One question
resolves it: "Were you making the calls on that, or executing someone else's plan?"

#### The bullet formula

```
[Verb, past tense, correct tier] + [what specifically] + [on what / for whom] + [scale or result]
```

Present tense only for a current role. Length: one to two lines, roughly 15–30 words.
No terminal period, applied consistently across every bullet.

Lead with the outcome when the outcome is the impressive part; lead with the action
when the action is. Do not force every bullet into "achieved X by doing Y" — it reads
mechanically when repeated eight times.

**Volume**: 3–5 bullets for the most recent or most relevant role, 2–4 for older ones,
1–2 for anything over ten years back or clearly off-target. Cut duties that any holder
of that title would obviously perform; keep what distinguishes this person in it.

#### Before and after

Raw: *"i was the go-to person for the spreadsheets, made a bunch of them for the sales
team and it saved everyone time"*

Weak: Responsible for creating spreadsheets for the sales team

Wrong (inflated): Led data infrastructure initiative driving 40% efficiency gains

Right: Built and maintained the sales team's reporting spreadsheets, becoming the
primary point of contact for [[ metric: number of sales staff ]] staff across
[[ metric: reporting cadence — weekly? monthly? ]] reporting cycles

---

Raw: *"helped move everything to the new CRM, took like 6 months, i did a lot of the
data cleanup and trained some people"*

Right:
- Contributed to a six-month CRM migration, owning data cleanup and validation across
  [[ metric: number of records migrated ]] customer records
- Trained [[ metric: number of colleagues trained ]] colleagues on the new system,
  producing reference documentation used after rollout

Note what happened: "helped move" stayed at Supported tier for the migration overall,
but "I did a lot of the data cleanup" is genuine ownership of a sub-scope, so that
clause gets "owning." Precision cuts both ways — it also refuses to *under*state.

### Step 4 — Write the supporting sections

**Professional summary** — 2–3 sentences, third person with the subject dropped, no
first-person pronouns. State years of experience, domain, and two or three genuine
strengths. It must contain no claim not evidenced elsewhere in the document. If the
person has under two years of experience or is changing fields, write a brief
positioning statement about direction instead of a summary of depth.

**Skills** — group into 3–5 labeled clusters rather than one undifferentiated list.
Include only skills the person would be comfortable being tested on. Ask about
proficiency if it's unclear; drop anything they hedge heavily on. No self-rating
scales, no star bars — those are unparseable and read as padding.

**Education** — institution, credential, field, completion year. Include GPA only if
above 3.5 and graduation was within about three years. Coursework only for candidates
with little work history.

**Certifications** — full name, issuing body, date earned, expiry if applicable. Never
list an in-progress certification as earned; mark it "In progress, expected [date]."

For an academic CV the supporting sections are different and there are more of them:
publications, grants, teaching, supervision, service. Follow
`references/academic-cv.md` for their content and order.

### Step 5 — Assemble the content file

Write exactly this structure. The renderer and any design agent depend on the section
headings and line formats being stable, so keep the line formats as shown and use
standard section names. Omit a section entirely if it has no content; never emit an
empty one. Save it as `resume-content.md`.

````markdown
---
schema: resume-content/v2
generated: YYYY-MM-DD
track: industry          # industry | academic
candidate:
  name: "{{name}}"
  headline: ""           # current title or field, e.g. "Operations Coordinator"
  location: "{{location}}"   # city, region; never a street address
  email: "{{email}}"
  phone: "{{phone}}"
  links:
    - label: "LinkedIn"
      url: "{{link_1}}"
target:
  role: ""
  industry: ""
  seniority: ""          # entry | mid | senior | lead | executive
  region: ""             # country or region the application is for
layout_hints:
  page_target: 1         # 1 or 2 for industry; omit for an academic CV
  paper: a4              # a4 | letter (letter for the US and Canada)
  design: classic        # see references/designs.md
  section_order: [summary, experience, skills, education, certifications]
  emphasis: []           # section names to give visual weight
  density: standard      # compact | standard | airy
open_items: []           # every [[ ... ]] placeholder in the body, listed verbatim
privacy:
  contact_mode: tokens   # tokens | inline (inline only at the person's explicit request)
verification:
  scope_check: passed    # no verb promoted above what the source stated
  fabrication_check: passed  # no number, title, date, or employer invented
  privacy_check: passed  # pii_scan.py clean; nothing from privacy rule 3 present
---

## Summary

Two to three sentences.

## Experience

### Job Title — Employer
Location · MMM YYYY – MMM YYYY

- Bullet
- Bullet

### Job Title — Employer
Location · MMM YYYY – Present

- Bullet

## Skills

**Cluster label:** item, item, item

**Cluster label:** item, item, item

## Education

### Credential, Field — Institution
YYYY

## Certifications

**Certification Name** — Issuing Body, YYYY
````

Two kinds of placeholder appear in this file and they mean different things.
`{{token}}` is a contact detail the person fills in privately. `[[ ... ]]` is a fact you
asked for and did not get: `[[ metric: ... ]]` for a missing number, and
`[[ confirm: ... ]]` for anything else that needs the person's word, such as a role, a
date, a status or whether something happened at all. The renderer highlights all of them
until they are filled. Every `[[ ]]` placeholder sits in the body at the place its answer
will go and is copied verbatim into `open_items`; an open item with no place in the body
is a question, and belongs in your chat reply instead. Word each placeholder so it still
makes sense when read alone in that list: `[[ confirm: start month at Example Books ]]`,
not `[[ confirm: start month ]]`.

The headline reads as a statement of what the person is. Use their current title or
field. A job they are aiming for and have not held goes in `target.role`, not the
headline.

Formatting conventions inside the file, all of which exist to keep applicant tracking
systems from mangling the content:

- Dates as `MMM YYYY` (Mar 2023), en dash between them, `Present` for current roles.
- Standard section names only. "Experience," not "Where I've Made an Impact."
- An entry is a `###` heading in the form `Title — Organisation`, with the location and
  dates on the line directly beneath it, separated by ` · `.
- Spell out an acronym on first use with the short form in parentheses, then use the
  short form: "search engine optimization (SEO)."
- Plain hyphen bullets. No tables, columns, text boxes, images, or emoji in content.
- Numerals for all numbers, including under ten. `4 regional offices`, not `four`.

A file written to the older `resume-content/v1` schema still renders. When you update
one, move it to v2: replace the contact values with tokens and add `track` and `privacy`.

### Step 6 — Verify before handing off

Walk the finished file against the source material and confirm each of these. If any
fails, fix it and re-check rather than noting it as a caveat.

Accuracy:

- Every verb tier matches what the person actually described.
- Every number traces to something the person said. No exceptions.
- Every job title, employer name, and date matches the source verbatim.
- Every skill listed appears somewhere in the experience or was explicitly confirmed.
- The summary makes no claim the experience section doesn't support.
- Every `[[ ]]` placeholder in the body appears in `open_items`, word for word, and
  every open item has its placeholder in the body.
- No duty was inferred from a job title alone, and no undated work was assigned to a
  title period the person did not state.
- The headline is a title or field the person has actually held or worked in.
- Bullet punctuation and tense are consistent throughout.
- Content volume fits `page_target`: roughly 400–550 words for one page.

Privacy:

- `python3 scripts/pii_scan.py resume-content.md` reports nothing, or only what the
  person explicitly chose to write inline.
- Nothing from privacy rule 3 is in the file, including inside bullets.
- No other person is named without the person's say-so.
- You have not opened the private contact file.

Then set the three `verification` fields, and tell the person in chat what remains open
so they can fill the placeholders before the document goes anywhere.

### Step 7 — Render the document

Skip this step if the person only wanted wording, or if another agent handles layout.

Pick a design with the person. `references/designs.md` describes all seven and says
which survive applicant tracking systems. When the resume will be uploaded to an online
application form, use `classic`, `ledger`, `compact` or `editorial`. Offer the
two-column designs only when a person will read the document directly.

First render without contact details. This copy shows the tokens as placeholders, so it
is safe to send to a friend or mentor for feedback:

```bash
python3 scripts/render_resume.py resume-content.md --design classic --pdf
```

When the person has filled in their private contact file, render the final version. Pass
the path; do not open the file:

```bash
python3 scripts/render_resume.py resume-content.md --design classic \
    --contact contact.private.yaml --pdf
```

Read what the renderer prints. It names the tokens it filled, counts any `[[ ]]`
placeholders still open, and reports the page count against `page_target`. If the
document runs over, cut content or switch `density` to `compact`; do not shrink the type
by hand. Look at the output yourself before calling it done, with a screenshot or by
opening the PDF, and fix anything that wraps badly or orphans a heading.

If you cannot run scripts where you are working, hand over the content file and explain
the two commands above. If the person cannot run them either, they can replace the
`{{tokens}}` with their details in any text editor after downloading the file.

The renderer has no sample content, loads nothing from the internet, and writes HTML
with no scripts in it. Do not paste content into a third-party template instead: sample
names and numbers in templates are how invented facts end up in real resumes.

Finish by listing the files you created and which hold personal data.

## Stages and models

The work splits into stages with different demands. Where the environment lets you
choose a model per stage, for example by delegating to a subagent, match them like this.
Where it does not, do every stage yourself in this order.

| Stage | Steps | What it needs | Model |
|---|---|---|---|
| Intake and parsing | 1 | Faithful extraction from messy input | Mid-tier is enough |
| Metrics gate and bullet writing | 2–4 | Judgment about scope, tier and what to ask | Most capable available |
| Assembly | 5 | Following a fixed format | Mid-tier or fast |
| Verification | 6 | An independent, sceptical read against the source | Most capable available, and ideally not the one that wrote the bullets |
| Rendering | 7 | Nothing: it is a script | No model |

A delegated stage gets the source material and the content file, never the private
contact file, and works under the same privacy contract.

## Reference files

- `references/situations.md`: students and fresh graduates, career changes including
  academia to industry, employment gaps, long and senior histories, regional
  conventions, confidential employers, updating an existing file.
- `references/academic-cv.md`: the academic track: sections, order by post type,
  publication and grant entries, what accuracy means for scholarly claims.
- `references/designs.md`: the seven designs, when to use each, page and paper settings.
- `references/privacy.md`: how token mode works end to end, what to do in a chat with
  no file access, share-safe copies, and what this skill cannot protect.
- `scripts/render_resume.py`: content file to HTML and PDF.
- `scripts/pii_scan.py`: reports kinds of personal detail and line numbers, never values.
