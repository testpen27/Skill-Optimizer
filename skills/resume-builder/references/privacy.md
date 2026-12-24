# Privacy: how it works and where it stops

Read this when the person asks how their details are protected, when you are working
somewhere without file access, or when a case is not covered by the seven rules in
`SKILL.md`.

## Contents

- Why contact details are handled differently from work history
- Token mode, end to end
- Working in a chat with no file access
- When details arrive anyway
- Share-safe copies
- Details that do not belong on a resume
- Other people in the document
- Cleaning up
- What this skill cannot protect

## Why contact details are handled differently from work history

You cannot write someone's resume without reading about their work, so the work history
has to pass through the conversation. Their phone number, email and name do not. Nothing
about wording a bullet depends on them. So the two are split: the model handles the part
it must see, and a script on the person's own machine handles the part it need not.

That is the meaning of "you can write it, but you cannot read it". You write the
placeholder and the blank file. The person writes the values. The renderer joins them.

## Token mode, end to end

1. You create the blank private file:
   `python3 scripts/render_resume.py --init-contact contact.private.yaml`
2. The person opens it in a text editor and types their details. They do not paste it
   into the chat.
3. You write the content file with `{{name}}`, `{{email}}`, `{{phone}}`, `{{location}}`,
   `{{link_1}}`, `{{link_2}}` wherever those details belong.
4. You render with `--contact contact.private.yaml`. The renderer fills the tokens and
   prints which keys it filled. It never prints a value.
5. A token with no value in the private file is left off the header. A token used in the
   content file but missing from the private file stays visible and highlighted.

Your side of the bargain: after creating the file, never open it. That means no reading
it, no printing it, no searching inside it, no copying it, no passing it to
`pii_scan.py`. If the render looks wrong in the header, ask the person to check the file
themselves. Do not open the rendered final HTML or PDF to "check the contact line"
either; check layout on the token copy, which has the same structure.

The token names are fixed for the header. The person may add `extra_1`, `extra_2` lines
for something an employer explicitly requires, such as an identity number on a
government form. Those print under the contact line exactly as typed.

## Working in a chat with no file access

In a plain chat you cannot create a file on the person's machine and they cannot run
the renderer inside your sandbox without uploading the private file, which would put its
contents in front of you. Choose in this order:

1. **Tokens they replace themselves.** Give them the finished content, or a rendered
   file with the tokens still showing, and tell them to replace each `{{token}}` in a
   text editor or with find-and-replace after downloading. This keeps their details out
   of the chat entirely and is the default.
2. **Tokens they render themselves.** If they have Python on their computer, give them
   the skill's two scripts and the commands. Same protection, nicer result.
3. **Inline, at their request.** If they decide the convenience is worth it and tell you
   to put their details in, do it: write them once into the content file, set
   `contact_mode: inline`, and do not echo them in your replies. This is their choice to
   make. Do not talk them out of it and do not suggest it first.

## When details arrive anyway

People paste old resumes. Those contain everything. When that happens:

- Use the work history. Do not quote the contact block back.
- Write tokens in the content file as usual.
- Tell them, by category, what you set aside: "I left out the phone number, home address
  and date of birth from the old version. Put the phone number in the private file; the
  other two are better left off."
- Do not lecture. One sentence is enough.

## Share-safe copies

A render without `--contact` shows the tokens as highlighted placeholders. It is the
right thing to send to a friend, a mentor or a career adviser for feedback, or to post
in a forum asking for critique. If the person wants to hide more than contact details,
offer to generalise in the content file itself: employer names become descriptions ("a
regional freight forwarder"), a small university becomes "a public university". Never
alter dates or titles to anonymise; that damages the accuracy contract.

## Details that do not belong on a resume

Do not collect, and leave out when found: identity card, passport or social security
numbers; date of birth or age; marital status and number of children; religion; race or
ethnicity; gender; nationality; a photo; a street address; current or expected salary;
bank details; health information; referees' names and phone numbers.

Two reasons. Each of these is either useful to an identity thief or a basis on which an
employer could discriminate, and none of them is evidence of ability to do the job.

Some employers and some countries do ask for a few of these. When the person says an
application requires one:

- Believe them; it is their application.
- Have them type it into an `extra_` line of the private file, or onto the employer's
  own form. It does not need to pass through you.
- Visa or work-permit status is the one item that often does help. If the person wants
  it stated, a short line such as "Permanent resident, no sponsorship required" can go
  in the summary. That is a fact about eligibility, not an identity number.

## Other people in the document

A resume describes one person but mentions others. Default to roles: "reported to the
operations director", "supervised 3 master's students to completion". Name a manager,
client, student or collaborator only when the person confirms it is fine and it adds
something. Client names may also be covered by a confidentiality agreement; ask when a
bullet names one. Published co-authors are the exception: a citation is already public
and is written in full.

## Cleaning up

At the end, give the person a plain list:

- `resume-content.md`: work history, no contact details.
- `resume-<design>.html` and `.pdf` rendered without contact: safe to share.
- The final `.html` and `.pdf` rendered with contact: the full resume. Treat like any
  document with your phone number on it.
- `contact.private.yaml`: contact details. Delete it when you have your final PDF, or
  keep it somewhere that is not synced or shared.

Do not delete files yourself unless asked. Do not keep copies elsewhere.

## What this skill cannot protect

Be straightforward about this if asked.

- Anything the person types or uploads into a conversation is processed by the model and
  stored by the platform according to its own retention and training settings. The
  skill's rules govern what the model does next; they do not undo the sharing.
- The work history itself is personal data and the model has to read it.
- These are instructions the model follows, not a technical barrier. The private file is
  protected by the model not opening it and by the script not printing it, not by
  encryption.
- `pii_scan.py` is pattern matching. It catches the common forms and misses unusual
  ones.
- Once the final PDF is sent to an employer, its privacy is in the employer's hands.
