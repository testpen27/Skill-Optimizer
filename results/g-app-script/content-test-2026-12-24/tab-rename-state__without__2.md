# tab-rename-state (no skill, run 2)

> we have a sheet script that stores the last-synced row per tab in script properties using the tab name as the key. people keep renaming tabs and the sync starts over from row 1. how should i fix this properly? show the code

The root cause: tab names aren't stable identifiers in Google Sheets — renaming a tab doesn't change the sheet, but it changes the key you're using to look up its sync progress. Google Sheets gives every sheet a stable numeric ID (`Sheet.getSheetId()`) that's assigned once at creation and never changes, even across renames. Key your script properties by that ID instead of the name.

```javascript
function propKey(sheet) {
  return 'lastRow_' + sheet.getSheetId();
}

function getLastSyncedRow(sheet) {
  const value = PropertiesService.getScriptProperties().getProperty(propKey(sheet));
  return value ? Number(value) : 1;
}

function setLastSyncedRow(sheet, row) {
  PropertiesService.getScriptProperties().setProperty(propKey(sheet), String(row));
}
```

Use it like:

```javascript
function syncTab(sheet) {
  let row = getLastSyncedRow(sheet);
  // ... do the sync work starting at `row` ...
  setLastSyncedRow(sheet, newRow);
}
```

**Migrating existing data:** your current properties are keyed by name, so a one-time migration needs to map each old name-key to the sheet's ID. Run this once, before people rename anything else, while the names still match what's stored:

```javascript
function migrateSyncKeysToSheetId() {
  const props = PropertiesService.getScriptProperties();
  const all = props.getProperties();
  const ss = SpreadsheetApp.getActiveSpreadsheet();

  Object.keys(all).forEach(key => {
    if (!key.startsWith('lastRow_')) return; // skip already-migrated or unrelated keys
    const maybeSheetId = key.slice('lastRow_'.length);
    if (!isNaN(Number(maybeSheetId))) return; // already an ID, not a name

    const tabName = maybeSheetId; // old scheme: key was derived from the name
    const sheet = ss.getSheetByName(tabName);
    if (sheet) {
      props.setProperty('lastRow_' + sheet.getSheetId(), all[key]);
    }
    props.deleteProperty(key);
  });
}
```

Run `migrateSyncKeysToSheetId` manually once (e.g. from the Apps Script editor), then switch the sync function over to the ID-based `getLastSyncedRow`/`setLastSyncedRow`. After that, renames won't reset progress because the lookup key no longer depends on the name at all.

One caveat: this only helps going forward — any tab that was already renamed *before* you fix this has already lost its old progress (the migration can't recover a mapping that's already broken). That's unavoidable without a prior log of name→ID pairs.

If you paste in your actual script, I can apply this directly to your code instead of the generic version above.
