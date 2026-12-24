# The academic track

Use this for applications to universities and research institutes: lecturer, senior
lecturer, professor, postdoctoral and research posts, and for promotion files and grant
applications that ask for a CV. For a school teaching post, use the industry track with
the teaching adjustments at the end of this file.

## Contents

- How an academic CV differs
- What to collect
- Sections and their order
- Writing each section
- Accuracy in scholarly claims
- Privacy on an academic CV
- File format
- School teaching posts

## How an academic CV differs

| | Industry resume | Academic CV |
|---|---|---|
| Purpose | Argue for one kind of role | Record a whole scholarly career |
| Length | 1–2 pages | As long as the record; no target |
| Leads with | Summary, then experience | Education and appointments, then output |
| Evidence | Outcomes and scale | Publications, funding, teaching, supervision |
| Bullets | Verb-led achievement lines | Mostly lists of items in a citation style |
| Selection | Cut what does not serve the target | Include everything; order shows priority |

So the industry rules about volume and cutting do not apply. The accuracy contract
applies in full, and matters more: every line of an academic CV can be checked against a
public record.

## What to collect

Ask for whatever lists already exist. Academics usually have a publication list
somewhere: a profile page export, a reference manager, an old CV, an annual appraisal
form. Take it in any format.

For each item you need the facts a citation needs. If something is missing, ask once in
a batch, then use a placeholder exactly as in the industry track: `[[ metric: grant amount ]]`
for a number, `[[ confirm: role on the grant as written in the award ]]` for anything
else.

Also ask:

- What post is this for, and is it research-led, teaching-led or balanced? This sets the
  order.
- Which citation style does the field or the institution use? If they do not know, use
  the style their existing list is already in, and make it consistent.
- Does the institution supply its own CV template or form? If so, the content file
  should follow that form's sections and names.

## Sections and their order

Use these section names. Omit any with no content.

1. Education
2. Academic Appointments
3. Research Interests
4. Publications
5. Grants
6. Teaching
7. Supervision
8. Conference Presentations
9. Awards
10. Service
11. Professional Memberships
12. Industry Experience

Reorder by post type by setting `section_order` and moving the sections:

- **Research-led post or postdoc:** Education, Academic Appointments, Research
  Interests, Publications, Grants, then the rest.
- **Teaching-led post:** Education, Academic Appointments, Teaching, Supervision, then
  Publications and Grants.
- **Leadership or administrative post:** move Service up to follow Academic
  Appointments.
- **Early career with few publications:** keep Education first with thesis detail, and
  put Teaching before Publications if it is the stronger record.

A summary is unusual on an academic CV. Leave it out unless the institution's form asks
for a profile statement.

## Writing each section

**Education.** One entry per degree, most recent first. Under the doctorate, give the
thesis title. Name the supervisor only if the person wants to; it is conventional in
some fields and optional in others.

```markdown
### PhD, Field — Institution
YYYY

- Thesis: *Title of the thesis*
```

**Academic Appointments.** Title, institution and faculty, dates. These are usually
bare entries with no bullets; duties belong under Teaching and Service. Use the exact
rank as it appears on the appointment letter.

**Research Interests.** One line or a short list of areas. No sentences about passion.

**Publications.** Group under `###` sub-headings and number within each group, most
recent first:

- Peer-reviewed journal articles
- Books
- Book chapters
- Conference proceedings
- Other publications (reports, professional and popular writing)
- Under review
- In preparation

Write each as a full citation in one consistent style, with the person's own name in
bold and the DOI as a link when there is one:

```markdown
### Peer-reviewed journal articles

1. **Surname, A.**, & Coauthor, B. (2025). Title of the article. *Journal Name*, 12(2),
   101–120. [https://doi.org/...](https://doi.org/...)
```

Copy author order exactly. Do not tidy it.

**Grants.** One entry per grant: the person's role, the scheme and funder, the years,
then the project title and the amount as bullets. State the amount in the currency
awarded. If the person was not principal investigator, the role says so.

```markdown
### Co-investigator — Funder, Scheme Name
2023 – 2026

- Project: Title of the project
- Amount: RM 120,000
```

Keep awarded, pending and unsuccessful applications apart. List pending ones under a
"Pending" sub-heading with the submission date. List unsuccessful ones only if the
person's field expects it and they ask.

**Teaching.** One entry per course: course name and level, the person's role, the years
taught. Bullets are for facts that distinguish the entry: enrolment, a course they
designed or redesigned, a new mode of delivery. Teaching evaluation scores go in only
if the person supplies the figure and the scale.

**Supervision.** Counts by level and role, or a list if the institution expects names.
Students are third parties: default to counts ("3 master's students to completion as
main supervisor") and list names only when the person confirms the institution requires
it. Keep "completed" and "in progress" separate.

**Conference Presentations.** Title, event, place, date. Mark invited talks and
keynotes as such only when they were invited.

**Service.** Reviewing, editorial work, committees, examining, community and industry
engagement. Short lines with role, body and years.

## Accuracy in scholarly claims

The four accuracy rules carry over, and take these specific forms.

- **Publication status is a scope claim.** Published, in press, accepted, under review,
  submitted and in preparation are different things. Use the status the person states,
  and ask when it is unclear. "Sent it to the journal last month" is *under review*, not
  *forthcoming*. A paper being drafted is *in preparation*: it names no journal and says
  nothing about the rank or tier of the journal it is hoped for. "Probably for a Q1
  journal" is a hope, and stays out.
- **Author position is not yours to improve.** Never reorder authors, drop co-authors,
  or describe someone as lead author unless they are first or corresponding author and
  say so.
- **Grant role is the ownership ladder.** Principal investigator, co-investigator,
  project member, research assistant and named collaborator are different tiers. "I was
  on the grant" needs one question: "What was your role as written in the award?"
- **Never invent a metric.** No h-index, citation count, impact factor, journal
  quartile, indexing status or acceptance rate unless the person supplies the figure
  and its source and date. These change, and panels check them. Do not look them up on
  the person's behalf using their name; see privacy rule 4.
- **Supervision roles differ.** Main supervisor, co-supervisor and committee member are
  not interchangeable, and neither are "completed" and "ongoing".
- **Titles come verbatim.** Do not convert a rank to its supposed equivalent in another
  country's system. If the reader may not know the rank, leave it as written.
- **Invited means invited.** A talk accepted through an open call is a presentation.

When verifying in Step 6, check every publication line against the person's source list
character by character for author order, year, volume and pages.

## Privacy on an academic CV

Academic CVs are often posted publicly, which raises the stakes.

- Use tokens as usual. An institutional email and office address are normal on the final
  version; they go in the private contact file like any other contact detail.
- An ORCID or profile link is a contact link: `{{link_1}}`.
- Do not add a home address, personal phone number, date of birth, identity number,
  marital status or photo, even where older CVs in the field carry them. If an
  institution's own form demands one, the person types it into that form or an `extra_`
  line.
- Students and referees are named only with the person's confirmation.

## File format

Set `track: academic`, leave `page_target` out, and choose `ledger` or `classic`. A
sub-heading inside Publications is a `###` line with no dates line beneath it. Numbered
lists render as numbered lists.

## School teaching posts

A school teacher's application is an industry-track resume of 1–2 pages with these
changes:

- Put certification or registration near the top, in Certifications, with the issuing
  body and year, and move that section ahead of Skills.
- In Experience, state subjects and levels taught in the first bullet of each post.
- Class sizes, number of classes, and exam-cohort results are the natural metrics. Ask
  for them at the metrics gate; do not estimate them.
- Responsibilities beyond the classroom (head of panel, coordinator, club adviser) are
  real scope. Use the ownership ladder to word them: a head of panel *led* the panel; a
  panel member *contributed to* it.
- Never name pupils or identify a child in a bullet.
