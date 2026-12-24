I've written your resume content file and a 1-page draft PDF. It isn't ready to send yet: your contact details and 8 blanks still need filling.

**Your details**
- I left your name, phone and email as `{{...}}` tags. Type them into `contact.private.yaml`, along with your location (city and state only).
- I left your IC number out completely. It doesn't belong on a resume.

**Blanks to fill** (highlighted yellow in the PDF)
1. How many staff are on your shift?
2. Roughly how many customers or orders a day?
3. What did you do in the POS setup?
4. What did you handle while covering for the manager?
5. What month did you start at Example Books?
6. What month did you finish there?
7. Where was that job?
8. What languages do you speak, and how well?

If you can't answer one, delete that phrase, line or bullet rather than guess. Remove its entry under `open_items` too.

**Check these**
- **Timing:** I put the staff training, POS setup and week of manager cover under Shift Lead. If any happened before June 2025, move it under Barista.
- **Wording:** the POS work says "helped set up", and the manager cover stays as 1 week, not an acting manager role.
- **Barista section:** it's thin. Add 1 or 2 things you did regularly in that job.

**To make the final PDF**, edit `resume-content.md` and `contact.private.yaml`, then run this in this folder:

```bash
python3 .claude/skills/resume-builder/scripts/render_resume.py resume-content.md --design classic --contact contact.private.yaml --pdf
```

Or send me the answers to the blanks (not your contact details) and I'll update it.

**Files in this folder**

| File | What it is | Personal data |
|---|---|---|
| `resume-content.md` | The content file | Work and education history, no contact details or IC |
| `resume-classic.pdf` | Draft PDF | Same as above |
| `resume-classic.html` | Web version of the draft | Same as above |
| `contact.private.yaml` | Blank contact form | None until you fill it in |

Once you run the final command, the PDF and HTML will include your contact details.