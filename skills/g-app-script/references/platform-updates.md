# Platform Updates: What Google Has Changed

What Google has added, changed or switched off in Apps Script that affects
a Sheets automation. Read this before you use an API you believe is new,
before you tell someone a feature doesn't exist, and whenever a script that
used to work broke without anyone editing it.

**Last checked against Google's release notes: 24 December 2026.** Anything
Google shipped after that date isn't here. The release notes are at
`https://developers.google.com/apps-script/release-notes`; if you can reach
them, check for entries newer than that date before relying on this file
being complete.

## Contents

- [Changes that alter how you write a Sheets script](#changes-that-alter-how-you-write-a-sheets-script)
- [Things that got switched off](#things-that-got-switched-off)
- [New capabilities worth knowing about](#new-capabilities-worth-knowing-about)
- [Sheets features the Spreadsheet service still can't reach](#sheets-features-the-spreadsheet-service-still-cant-reach)
- [Timeline](#timeline)

---

## Changes that alter how you write a Sheets script

### `Spreadsheet.getSheetById(id)` (December 2024)

Looks a tab up by its numeric ID, the one `sheet.getSheetId()` returns. The
return type is `Sheet|null`, so check the result before using it.

```javascript
const sheet = ss.getSheetById(Number(props.getProperty('logSheetId')));
if (!sheet) return;  // no tab has that ID any more
```

Before this existed the only way was to scan every tab:

```javascript
const sheet = ss.getSheets().find(s => s.getSheetId() === id);
```

That still works, and you'll see it in older scripts. In new code use
`getSheetById`. It makes "store the ID, not the name" as short to write as
`getSheetByName`, which removes the usual excuse for keying state by name.

Two things that go wrong: properties are stored as strings, so convert the
saved ID back with `Number()` before the lookup; and the first tab of a new
spreadsheet has ID `0`, which is a real ID, so test the result with
`=== null` or `!sheet`, never the ID itself with `if (id)`.

### Granular OAuth consent (January 2025 onwards)

The consent screen used to be all-or-nothing. It now lists each permission
with its own checkbox, and the person can untick any of them. A script that
asks for Sheets, email and external requests can end up authorized for
Sheets only. It then runs fine until it reaches the line that needs a
permission the person declined, and fails there with an authorization
error.

Google has been rolling this out one surface at a time:

| Surface | When |
|---|---|
| Running a function from the Apps Script editor | January 2025 |
| Editor add-ons | announced for December 2025 |
| Published web apps and Google Workspace add-ons | from January 2026 |
| Chat apps built with Apps Script | from January 2026 |
| Macros and trigger executions | announced as coming, no date given |

Permissions granted before the rollout reached a surface are left alone.
Only new or changed authorizations go through the new screen.

Three methods were added to `ScriptApp` so a script can deal with a partial
grant:

| Method | What it does |
|---|---|
| `requireScopes(authMode, oAuthScopes)` | If any listed scope is missing, ends the execution and shows the consent prompt for it |
| `requireAllScopes(authMode)` | Same, for every scope the project uses |
| `getAuthorizationInfo(authMode, oAuthScopes)` | Reports the status without prompting, so you can disable a feature or show your own message |

`AuthorizationInfo` also gained `getAuthorizedScopes()`, which lists what
the person actually granted.

Put the check at the top of each feature that needs more than the sheet
itself:

```javascript
function emailReport() {
  ScriptApp.requireScopes(ScriptApp.AuthMode.FULL, [
    'https://www.googleapis.com/auth/script.send_mail'
  ]);
  // only reached once the person has granted the mail permission
  MailApp.sendEmail(...);
}
```

For a trigger, check in the function that *installs* it, not in the
handler. A time-driven run has nobody watching to answer a prompt, so the
permission has to be in place before the trigger exists:

```javascript
function enableDailyEmail() {
  ScriptApp.requireScopes(ScriptApp.AuthMode.FULL, [
    'https://www.googleapis.com/auth/script.scriptapp',
    'https://www.googleapis.com/auth/script.send_mail'
  ]);
  ScriptApp.newTrigger('dailyEmail').timeBased().atHour(8).everyDays(1).create();
}
```

To degrade instead of stopping, ask without prompting:

```javascript
const info = ScriptApp.getAuthorizationInfo(ScriptApp.AuthMode.FULL, [
  'https://www.googleapis.com/auth/script.external_request'
]);
if (info.getAuthorizationStatus() === ScriptApp.AuthorizationStatus.REQUIRED) {
  SpreadsheetApp.getActive().toast('Slack alerts are off until you allow external requests.');
  return;
}
```

Scopes a Sheets script commonly needs:

| What the code does | Scope |
|---|---|
| Reads or writes the bound spreadsheet | `https://www.googleapis.com/auth/spreadsheets.currentonly` |
| Opens other spreadsheets | `https://www.googleapis.com/auth/spreadsheets` |
| Shows menus, dialogs, sidebars | `https://www.googleapis.com/auth/script.container.ui` |
| `MailApp.sendEmail` | `https://www.googleapis.com/auth/script.send_mail` |
| `UrlFetchApp.fetch` | `https://www.googleapis.com/auth/script.external_request` |
| Creates or lists triggers | `https://www.googleapis.com/auth/script.scriptapp` |

The exact list a project uses is on the project's Overview page in the
editor, or in `appsscript.json` if scopes are set by hand. Copy the strings from
there instead of typing them from memory. A misspelled scope is one more
thing that fails only when someone reaches it.

### `UrlFetchApp` can be blocked by a Workspace admin (August 2024)

Admins can turn on an allowlist of external domains that Apps Script is
permitted to call. With it on, a `UrlFetchApp.fetch()` to any domain not
on the list fails, even though the code is correct and the person has
granted the permission. If a webhook or API call works in a personal
account and fails in a company one, ask whether the admin has this
allowlist enabled and get the domain added. No code change fixes it.

### Trigger failure emails come from a different address (September 2023)

Failure notifications for installable triggers are sent from
`noreply-apps-scripts-notifications@google.com`. When you're working out
why a trigger died, have the person who installed it search their inbox
and spam folder for that sender. A mail filter built for the old address,
`apps-scripts-notifications@google.com`, no longer catches them.

---

## Things that got switched off

**The Rhino runtime (stopped 31 January 2026).** Rhino was deprecated on
20 February 2025, and scripts still set to it stopped executing after
31 January 2026. V8 is the only runtime. If an old script that nobody
touched will not run at all, open `appsscript.json` (Project Settings >
"Show appsscript.json manifest file") and look at `runtimeVersion`. If it
says `DEPRECATED_ES5`, change it to `V8`, then run each function once. V8
is stricter than Rhino in a few places, so expect to fix a small number
of errors.

**`getUrl()` on in-cell and over-grid images (deprecated December 2024).**
`CellImage.getUrl()`, `CellImageBuilder.getUrl()` and
`OverGridImage.getUrl()` are deprecated. An image's source URL is not
available however the image was inserted. Don't build anything that reads
it back; keep the URL in a neighbouring cell or in properties if you need
it later.

**The Contacts service (shut down 31 January 2025).** A sheet script that
used `ContactsApp` has to move to the People API advanced service.

**Universal Analytics advanced services (deprecated June 2025).** A sheet
that pulls reports through the old Analytics Management or Reporting
services has to move to the Google Analytics Data API advanced service.

**The 200-version limit (all projects since June 2024).** A project can
hold at most 200 saved versions. A long-lived script that deploys often
hits this and can't save a new version until old ones are deleted from
the Project History page, which allows deleting several at once.

---

## New capabilities worth knowing about

**Gemini in the Apps Script editor (generally available November 2026).**
The editor has a Gemini side panel that generates, modifies and debugs
code, and answers questions using the open project and its bound
spreadsheet as context. Proposed changes appear as a diff, and each
suggestion can be accepted or rejected on its own. It helps someone who
has to maintain a script without you. It doesn't replace any rule in this
skill: generated code still reads `e.value` as if it were typed, still
hardcodes row numbers, and still needs testing on a copy.

**Vertex AI advanced service (generally available January 2026).** A
script can call Vertex AI to prompt Google's models for text, images and
more, so a sheet can summarise, classify or draft from its own rows.
Enable it under Services in the editor. It needs a Google Cloud project,
and it is an authorized call, so it can't run from a simple `onEdit`.
Model calls are slow, so batch the rows and mind the 6-minute limit.

**Data regions (generally available September 2026).** On Workspace
Enterprise Plus and Frontline Plus, an organization's data-region policy
now covers Apps Script: script files, trigger metadata, and the contents
of `PropertiesService` and `CacheService` are stored in the chosen
region, and executions are processed there. Education Standard and
Education Plus get in-region storage only. No code change is needed. It
matters when someone asks where the data a script keeps in properties
actually lives.

**Apps Script is a core Workspace service (June 2026).** It is covered by
the same data protection terms, admin controls and support as the other
core services. This answers "is our IT department allowed to rely on
this?" It changes nothing in the code.

**Connected Sheets: Looker, and cancelling a refresh (2024).**
`DataSourceType.LOOKER`, `LookerDataSourceSpec` and
`DataSourceSpec.asLooker()` let a script work with Looker-backed
Connected Sheets as it already could with BigQuery. `cancelDataRefresh()`
on a data source chart, formula, pivot table, sheet or table stops a
running refresh, and `DataSource.cancelAllLinkedDataSourceObjectRefreshes()`
stops all of them. That is useful when a scheduled refresh is about to
overrun the runtime limit.

**Drive API v3 advanced service (December 2023).** The advanced Drive
service can call version 3 of the Drive API. Code written for v2 uses
different field names (`title` became `name`, for example), so check
which version a project has enabled before copying a snippet into it.

**Project history (August 2023).** Anyone with edit access can open
Project History in the editor and compare a previously deployed version
with the current code. When a trigger broke "after a small change," this
shows what the change was.

---

## Sheets features the Spreadsheet service still can't reach

**Tables** (Format > Convert to table). `SpreadsheetApp` has no methods
for creating or changing a table. Use the advanced Sheets service instead:
enable "Google Sheets API" under Services, then send an `addTable`,
`updateTable` or `deleteTable` request through `batchUpdate`.

```javascript
Sheets.Spreadsheets.batchUpdate({
  requests: [{
    addTable: {
      table: {
        name: 'Orders',
        range: { sheetId: sheet.getSheetId(),
                 startRowIndex: 0, endRowIndex: 50,
                 startColumnIndex: 0, endColumnIndex: 4 }
      }
    }
  }]
}, ss.getId());
```

Indexes in the Sheets API are zero-based and the end index is exclusive.
`getRange` is one-based and takes a count. That difference is the usual
cause of a table landing one row off. Column types (dropdown, checkbox,
date, smart chip and the rest) are set per column in the same request;
the field names are in the Sheets API guide at
`https://developers.google.com/workspace/sheets/api/guides/tables`.
Check them there, because a wrong field name makes the whole
`batchUpdate` fail.

Plain reads and writes need none of this. `getValues()` and `setValues()`
work on a range inside a table exactly as on any other range.

The page titled "Tables service" in the Apps Script docs is unrelated. It
covers Area 120 Tables, a separate product.

---

## Timeline

| Date | Change |
|---|---|
| 16 Nov 2026 | Gemini side panel in the editor generally available, with per-suggestion accept and reject |
| 14 Sep 2026 | Data regions cover Apps Script |
| 3 Aug 2026 | Gemini side panel in the editor, beta |
| 22 Jun 2026 | Apps Script becomes a core Workspace service |
| 12 Mar 2026 | `AddOnsResponseService` generally available (Chat add-ons; not Sheets) |
| 5 Mar 2026 | Maps service: `setAuthenticationByKey()` added, `setAuthentication(clientId, signingKey)` deprecated |
| 31 Jan 2026 | Rhino scripts stop executing |
| Jan 2026 | Granular consent reaches web apps, Workspace add-ons and Chat apps |
| 12 Jan 2026 | Vertex AI advanced service generally available |
| Dec 2025 | Granular consent reaches Editor add-ons |
| 4 Jun 2025 | Universal Analytics advanced services deprecated |
| 23 Apr 2025 | Fixed: Admin console audit logs showed the wrong app for sheet edits made by time-based triggers between about September 2024 and March 2025. Old log entries were not corrected |
| 8 Apr 2025 | Forms service: `setPublished()` and control over who can respond |
| 20 Feb 2025 | Rhino deprecated |
| 31 Jan 2025 | Contacts service shut down |
| 8 Jan 2025 | Granular consent in the editor; `requireScopes`, `requireAllScopes`, `getAuthorizationInfo(authMode, scopes)`, `getAuthorizedScopes()` |
| 9 Dec 2024 | `Spreadsheet.getSheetById()`; image `getUrl()` deprecated |
| 3 Sep 2024 | Looker in Connected Sheets |
| 7 Aug 2024 | Admin allowlist for `UrlFetchApp` |
| 30 Apr 2024 | `cancelDataRefresh()` on data source objects |
| 29 Feb 2024 | 200-version limit extended to all projects |
| 18 Jan 2024 | Workspace add-ons can preview links as smart chips in Sheets |
| 11 Dec 2023 | Drive API v3 advanced service |
| 26 Sep 2023 | Trigger failure emails move to `noreply-apps-scripts-notifications@google.com` |
| 23 Aug 2023 | Project history and version comparison |
