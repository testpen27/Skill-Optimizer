# tab-rename-state (with skill, run 1)

> we have a sheet script that stores the last-synced row per tab in script properties using the tab name as the key. people keep renaming tabs and the sync starts over from row 1. how should i fix this properly? show the code

Here's the proper fix: stop keying by tab name (which changes) and key by the sheet's **stable internal ID** (`getSheetId()`), which survives renames. Add a one-time migration so you don't lose existing progress on the tabs that haven't been renamed yet.

```javascript
// --- CONFIGURATION ---
const LAST_ROW_PREFIX = 'lastRow_';              // new key: lastRow_<sheetId>
const MIGRATION_FLAG_KEY = 'lastRowKeysMigratedToSheetId_v1';

// --- SYNC STATE (sheetId-based, rename-safe) ---

function getLastSyncedRow_(sheet) {
  const props = PropertiesService.getScriptProperties();
  const value = props.getProperty(LAST_ROW_PREFIX + sheet.getSheetId());
  return value === null ? 0 : Number(value);
}

function setLastSyncedRow_(sheet, row) {
  PropertiesService.getScriptProperties()
    .setProperty(LAST_ROW_PREFIX + sheet.getSheetId(), String(row));
}

// --- ONE-TIME MIGRATION: old name-keyed properties -> sheetId-keyed ---
// Safe to call every run; it no-ops after the first successful pass.
function migrateLastRowKeysToSheetId_() {
  const props = PropertiesService.getScriptProperties();
  if (props.getProperty(MIGRATION_FLAG_KEY) === 'true') return;

  const ss = SpreadsheetApp.getActive();
  const allProps = props.getProperties();
  const orphanedLegacyKeys = [];

  ss.getSheets().forEach(sheet => {
    const name = sheet.getName();
    if (!(name in allProps)) return; // nothing stored under this tab's current name

    const newKey = LAST_ROW_PREFIX + sheet.getSheetId();
    if (props.getProperty(newKey) === null) {
      props.setProperty(newKey, allProps[name]);
    }
    props.deleteProperty(name);
    delete allProps[name];
  });

  // Whatever's left in allProps that looks like a row number under a plain
  // name is state for a tab that was already renamed before this fix shipped.
  // There's no way to recover which current tab it belonged to automatically.
  Object.keys(allProps).forEach(key => {
    if (!key.startsWith(LAST_ROW_PREFIX) && key !== MIGRATION_FLAG_KEY && /^\d+$/.test(allProps[key])) {
      orphanedLegacyKeys.push(key + ' = ' + allProps[key]);
    }
  });
  if (orphanedLegacyKeys.length) {
    logAction_('_MIGRATION', 'Orphaned legacy sync state (tab already renamed, could not map): '
      + orphanedLegacyKeys.join(', '));
  }

  props.setProperty(MIGRATION_FLAG_KEY, 'true');
}

// --- USAGE: call the migration once at the top of your sync entry point ---
function runSync() {
  migrateLastRowKeysToSheetId_();

  SpreadsheetApp.getActive().getSheets().forEach(sheet => {
    const startRow = getLastSyncedRow_(sheet) + 1;
    const lastRow = sheet.getLastRow();
    if (startRow > lastRow) return;

    // ... your existing sync logic over sheet.getRange(startRow, 1, lastRow - startRow + 1, numCols) ...

    setLastSyncedRow_(sheet, lastRow);
  });
}

// --- Visible log, per the skill's logging pattern ---
function logAction_(sheetName, reason) {
  const ss = SpreadsheetApp.getActive();
  let log = ss.getSheetByName('_LOG');
  if (!log) {
    log = ss.insertSheet('_LOG');
    log.appendRow(['Timestamp', 'Sheet', 'Reason']);
    log.hideSheet();
  }
  log.appendRow([new Date(), sheetName, reason]);
}
```

Why this works and what it doesn't fix:

- **Going forward**, renaming a tab is a no-op for sync state — `getSheetId()` never changes for the life of the tab, only on delete+recreate.
- **Migration** runs once (guarded by a flag property) and only recovers tabs whose *current* name still matches an old stored key. If a tab was already renamed before you deploy this fix, its old progress is orphaned — there's no reliable way to guess which current tab it used to be, since name is the only old key you have. Those get logged to `_LOG` instead of silently vanishing, so you can see exactly which tabs will re-sync from row 1 one last time.
- Use `ss.getSheetById(id)` (returns `null` if the tab was deleted) if you ever need to go from a stored ID back to a sheet object elsewhere in the script — drop the property if it returns `null`, don't throw.

After this ships, that one-time re-sync for already-renamed tabs is the last time it happens.
