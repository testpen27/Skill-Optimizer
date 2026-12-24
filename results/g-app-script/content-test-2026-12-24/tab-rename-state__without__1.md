# tab-rename-state (no skill, run 1)

> we have a sheet script that stores the last-synced row per tab in script properties using the tab name as the key. people keep renaming tabs and the sync starts over from row 1. how should i fix this properly? show the code

The root cause: tab **names** aren't stable identifiers — renaming a tab is exactly the kind of mutation `getActiveSheet().getName()`-as-key breaks on. Sheets objects have a `getSheetId()` that stays fixed for the life of the sheet (it only changes if the sheet is deleted and a new one created), even through renames. Key your properties by that instead.

```js
/**
 * Keys stored as "lastRow_<sheetId>" instead of "lastRow_<sheetName>",
 * since sheetId survives tab renames and sheetName doesn't.
 */
function getLastSyncedRow(sheet) {
  const props = PropertiesService.getScriptProperties();
  const key = 'lastRow_' + sheet.getSheetId();
  const value = props.getProperty(key);
  return value ? Number(value) : 0;
}

function setLastSyncedRow(sheet, row) {
  const props = PropertiesService.getScriptProperties();
  const key = 'lastRow_' + sheet.getSheetId();
  props.setProperty(key, String(row));
}

/**
 * One-time migration: carry over progress recorded under the old
 * name-based keys so existing tabs don't resync from row 1 after
 * this change ships. Safe to run repeatedly — it only fills in
 * id-based keys that don't exist yet, and deletes the old ones.
 */
function migrateLastSyncedRowKeysToSheetId() {
  const props = PropertiesService.getScriptProperties();
  const all = props.getProperties();
  const ss = SpreadsheetApp.getActiveSpreadsheet();

  ss.getSheets().forEach(sheet => {
    const oldKey = 'lastRow_' + sheet.getName();
    const newKey = 'lastRow_' + sheet.getSheetId();

    if (all[oldKey] !== undefined && all[newKey] === undefined) {
      props.setProperty(newKey, all[oldKey]);
    }
    if (all[oldKey] !== undefined) {
      props.deleteProperty(oldKey);
    }
  });
}

/**
 * Optional housekeeping: drop lastRow_* entries for sheet IDs that
 * no longer exist (tab was deleted), so properties don't grow forever.
 */
function pruneOrphanedSyncProperties() {
  const props = PropertiesService.getScriptProperties();
  const liveIds = new Set(
    SpreadsheetApp.getActiveSpreadsheet().getSheets().map(s => String(s.getSheetId()))
  );
  const all = props.getProperties();

  Object.keys(all).forEach(key => {
    const match = key.match(/^lastRow_(-?\d+)$/);
    if (match && !liveIds.has(match[1])) {
      props.deleteProperty(key);
    }
  });
}
```

How to roll it out:

1. Replace every place the sync script reads/writes `lastRow_<tabName>` with `getLastSyncedRow(sheet)` / `setLastSyncedRow(sheet, row)` above, passing the actual `Sheet` object (not just its name) through your sync functions.
2. Run `migrateLastSyncedRowKeysToSheetId()` once (manually, from the Apps Script editor) before/when you deploy this, so current progress for existing tabs carries over instead of resyncing from row 1.
3. Optionally schedule `pruneOrphanedSyncProperties()` (e.g. time-driven trigger, weekly) if tabs get deleted often and you want Script Properties tidy — not required for correctness, just hygiene.

One edge case worth knowing: if someone deletes a tab and later creates a *new* tab with the same old name, that new tab gets a fresh `sheetId`, so it correctly starts from row 1 — which is the right behavior, since it's not actually the same tab's data anymore.
