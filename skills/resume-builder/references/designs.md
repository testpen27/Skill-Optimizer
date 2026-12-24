# Designs

Seven designs ship with the skill. Each is a stylesheet in `assets/designs/`; the
renderer builds the same HTML structure for all of them, so switching design never
touches the content. None contains sample content, web fonts, images or scripts.

## Contents

- Choosing
- The seven designs
- Page, paper and density
- Changing the accent colour
- Checking the result
- Where the designs came from
- Going further

## Choosing

Ask two questions.

**Will software read it before a person does?** Online application forms and large
employers pass resumes through an applicant tracking system (ATS) that extracts the
text. Single-column designs survive that. Two-column designs can come out with the
columns interleaved. If the answer is yes or unknown, stay with a design marked *safe*.

**What does the field expect?** A design that looks confident in a design studio looks
careless in an audit firm. When unsure, choose the quieter one.

Offer two or three designs that fit, not all seven, and render the one the person picks.
If they want to compare, render two and show both.

## The seven designs

| Design | ATS | Layout | Use it for |
|---|---|---|---|
| `classic` | safe | One column, centred serif header, ruled uppercase headings | The default. Corporate, government, finance, operations, healthcare, any online application |
| `ledger` | safe | One column serif, title and dates on one line, underlined links | Engineering, data, research, and every academic CV. Handles many pages well |
| `compact` | safe | One column sans, small type, one accent colour, name and contact side by side | Long technical histories that must fit one page; software and IT roles |
| `editorial` | safe | One column, centred serif, small-caps headings, wide margins | Writing, communications, consulting, policy, humanities. Needs short content; it spends space |
| `timeline` | fair | One column with dates in a left rail on a vertical line | Showing steady progression: promotions within one employer, a clear career path |
| `sidebar` | poor | Two columns, solid colour rail holding name, contact, skills, education | Resumes handed or emailed to a person: networking, referrals, small firms. One page only |
| `atelier` | poor | Two columns split by a hairline, light uppercase name, much white space | Design, architecture, fashion, creative roles with a portfolio. One page only |

In the two-column designs, the sections named Skills, Education, Certifications,
Languages, Awards and Professional Memberships go in the narrow column and everything
else in the wide one.

For an academic CV use `ledger`, or `classic` if the person wants a more traditional
look. Do not use the two-column designs or `timeline` for a document that runs past
two pages.

## Page, paper and density

These are set in `layout_hints` in the content file, or on the command line.

- `paper`: `a4` everywhere except the United States and Canada, which use `letter`.
- `page_target`: the renderer compares the PDF's page count to this and says when the
  document runs over.
- `density`: `compact`, `standard` or `airy`. This changes the base type size. Use it
  before cutting content when a document is a few lines over, and prefer cutting content
  when it is more than that.

Do not edit the stylesheets to squeeze a document onto a page. Type below about 9pt is
hard to read in print, and a resume that needs it has too much in it.

## Changing the accent colour

Add `accent: "#1a4f8b"` under `layout_hints`. It takes a six-digit hex colour and
applies wherever the design uses its accent: headings and rules in `compact` and
`timeline`, the rail in `sidebar`, links in `ledger`. Keep it dark enough to read as
text on white. `classic` and `editorial` are deliberately monochrome and ignore it.

## Checking the result

Render, then look. Check that:

- no heading sits alone at the bottom of a page;
- the contact line fits on one or two lines;
- highlighted `{{tokens}}` appear only in a copy meant for sharing, and highlighted
  `[[ metric ]]` placeholders have all been resolved in a final copy;
- the page count matches `page_target`.

For an ATS-safe design you can confirm the text order by copying all the text out of the
PDF and reading it top to bottom. It should read in the same order as the content file.

## Where the designs came from

The stylesheets are adapted from the MIT-licensed templates in
`yanliudesign/resume-builder-skill`, restructured to share one HTML structure and
stripped of sample content. See `assets/THIRD_PARTY_NOTICES.md`. Each source template
was read in full before being adapted; none contained scripts or outside requests.

## Going further

When the person wants something these seven do not offer:

- **A Word file.** Some employers and recruiters insist on `.docx`. If a Word-document
  skill is available, build the document from the content file with it, single column,
  standard headings. Leave the contact line as tokens for the person to replace in Word.
- **A different look.** If a design or theming skill is available, use its guidance to
  write a new stylesheet for the renderer's HTML structure, save it beside the others in
  the person's working folder, and keep the rules that matter here: one column for ATS,
  system fonts, no images, no scripts, nothing fetched from the internet.
- **A photo, icons, skill bars or rating dots.** Decline these. A photo invites bias and
  is personal data; icons and bars are unreadable to an ATS and make claims
  ("Excel: 4 of 5") that mean nothing and cannot be verified.
