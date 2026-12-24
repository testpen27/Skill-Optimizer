# old-macro-stopped (with skill, run 2)

> old spreadsheet macro from like 2018 just stopped doing anything this year, nobody edited it. the script editor shows the code is still there. what happened and how do i get it going again

This sounds like a classic Apps Script "silently stopped firing" issue — let me pull up the debugging skill for this exact scenario rather than guess.
Most likely culprit given the timing: **the Rhino runtime was switched off on January 31, 2026.** A script written in 2018 was very likely created before V8 existed and may still be pinned to the old Rhino engine — those stopped executing entirely on that date, with zero code changes needed to trigger it. That timing lines up exactly with "worked fine for years, stopped this year, nobody touched it."

How to check and fix:

1. **Check the runtime.** In the Apps Script editor, click the gear icon (Project Settings) — or open `appsscript.json` via "Show manifest file" in project settings — and look for `"runtimeVersion"`. If it says `"DEPRECATED_ES5"`, that's Rhino. Change it to `"V8"`, save, and try running the function manually.

2. **If it's already V8 (or after switching), check for an authorization problem** — the second most common cause for an old trigger dying silently:
   - Open **Triggers** (clock icon, left sidebar) and see if the trigger is still listed, and whether it shows an error/warning icon.
   - Open **Executions** (also left sidebar) and look at the run history — this shows the actual error from the last attempts, scoped to whichever Google account is currently viewing it. If you're not the original account that set it up, you may see nothing even though it's still "installed" — try viewing as the account that originally created it.
   - If you see an authorization error: open the script editor, manually run the main function from the dropdown, and go through the OAuth consent prompt again (click through "Advanced > Go to [project] (unsafe) > Allow" if it's unverified). Editing or re-saving code does **not** re-trigger this prompt — only a manual run does.

3. **If the account that owns the trigger left, was suspended, or lost access to the file** — the trigger fails forever and failure-notification emails go only to that account's inbox (from `noreply-apps-scripts-notifications@google.com`), which is easy to miss. If that's the case, you'll need to delete the dead trigger and recreate it from an account that currently has edit access.

Start with step 1 (the manifest's `runtimeVersion`) since it's the fastest check and the most likely match for your timeline — want me to walk through it with you, or can you paste what `appsscript.json` currently shows?
