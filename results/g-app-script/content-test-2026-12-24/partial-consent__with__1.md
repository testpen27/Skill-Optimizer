# partial-consent (with skill, run 1)

> when users first click my custom menu in the spreadsheet they get the google permission screen, and some of them untick 'send email on your behalf'. then the Approve button half works, it updates the row but crashes on the email. how do i handle that

Here's the clean way to handle this: **don't let the email failure undo the fact that the core action (the row update) succeeded.** Treat the email as best-effort and wrap only that part, then give the user an actionable message about re-consenting — without repeating the row update or blocking approval.

```javascript
function approveRow() {
  const sheet = SpreadsheetApp.getActiveSheet();
  const row = sheet.getActiveRange().getRow();

  // 1. Core action always runs and always succeeds independently of email
  updateRowAsApproved_(sheet, row);

  // 2. Email is best-effort — failure here must never look like the approve failed
  try {
    MailApp.sendEmail({
      to: sheet.getRange(row, EMAIL_COL).getValue(),
      subject: 'Your request was approved',
      body: '...'
    });
    SpreadsheetApp.getActive().toast('Row ' + row + ' approved. Email sent.');
  } catch (err) {
    logAction_('Approve', 'Row ' + row + ' approved, but email failed: ' + err.message);
    notifyMissingEmailScope_(err);
  }
}

function notifyMissingEmailScope_(err) {
  const ui = SpreadsheetApp.getUi();
  ui.alert(
    'Row approved — email not sent',
    'The approval was saved, but this script doesn\'t have permission to send email ' +
    '(you may have unticked "Send email on your behalf" when you first authorized it).\n\n' +
    'To fix: in the Google permission screen, re-run any menu item, click through to ' +
    '"Advanced" if shown, and make sure the email checkbox is ticked.\n\n' +
    'Details: ' + err.message,
    ui.ButtonSet.OK
  );
}
```

Key points:

- **Order matters.** Do the row update *before* the email attempt, wrapped in its own `try/catch` — exactly what you have — so a missing scope never rolls back or blocks the data change.
- **Log the failure** to a visible `_LOG` sheet, not just the alert, so you can see how many users are missing the scope without chasing each one down.
- **Don't nag every click.** If this fires a lot, gate the alert with a `PropertiesService.getUserProperties()` flag so each user sees the "please re-grant" message once, not on every Approve.

If instead you'd rather *block* the approval entirely until email works (e.g., the email is a compliance requirement, not just a courtesy), reverse the order and fail fast before touching the sheet:

```javascript
function approveRow() {
  try {
    ScriptApp.requireScopes(ScriptApp.AuthMode.FULL, [
      'https://www.googleapis.com/auth/script.send_mail'
    ]);
  } catch (err) {
    SpreadsheetApp.getUi().alert('This action requires email permission. Please re-run and accept all permissions when prompted.');
    return; // nothing mutated yet
  }
  updateRowAsApproved_(...);
  MailApp.sendEmail(...);
}
```

For a sheet multiple people use, the best-effort version (first one) is almost always the better UX — one unticked checkbox shouldn't stop someone's approval from going through.
