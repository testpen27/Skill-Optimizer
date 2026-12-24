# old-macro-stopped (no skill, run 1)

> old spreadsheet macro from like 2018 just stopped doing anything this year, nobody edited it. the script editor shows the code is still there. what happened and how do i get it going again

Quick disambiguation first, since it changes the answer a lot: when you say "script editor," is this a **Google Sheet with Apps Script** (the editor opened via Extensions → Apps Script), or an **Excel file with VBA** (Alt+F11 editor)? Your phrasing ("script editor," no mention of Trust Center/security warnings) points to Google Apps Script, so I'll assume that — tell me if it's actually Excel.

For old Google Apps Script automations, the code being intact while it silently stops running is almost always one of these:

1. **The authorization token got revoked.** If nobody touched the script and it just quietly died, this is the most common cause. Google revokes a script's OAuth grant when: the account did a security checkup / "remove access" cleanup, the password changed, or — very commonly — the app sat unused long enough that Google's inactive-grant policy pulled the plug. The code is still there because revocation doesn't touch code, just permissions.

2. **An installable trigger (time-driven, onEdit, onFormSubmit) got auto-disabled.** Apps Script disables a trigger after it fails repeatedly (e.g., hitting a quota, an error in execution) and emails the owner a "Summary of failures" notice. If that trigger is gone or disabled, the script never fires even though it's 100% intact.

3. **Something it depends on moved/renamed/shut down** — a referenced sheet tab renamed, a linked external API that got sunset, a source file moved to a different Drive location/owner.

How to diagnose (takes 2 minutes):
- Open the script, check the **Executions** log (clock-with-list icon, or View → Executions) — this shows every recent run attempt and the actual error, which will usually point straight at the cause.
- Check **Triggers** (alarm-clock icon) — confirm the trigger you expect still exists and isn't flagged as disabled.
- Search your email for messages from Google/Apps Script about "trigger failure" or "authorization" around when it stopped.

How to fix:
- Open any function in the editor and click **Run** manually — if the token was revoked, it'll immediately prompt you to re-authorize; grant it and you're usually done.
- If the trigger was deleted/disabled, recreate it under Triggers → Add Trigger pointing at the same function.
- If it's a dependency (renamed sheet, dead API), fix that specific reference.

Want me to walk through the Executions log output with you once you check it, or is this actually an Excel/VBA macro?
