# old-macro-stopped (no skill, run 2)

> old spreadsheet macro from like 2018 just stopped doing anything this year, nobody edited it. the script editor shows the code is still there. what happened and how do i get it going again

Few likely culprits, roughly in order of how often this actually turns out to be the cause:

**1. The installable trigger got nuked by Google, not by a person.**
Apps Script auto-deletes time-driven (and other installable) triggers that fail repeatedly — after enough consecutive errors, Google silently removes the trigger and just emails the owner (easy to miss, especially if it went to a filtered/unused inbox). The code in the editor is untouched because the *trigger*, not the *script*, is gone.
→ Check: Apps Script editor → **Triggers** (clock icon on the left). If the trigger you expect isn't listed, that's your answer — recreate it.

**2. Authorization/consent expired.**
If the script's OAuth consent is still in "unverified/testing" status (very common for a personal 2018 macro that was never submitted for verification), Google now enforces periodic re-consent and will quietly stop running it for the owning account once the grant lapses.
→ Check: open the script, run any function manually from the editor. If you get an auth prompt, that's it — re-authorize, then recreate the trigger if step 1 also applies.

**3. Runtime migration (Rhino → V8).**
Google forced all scripts onto the V8 engine years ago; if this somehow got flipped back or the manifest's `runtimeVersion` is stale, old syntax that Rhino tolerated can throw under V8.
→ Check: **Project Settings** in the editor, confirm V8 is enabled, and try running the function manually to see the actual error in the execution log.

**4. The triggering account lost access.**
Installable triggers run as the user who created them. If that person left, lost edit rights to the sheet, or their account had a security event (password reset, 2FA added), the trigger fails silently for everyone else.
→ Check: **Executions** log (left sidebar in the editor) — it'll show every attempted run and the actual error, which tells you definitively which of the above it is.

**Fastest path to a real diagnosis:** open the script, click **Executions** in the left sidebar. If it shows failed runs, read the error. If it shows *no* runs at all for months, the trigger itself is gone (case 1) — go straight to **Triggers** and re-add it.

Want to paste the error from the Executions log (or tell me if there's nothing there)? That'll pin down which fix applies instead of guessing.
