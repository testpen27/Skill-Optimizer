# sheets-table (with skill, run 2)

> want to convert a range into one of those new google sheets tables from a script and set the Status column as a dropdown type. SpreadsheetApp doesnt seem to have anything for tables?

Short answer: you're right, `SpreadsheetApp` has no concept of Tables at all — you have to drop down to the **Advanced Sheets Service** (the Sheets API v4 `batchUpdate`) and send an `addTable` request. Column types, including making "Status" a Dropdown, are set per-column in that same request via `columnProperties`.

## 1. Enable the service
In the Apps Script editor: **Services (+) → Google Sheets API → Add**. This adds a `Sheets` object you can call directly (no manual OAuth/UrlFetchApp needed, in most cases).

## 2. Script

```javascript
function convertRangeToTable() {
  const ss = SpreadsheetApp.getActive();
  const sheet = ss.getSheetByName('Tasks');

  // Range to convert, e.g. A1:D50 (header row included)
  const range = sheet.getRange('A1:D50');
  const gridRange = {
    sheetId: sheet.getSheetId(),
    startRowIndex: range.getRow() - 1,
    endRowIndex: range.getLastRow(),
    startColumnIndex: range.getColumn() - 1,
    endColumnIndex: range.getLastColumn()
  };

  const statusColumnIndex = 2; // 0-based: A=0, B=1, C=2 ("Status")

  Sheets.Spreadsheets.batchUpdate({
    requests: [{
      addTable: {
        table: {
          name: 'Tasks',
          range: gridRange,
          columnProperties: [
            {
              columnIndex: statusColumnIndex,
              columnName: 'Status',
              columnType: 'DROPDOWN',
              dataValidationRule: {
                condition: {
                  type: 'ONE_OF_LIST',
                  values: [
                    { userEnteredValue: 'Not Started' },
                    { userEnteredValue: 'In Progress' },
                    { userEnteredValue: 'Done' }
                  ]
                }
              }
            }
          ]
        }
      }
    }]
  }, ss.getId());
}
```

Key gotchas (per the skill's notes, confirmed above):
- Sheets API ranges are **0-based, end-exclusive**. `getRange`/`getRow`/`getLastRow` are 1-based and inclusive — the `- 1` on the start indices and *not* subtracting on the end indices is what lines them up. Off-by-one here is the most common way the table lands one row/column short.
- You only need to specify `columnProperties` for the column(s) whose type you're setting — Sheets infers types for the rest.
- `columnType: 'DROPDOWN'` + `dataValidationRule.condition.type: 'ONE_OF_LIST'` is the mechanism — same validation-rule shape used elsewhere in the Sheets API, just nested inside the table column now instead of a separate `setDataValidation` call.

## 3. If the call errors on an unrecognized field
Apps Script's built-in `Sheets` advanced service is generated from Google's discovery doc and occasionally lags brand-new API surface. If `batchUpdate` complains about `addTable` or `columnType` being unknown, fall back to calling the REST endpoint directly with `UrlFetchApp` and your own OAuth token:

```javascript
UrlFetchApp.fetch(
  `https://sheets.googleapis.com/v4/spreadsheets/${ss.getId()}:batchUpdate`,
  {
    method: 'post',
    contentType: 'application/json',
    headers: { Authorization: 'Bearer ' + ScriptApp.getOAuthToken() },
    payload: JSON.stringify({ requests: [ /* same as above */ ] })
  }
);
```

That needs the `script.external_request` scope and `requireScopes` if you're calling it from anything other than a manual run.

One honest caveat: I don't currently have live web access in this session to re-verify the exact field names against today's docs page (`developers.google.com/workspace/sheets/api/guides/tables`), so if `columnType`/`dataValidationRule` throw a field-name error, that's the page to check first — the skill flags this as the single most common failure mode for this call. Want me to try fetching that page to confirm, if you grant WebFetch/WebSearch permission?
