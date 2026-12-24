# sheets-table (with skill, run 1)

> want to convert a range into one of those new google sheets tables from a script and set the Status column as a dropdown type. SpreadsheetApp doesnt seem to have anything for tables?

I don't have live web access approved in this session, so I can't verify the exact current field names for the Tables API's dropdown column type against Google's docs right now — and guessing at JSON field names here is risky since a wrong one fails the whole `batchUpdate`. Two options:

1. **You grant WebSearch/WebFetch permission** (there should be a prompt you can approve) and I'll pull the exact schema from `https://developers.google.com/workspace/sheets/api/guides/tables`.
2. **You paste me the relevant doc section** (the `Table`, `TableColumnProperties`, and `ColumnType` parts of that page), and I'll write the Apps Script against it directly.

Here's what I can tell you for certain already, which answers your main question:

- You're right that `SpreadsheetApp` has no table support at all — no `insertTable`, nothing. Tables are only reachable through the **advanced Sheets API service**.
- In the Apps Script editor: **Services (+) → Google Sheets API → Add**, which exposes `Sheets.Spreadsheets.batchUpdate(...)`.
- You create the table with an `addTable` request inside `batchUpdate`, giving it a `name` and a `range` (a `GridRange`, using the Sheets API's **zero-based, end-exclusive** indexing — different from `Range.getRow()`/`getColumn()` which are one-based). That's the most common source of an off-by-one table.
- Column typing (dropdown, checkbox, date, etc.) is set per-column in that same `addTable`/`updateTable` request via `columnProperties`, with a `columnType` field — but I don't want to hand you the exact enum name and the exact shape of where the dropdown choices/colors go without confirming it against the current doc, since Google has changed table column schemas before.

Want to grant the search permission so I can finish this properly, or paste the doc section yourself?
