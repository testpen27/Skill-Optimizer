# sheets-table (no skill, run 2)

> want to convert a range into one of those new google sheets tables from a script and set the Status column as a dropdown type. SpreadsheetApp doesnt seem to have anything for tables?

I'll check the current state of the Sheets API / Apps Script support for the Tables feature, since it's a newer feature that may have added API support recently.
You're right — `SpreadsheetApp` (the built-in service) has no `Table` class or `insertTable()` method; native Sheets Tables aren't exposed there. But Google did add Table support to the **Sheets API v4** (`batchUpdate`), which you can call from Apps Script via the **Advanced Sheets Service**, not the simple `SpreadsheetApp` object.

Quick caveat: my web search/fetch tools are blocked in this session (permission not granted), so I can't pull the live reference page to double-check exact field names right now — what follows is from training knowledge of a fairly new API surface, so verify against `developers.google.com/workspace/sheets/api/reference/rest/v4/spreadsheets/request` before relying on it in production. Happy to re-verify if you grant WebFetch/WebSearch permission.

The relevant `batchUpdate` requests are `addTable` / `updateTable` / `deleteTable`, taking a `Table` resource:

```js
function createTableWithDropdown() {
  const ss = SpreadsheetApp.getActiveSpreadsheet();
  const sheet = ss.getSheetByName('Sheet1');
  const range = sheet.getRange('A1:D10'); // range to convert

  const requests = [{
    addTable: {
      table: {
        name: 'MyTable',
        range: {
          sheetId: sheet.getSheetId(),
          startRowIndex: range.getRow() - 1,
          endRowIndex: range.getLastRow(),
          startColumnIndex: range.getColumn() - 1,
          endColumnIndex: range.getLastColumn(),
        },
        columnProperties: [
          {
            columnIndex: 2, // 0-based; e.g. column C = "Status"
            columnName: 'Status',
            columnType: 'DROPDOWN',
            dataValidationRule: {
              condition: {
                type: 'ONE_OF_LIST',
                values: [
                  { userEnteredValue: 'Not started' },
                  { userEnteredValue: 'In progress' },
                  { userEnteredValue: 'Done' },
                ],
              },
            },
          },
        ],
      },
    },
  }];

  Sheets.Spreadsheets.batchUpdate({ requests }, ss.getId());
}
```

Notes:
- You only need to specify `columnProperties` for columns you want typed (e.g. just "Status" as `DROPDOWN`); the rest default to plain text columns.
- This needs the **Sheets API advanced service** turned on in the Apps Script project (Services → + → Google Sheets API) with the underlying Cloud project's Sheets API enabled too.
- If you don't want to enable the advanced service, you can hit the same endpoint with raw `UrlFetchApp` + `POST https://sheets.googleapis.com/v4/spreadsheets/{id}:batchUpdate` using `ScriptApp.getOAuthToken()`, same JSON body.
- The `ColumnType` enum includes other typed columns too (text, number, date, checkbox, dropdown, and the "chip" types like people/files), in case you want to type other columns as well.

If you want, I can write the full script tailored to your actual sheet/range once you tell me the column layout.
