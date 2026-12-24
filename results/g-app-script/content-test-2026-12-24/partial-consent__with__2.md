# partial-consent (with skill, run 2)

> when users first click my custom menu in the spreadsheet they get the google permission screen, and some of them untick 'send email on your behalf'. then the Approve button half works, it updates the row but crashes on the email. how do i handle that

Two things are going on: the row update happens before the email send, so when `MailApp`/`GmailApp` throws, the function has already committed the sheet write — and that's actually the behavior you want, you just need to catch the failure instead of letting it crash the whole function. Here's the pattern:

```javascript
function approveRow() {
  const ui = SpreadsheetApp.getUi();

  updateRowStatus_();           // always do this first — it must not depend on email succeeding
  SpreadsheetApp.flush();       // make sure the write is visible even if the next step fails

  const authInfo = ScriptApp.getAuthorizationInfo(ScriptApp.AuthMode.FULL,
    ['https://www.googleapis.com/auth/script.send_mail']);   // use gmail scope string if you use GmailApp instead

  if (authInfo.getAuthorizationStatus() === ScriptApp.AuthorizationStatus.REQUIRED) {
    ui.alert(
      'Row approved — email not sent',
      'The row was updated, but this sheet doesn\'t have permission to send email on your ' +
      'behalf, so the approval email was skipped.\n\n' +
      'To fix: open Extensions > Apps Script, pick any function from the dropdown, click Run, ' +
      'and click "Allow" on every permission this time (including "Send email on your behalf"). ' +
      'Then use Approve again, or re-run just the email step from the menu.',
      ui.ButtonSet.OK
    );
    return;
  }

  try {
    sendApprovalEmail_();
  } catch (err) {
    ui.alert('Row approved — email failed', 'The row was updated, but sending the email failed: ' + err.message, ui.ButtonSet.OK);
  }
}
```

Why this shape, not just a try/catch:

- **`getAuthorizationInfo` is non-prompting** — it tells you the scope was declined *before* you touch `MailApp`, so you can show your own message instead of whatever generic "You do not have permission to call MailApp.sendEmail" exception Apps Script throws.
- The row update stays unconditional and happens first, so "crashes on the email" never again means "half the users' approvals look stuck."
- The try/catch around the actual send is still worth keeping as a backstop for *other* email failures (bad address, quota, etc.) that aren't permission-related — `getAuthorizationInfo` only tells you about the scope, not about runtime errors in the send itself.

One thing worth knowing about the fix instructions you give users: declining a checkbox on a bound script's consent screen doesn't get fixed by anything in your code re-prompting mid-run for a menu-triggered function — there's no "ask again right now" API for that surface the way there is for installable triggers via `requireScopes`. The only way they get the checkbox back is manually re-triggering the full consent screen (Extensions > Apps Script > Run any function > go through Allow again, checking everything). So the alert text should tell them exactly that, or they'll just hit "Approve" again and get the same silent-ish failure.

If you'd rather fail fast at the very top of the function instead of degrading gracefully (e.g., because sending the email is actually mandatory for your workflow, not optional), swap the `getAuthorizationInfo` branch for `ScriptApp.requireScopes(ScriptApp.AuthMode.FULL, [...])` called *before* `updateRowStatus_()` — that ends the run and throws the consent prompt immediately, so the row never gets updated until the scope is granted. Given your current bug report ("updates the row but crashes on email"), it sounds like you want the degrade-gracefully version above, not the fail-fast one — let me know if you'd rather make email mandatory instead.
