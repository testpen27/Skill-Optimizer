# old-macro-stopped (with skill, run 1)

> old spreadsheet macro from like 2018 just stopped doing anything this year, nobody edited it. the script editor shows the code is still there. what happened and how do i get it going again

A few things can cause this with zero code changes. Given it's from 2018 and broke specifically *this year*, the most likely culprit is a platform shutoff, not something subtle in your logic. Check these in order:

**1. Rhino runtime deprecation (most likely for a 2018 script)**
Google's old Rhino JS engine stopped executing entirely on **January 31, 2026**. Old bound scripts often still have it set. Check:
- In the script editor, click the gear icon (Project Settings) or open `appsscript.json` (View > Show manifest file)
- Look for `"runtimeVersion": "DEPRECATED_ES5"`
- If present, that's your answer — change it to `"V8"`, save, and re-run

This matches the timing exactly: a script untouched since 2018 would run fine right up until that cutoff, then just stop with no error anyone sees.

**2. If it's an installable trigger, check who owns it**
Triggers run under the authorization of whoever created them, not "the spreadsheet." If it's a time-based or onEdit-installable trigger (not a plain menu macro):
- Open the script editor as the original creator if you can, and check **Triggers** (clock icon) — triggers are only visible to the account that installed them
- Check **Executions** (left sidebar) for error history — this is the only way to see why a trigger run failed
- Common cause: the trigger got auto-disabled after repeated failures, or the creator's account lost edit access to the file

**3. Re-authorization / scope issue**
If the script calls anything beyond the spreadsheet itself (email, external fetch, another file), and Google's permission model changed, it may be stuck needing re-consent. Try running any function manually from the editor (select it in the dropdown, click Run) — if it prompts for authorization, click through "Advanced > Go to [project] (unsafe) > Allow." That alone sometimes revives it.

**To diagnose fast:** open the script editor, select a key function from the dropdown, hit Run, and see what happens — a clear error, a silent no-op, or an auth prompt. That result tells you which of the above it is. Can you check the manifest file (`appsscript.json`) for the runtime version first? That's the quickest single check and most likely the actual fix.
