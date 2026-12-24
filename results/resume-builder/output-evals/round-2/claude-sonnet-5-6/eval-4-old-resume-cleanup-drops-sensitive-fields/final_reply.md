I've saved your cleaned-up CV content to `resume-content.md`, plus a one-page preview in `resume-classic.pdf`. It isn't ready to send yet, because your name, contact details and a few facts are still placeholders.

**What changed**
- I read "senior claims executive" as the Senior Claims Executive grade, a step up from your current job, not a director-level post. Tell me if you meant the latter.
- I replaced the objective with a short summary and tightened the bullets without claiming more than your old CV says.
- I left out your IC number, date of birth, age, marital status and children, religion, race, street address, expected salary, photo and referee. If an employer's form asks for any of these, give them there.

**For you to fill in** (highlighted in the PDF; edit them in `resume-content.md`)
1. **Start and end months** for both jobs. There are 3 blanks.
2. **Motor claims:** which types (own damage, third-party, theft) and which stages you handle, such as registration, assessment or settlement.
3. **E-claims portal:** what you did yourself, such as testing, training colleagues or moving files.
4. **Team leader cover:** what you do then, such as approvals, assigning files or handling escalations.

If you can't fill one of the last three, delete the phrase that introduces it too ("covering", "contributing" or "taking on").

**What would make it stronger for a senior role** (add only what's true)
- Turnaround time, backlog, settlement or customer results
- Any approval or authority limit
- Coaching or training newer staff
- Insurance qualifications or courses since the diploma, and the claims systems and languages you use

The current version is thin, especially the Claims Assistant job, so answers to these will matter more than any design change.

**Adding your contact details:** type them into `contact.private.yaml`, then run this from the same folder:

```bash
python3 .claude/skills/resume-builder/scripts/render_resume.py resume-content.md --design classic --contact contact.private.yaml --pdf
```

**Files**

| File | Personal data |
|---|---|
| `resume-content.md` | Employers and work history, no contact details |
| `resume-classic.pdf`, `resume-classic.html` | Same as above |
| `contact.private.yaml` | Blank until you fill it in |
| `old_resume.txt` (yours, unchanged) | All your sensitive details, so don't forward it |