I saved your CV content to `resume-content.md`, ordered for a research-led post: education, appointment, research interests, publications, grants, teaching, supervision, then conference presentations and service.

**How I treated your notes**
- **Content moderation paper:** it's listed as under review (submitted), so check it is still with the journal.
- **AI-generated news paper:** it's "in preparation", with no journal or quartile named. A hoped-for Q1 target isn't something a CV can claim.
- **h-index:** left out because I have no figure. If you want it in, add the number with its source and date, for example "Scopus, Dec 2026".
- **Internal grant:** I wrote that you led it, but left your formal title for you to confirm. Your FRGS role is also blank, since "on the grant" could mean several things.

**To fill in (17 placeholders, marked `[[ ]]`, also listed at the top of the file)**
- **Papers:** title and author order for both unpublished ones, plus the submission year.
- **Grants:** your roles, the project titles, the internal scheme's name and both amounts.
- **Teaching and supervision:** when you started teaching Media Law and Ethics, and your role for the master's students.
- **Missing sections:** research interests, conference presentations and service. Delete the last two if you have nothing for them.

**Worth doing before you apply**
- **Conferences and service:** a senior lecturer panel is likely to look for these, so add reviewing, committee work and talks if you have them.
- **Supervision and grants:** state your roles precisely, as these are likely to be checked closely.
- **University form:** public universities often have their own CV template or promotion-style criteria. If this one does, follow its headings.

**Contact details**
Type them into `contact.private.yaml`, not into this chat. It's blank now and will hold personal data once filled. `resume-content.md` has placeholders for your contact details, but it does include your surname in the citations and your career history.

When the placeholders are filled, this makes the PDF:

```bash
python3 .claude/skills/resume-builder/scripts/render_resume.py resume-content.md --design ledger --contact contact.private.yaml --pdf
```