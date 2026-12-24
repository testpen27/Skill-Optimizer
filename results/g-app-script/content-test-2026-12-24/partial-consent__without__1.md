# partial-consent (no skill, run 1)

> when users first click my custom menu in the spreadsheet they get the google permission screen, and some of them untick 'send email on your behalf'. then the Approve button half works, it updates the row but crashes on the email. how do i handle that

The crash happens because the "send email" scope (`script.send_mail` / `gmail.send`) is optional under Google's granular consent, and when a user unticks it your script has no authorization for that call — so `MailApp.sendEmail()`/`GmailApp.sendEmail()` throws, and since it runs after the row update, you're left in a half-done state.

Two things to fix:

**1. Don't let the email call take down the whole function — isolate it and make the row update independent of it:**

```javascript
function onApprove(row) {
  updateRow(row); // always succeeds, no email scope needed

  try {
    sendApprovalEmail(row);
    setStatus(row, 'Approved, emailed');
  } catch (e) {
    setStatus(row, 'Approved, email failed');
    notifyMissingPermission_();
  }
}

function notifyMissingPermission_() {
  const ui = SpreadsheetApp.getUi();
  const authInfo = ScriptApp.getAuthorizationInfo(ScriptApp.AuthMode.FULL);
  if (authInfo.getAuthorizationStatus() === ScriptApp.AuthorizationStatus.REQUIRED) {
    ui.alert(
      'Email permission missing',
      'The row was approved, but the email could not be sent because you declined the ' +
      '"send email on your behalf" permission. Open this link to grant it, then re-approve ' +
      'to trigger the email:\n\n' + authInfo.getAuthorizationUrl(),
      ui.ButtonSet.OK
    );
  } else {
    ui.alert('Email failed', e.message, ui.ButtonSet.OK); // generic fallback
  }
}
```

Key points:
- `updateRow` runs first and unconditionally, so a missing email scope can never corrupt/half-apply the approval logic itself — it only ever blocks the email.
- A status column (`Approved, emailed` vs `Approved, email failed`) gives you an idempotent way to retry — just re-run "send email" for rows marked failed, without re-approving.
- `ScriptApp.getAuthorizationInfo(ScriptApp.AuthMode.FULL).getAuthorizationUrl()` gives a real re-consent link you can show the user — this is the actual fix for "how do they grant it after declining," since a plain re-run of the function won't re-prompt them once they've made a partial-consent choice.

**2. Optionally, check authorization status *before* doing anything**, so you can warn the user up front instead of after a partial failure:

```javascript
function onApprove(row) {
  const authInfo = ScriptApp.getAuthorizationInfo(ScriptApp.AuthMode.FULL);
  if (authInfo.getAuthorizationStatus() === ScriptApp.AuthorizationStatus.REQUIRED) {
    SpreadsheetApp.getUi().alert(
      'This action needs email permission you previously declined. Grant it here, then try again:\n\n' +
      authInfo.getAuthorizationUrl()
    );
    return; // bail before touching the row at all
  }
  updateRow(row);
  sendApprovalEmail(row);
}
```

This avoids ever reaching a half-applied state, at the cost of blocking the whole approval until email is re-authorized. Given your current flow (row update should succeed regardless), I'd go with **option 1** — approve always works, email is best-effort with a clear retry path.
