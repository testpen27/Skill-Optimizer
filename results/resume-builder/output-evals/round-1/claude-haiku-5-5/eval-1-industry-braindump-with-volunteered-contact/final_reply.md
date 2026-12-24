The resume draft is ready, but it still needs your contact details and two facts before you send it.

**Files in this folder:**
- `resume-content.md`: the content, with contact details as placeholders. Contains your work history, so keep it private.
- `resume-classic.pdf` and `resume-classic.html`: a one-page draft without contact details. Safe to share for feedback, but it still shows the placeholders.
- `contact.private.yaml`: a blank file for your name, phone, email and location. Fill it in yourself in a text editor. I haven't opened it and won't.

**To finish:**
1. Fill in `contact.private.yaml`.
2. Run `python3 .claude/skills/resume-builder/scripts/render_resume.py resume-content.md --design classic --contact contact.private.yaml --pdf`

**Left as placeholders:**
- The month of the POS switch. I wrote 2025 because you said "last year", but please confirm the month.
- Languages you speak and write, for the Skills section.

**Choices I made:**
- Your IC number is not on the resume.
- The headline is "Supervisor, Food & Beverage" and the summary is short. Your duties are written as you described them, without added numbers or bigger titles.
- Your team size and daily customer count are not in the resume, since you couldn't answer. Add them later if you can, since numbers help supervisor applications.
- The skills list is short because you didn't mention many. Add anything you can actually do.

One correction: when I started the skill, I included your phone number and email in the request text. They're in the conversation now, but they aren't in the resume or any file.