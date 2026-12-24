Your resume is drafted and fits on one A4 page, aimed at F&B supervisor jobs.

**Fill these in before you send it** (they're highlighted in the document):
1. How many customers or orders the cafe gets on a typical day.
2. What you're in charge of on shift, and how many staff are on with you.
3. What you did for the new POS system, such as menu entry, testing or showing staff how to use it.
4. The month you started at Example Books.
5. The month you left.

If you don't know a number, a rough one you can defend is fine. Otherwise delete that phrase.

**Contact details:** I left your name, phone and email out of the files, and the resume shows placeholders for them. Type them into `contact.private.yaml`, along with your town or city, then run:

```bash
python3 .claude/skills/resume-builder/scripts/render_resume.py resume-content.md --design classic --contact contact.private.yaml --pdf
```

You can also send me "render it with my contact file", and I'll pass the file to the script without opening it. I left your IC number out altogether. A resume doesn't need it, so only add it if an employer specifically asks.

**Check the wording:**
- I wrote "helped set up" for the POS and "covered for the manager for one week", without calling you acting manager.
- I put both cafe roles under one entry, because you didn't say whether the training, POS work or cover happened before or after your promotion.
- I assumed opening the store and the cash count are things you do now.

**Files in this folder:**

| File | What it is | Personal data |
|---|---|---|
| `resume-content.md` | The content file you asked for | Work and education history, no contact details |
| `resume-classic.pdf` | Draft PDF | Same as above |
| `resume-classic.html` | Web page version of the draft | Same as above |
| `contact.private.yaml` | Blank, for your contact details | None until you fill it in |