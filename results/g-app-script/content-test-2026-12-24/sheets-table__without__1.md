# sheets-table (no skill, run 1)

> want to convert a range into one of those new google sheets tables from a script and set the Status column as a dropdown type. SpreadsheetApp doesnt seem to have anything for tables?

I'll check the current Apps Script API docs for Sheets Tables support, since this is a newer feature that may have landed after my training data solidified.
No web access granted here, so this is from memory — worth double-checking against the current Sheets API reference before you ship it, since this surface shipped fairly recently.

**Short answer:** you're right, `SpreadsheetApp` (Apps Script's built-in service) has no table methods. Tables are a Sheets API (v4) feature, not an Apps Script built-in. To do this from a script you need to call the **Sheets Advanced Service** (the REST API) via `batchUpdate`, using an `AddTableRequest`.

Rough shape:

```js
function createTableWithDropdown() {
  const ss = SpreadsheetApp.getActiveSpreadsheet();
  const sheetId = ss.getSheetByName('Sheet1').getSheetId();

  Sheets.Spreadsheets.batchUpdate({
    requests: [{
      addTable: {
        table: {
          name: 'MyTable',
          range: {
            sheetId: sheetId,
            startRowIndex: 0,
            endRowIndex: 10,
            startColumnIndex: 0,
            endColumnIndex: 4
          },
          columnProperties: [
            {
              columnIndex: 2, // the Status column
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

Notes:
- You must enable the **Sheets API advanced service** in the Apps Script project (Services → add "Google Sheets API"), and also enable it for the associated GCP project if prompted.
- The `columnProperties` entries are optional per-column — omit any column you want left as plain text/auto-detected.
- `columnType: 'DROPDOWN'` plus a `dataValidationRule` with `ONE_OF_LIST` is how the dropdown-typed table column gets its options; that mirrors the normal `setDataValidation` approach but scoped to the table column definition.
- Converting an *existing* range into a table is the same `addTable` call — just point `range` at the existing data instead of empty rows.

If you want, I can write this as a complete script against your actual sheet/range once you tell me the sheet name, range, and the dropdown values for Status — and I'd want to verify the exact current field names (`columnType` enum values, `dataValidationRule` vs `dropdownValidation`) against the live API reference before you run it, since Google has iterated on this schema a few times since launch.
