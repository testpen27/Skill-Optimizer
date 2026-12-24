# partial-consent (no skill, run 2)

> when users first click my custom menu in the spreadsheet they get the google permission screen, and some of them untick 'send email on your behalf'. then the Approve button half works, it updates the row but crashes on the email. how do i handle that

This happens because Apps Script's consent screen lets users toggle off individual scopes (like `gmail.send`/`script.send_mail`) while still approving the rest. Your script doesn't find out it was denied until it actually tries to call `MailApp.sendEmail()`/`GmailApp.sendEmail()`, which throws, and if that's not caught it kills the whole `onApprove()` function — including any row-update logic that comes after it in the same function, or leaves the user staring at a red error toast with no idea the row itself was fine.

The fix is mostly about sequencing and isolating the failure:

```js
function onApprove(e) {
  const sheet = SpreadsheetApp.getActiveSheet();
  const row = getRowToApprove_(sheet); // however you find it

  // 1. Do the critical, must-succeed work first and commit it immediately.
  updateRowStatus_(sheet, row, 'Approved');
  SpreadsheetApp.flush(); // force the write before we risk anything else

  // 2. Isolate the optional/sensitive part so its failure can't look like
  //    the whole operation crashed.
  try {
    sendApprovalEmail_(row);
  } catch (err) {
    handleEmailFailure_(sheet, row, err);
  }
}

function handleEmailFailure_(sheet, row, err) {
  // Flag it so you can tell at a glance which approvals didn't notify anyone
  sheet.getRange(row, EMAIL_STATUS_COL).setValue('Email permission denied');

  SpreadsheetApp.getUi().alert(
    'Row approved, but no email was sent.',
    'You (or the person who clicked Approve) denied the "send email" ' +
    'permission when authorizing this script. The row has been updated ' +
    'anyway.\n\nTo fix it: open Google Account → Security → ' +
    '"Third-party apps with account access", remove access for this ' +
    'spreadsheet/script, then click Approve again and accept all ' +
    'requested permissions.',
    SpreadsheetApp.getUi().ButtonSet.OK
  );

  // Optional: log for yourself so you can see how often this happens
  console.error('Email send failed for row ' + row + ': ' + err);
}
```

A few other things worth doing:

- **Don't rely on `try/catch` alone to "fix" the permission** — once a user has denied a scope, Apps Script won't silently re-prompt mid-execution. The only way they get the consent screen again is revoking access (Google Account → Security → Third-party apps, or Apps Script's own "re-authorize" prompt that appears if you remove/re-add a trigger) and re-authorizing, this time checking the box. Your alert should tell them that explicitly, since "just click it again" won't work.
- **Prefer `MailApp.sendEmail()` over `GmailApp.sendEmail()` if you don't need Gmail-specific features.** `MailApp` only requests the narrower `script.send_mail` scope, which is less likely to spook users into unchecking it than the full Gmail scope.
- **Never put the email call before the row update** in the same function — always do the side effect you can't afford to lose first, flush, then attempt the risky/optional part.
- If you want to let users retry just the email later, add a small helper menu item ("Resend notification email") that only calls `sendApprovalEmail_` for rows flagged `Email permission denied`, so they don't have to redo the whole approval.

That keeps "Approve" idempotent and non-crashing regardless of what the user checked on the consent screen, and gives you a visible trail of which approvals still need a manual nudge.
