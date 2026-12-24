I saved your academic CV content to `resume-content.md`, ordered for a research-led post: education, appointment, research interests, publications, grants, teaching, supervision. It passed the personal-details scan and renders, but **it isn't ready to send, because 12 placeholders are still open.**

**Placeholders to fill**
- **FRGS grant:** your role as written in the award, the project title and the amount. "I was on" doesn't say whether you were principal investigator, co-researcher or something else, and a panel will care.
- **Internal grant:** scheme name, project title and amount. I wrote your role as "Project Leader" from "I lead".
- **Submitted paper:** title and author order.
- **Paper in preparation:** authors and working title.
- **Master's supervision:** whether you were main or co-supervisor.
- **h-index:** the figure, the database and the date you checked it. "Decent" can't go on a CV, so delete the line if you'd rather not report it.

**Choices I made that you should check**
- The content moderation paper is listed as **under review**, submitted November 2026. If it has since been rejected or accepted, update it.
- The AI-news draft is **in preparation** with no journal or quartile named.
- I drew the research interests from your thesis and publications, so edit them to match how you describe your agenda.
- I assumed Malaysia (from the FRGS grant) and A4.
- The FRGS entry shows 2023–2026. If the project has been extended or has a final outcome, say so there.

**Worth adding if you have them**
- Conference presentations
- Journal reviewing, committee work and other service
- Professional memberships, awards and pre-2019 industry experience
- DOIs for the two published articles

Missing service and conference sections could weaken a senior lecturer application. Also check whether the university requires its own CV form or a particular language; if it does, follow that.

**Contact details and final PDF**
Put your details in `contact.private.yaml` yourself (`link_1` is for ORCID, `link_2` for a profile page). Then run:

```bash
python3 .claude/skills/resume-builder/scripts/render_resume.py resume-content.md --design ledger --contact contact.private.yaml --pdf
```

**Files**
- `resume-content.md`: your career details, with contact details as placeholders. Your surname and initial appear in the citations.
- `contact.private.yaml`: blank for now. It will hold personal data once you fill it in.