# tab-rename-state (with skill, run 2)

> we have a sheet script that stores the last-synced row per tab in script properties using the tab name as the key. people keep renaming tabs and the sync starts over from row 1. how should i fix this properly? show the code

The root cause: `sheet.getName()` isn't a stable identifier — it's just a label. Rename the tab and your `lastSyncedRow_<name>` key stops matching anything, so the script treats it as a tab it's never seen.

The fix is to key by `sheet.getSheetId()` instead — a numeric ID Google assigns per tab that never changes, even across renames (only deleting and recreating the tab changes it).

```javascript
// --- CONFIGURATION ---
const PROP_PREFIX = 'lastSyncedRow_';

function getLastSyncedRow_(sheet) {
  const props = PropertiesService.getScriptProperties();
  const key = PROP_PREFIX + sheet.getSheetId();
  const stored = props.getProperty(key);
  return stored ? Number(stored) : 0;
}

function setLastSyncedRow_(sheet, row) {
  const props = PropertiesService.getScriptProperties();
  props.setProperty(PROP_PREFIX + sheet.getSheetId(), String(row));
}

function syncTab_(sheet) {
  const lastRow = getLastSyncedRow_(sheet);
  const lastDataRow = sheet.getLastRow();
  if (lastDataRow <= lastRow) return; // nothing new

  const numRows = lastDataRow - lastRow;
  const data = sheet.getRange(lastRow + 1, 1, numRows, sheet.getLastColumn()).getValues();

  // ... do the actual sync work with `data` ...

  setLastSyncedRow_(sheet, lastDataRow);
}

function syncAllTabs() {
  SpreadsheetApp.getActive().getSheets().forEach(syncTab_);
}
```

**One-time migration** so existing progress isn't lost when you ship this — old keys are `lastSyncedRow_<old tab name>`, run this once to carry them over to the new ID-based keys before the old names disappear:

```javascript
function migrateSyncPropsToSheetId() {
  const props = PropertiesService.getScriptProperties();
  const all = props.getProperties();
  const ss = SpreadsheetApp.getActive();

  Object.keys(all).forEach(key => {
    if (!key.startsWith(PROP_PREFIX)) return;
    const nameOrId = key.slice(PROP_PREFIX.length);
    if (/^\d+$/.test(nameOrId)) return; // already migrated (ID keys are numeric)

    const sheet = ss.getSheetByName(nameOrId);
    if (!sheet) return; // tab already renamed/deleted with no way to recover the mapping

    props.setProperty(PROP_PREFIX + sheet.getSheetId(), all[key]);
    props.deleteProperty(key);
  });
}
```

Run `migrateSyncPropsToSheetId` manually once from the editor after pasting the new code, before the next sync runs.

Two things worth knowing:
- `getSheetId()` only breaks if a tab is deleted and a new one created — there's no way to recover state across that, which is correct behavior (it genuinely is a new tab).
- Properties are stored as strings, so always `Number(...)` when reading back, which the code above does.
