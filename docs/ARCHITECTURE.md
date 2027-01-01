# Architecture

How ReDAWnance is built, for anyone reading or changing the code. How to use the app is in the [user guide](USER_GUIDE.md).

## The big picture

ReDAWnance is a Python program that opens a native window with an Angular page inside. Python does everything that matters: it reads the project, stores versions and talks to the system. The page only shows what Python sends and passes on what the user clicks.

```mermaid
flowchart LR
    user(("You"))
    live["Ableton Live"]
    subgraph app["ReDAWnance"]
        window["Window<br/>Angular page"]
        python["Python<br/>all logic and file access"]
        window -- "clicks → calls<br/>(window.pywebview.api)" --> python
        python -- "answers, and events<br/>(a save was kept)" --> window
    end
    project[("Your project folder<br/>sets, samples")]
    history[(".redawnance/<br/>the history")]
    settings[("App data folder<br/>settings, logs")]

    user --> window
    user --> live
    live -- "saves the set" --> project
    python -- "reads, restores" --> project
    python -- "stores versions" --> history
    python -- "preferences" --> settings
```

- **pywebview** opens the window with the system's own web view (Edge WebView2 on Windows, WebKit on macOS and Linux) and connects the page to a Python object, `FrontendApi`.
- **Nothing leaves the computer.** There is no server and no account. The only network socket is on 127.0.0.1: it streams audio previews to the page and lets a second start find the running ReDAWnance.
- **The log holds no words the user wrote.** Every call from the page is logged (`api/frontend_call.py`), and the log goes into problem reports, so an argument is logged only when it is on `LOGGED_ARGUMENTS` (ids, paths, version and branch names, switches); notes, problem descriptions and window titles are logged as their size only. `tests/api/test_frontend_call.py` fails when an argument is on neither list, so each new one is a choice. Paths keep their names but not the account's: the log file's formatter writes the home folder as `~` in every line, tracebacks included, however the path is spelled (`core/home_folder_redaction.py`, `desktop/app_logging.py`), and a problem report does the same to the logs it packs, so lines older versions wrote in full are covered too (`services/problem_report.py`).

## Layers

The Python package `redawnance/` is split into layers. Each may import only the layers under it, and `tests/test_package_layout.py` fails when one doesn't.

```mermaid
flowchart TB
    frontend["<b>frontend/</b><br/>Angular page: components, store"]
    desktop["<b>desktop/</b><br/>window, tray, system calls; wires it all"]
    api["<b>api/</b><br/>the calls the page may make"]
    services["<b>services/</b><br/>what the user can do"]
    daws["<b>daws/</b><br/>one adapter per DAW"]
    storage["<b>storage/</b><br/>files on disk"]
    core["<b>core/</b><br/>rules and data, no files"]

    frontend -- "window.pywebview.api" --> api
    desktop --> api
    api --> services
    services --> daws
    services --> storage
    services --> core
    daws --> core
    storage --> core
```

| Layer | What lives there |
|---|---|
| `core/` | Pure rules, no files: the history tree and branches (`history_graph.py`), version names (`version_label.py`), change summaries (`changes/`). `core/models/` holds the frozen data everything passes around (`Snapshot`, `UserPreferences`…). `core/daw.py` is `DawFormat`, the interface every DAW implements. |
| `daws/` | One package per DAW. `daws/ableton/` reads Live's `.als` sets (gzipped XML) into a `ProjectSummary`, one module per part of a set in `als/parts/`, and knows Live's own folders, caches and log. `registry.py` lists the supported DAWs. |
| `storage/` | Files on disk: the hidden `.redawnance/` history (contents, snapshot records, state) and the per-user settings file. Every write is atomic. |
| `services/` | One module per thing the user can do, grouped by feature: `history/` (save, restore, discard, delete, clean up, tidy up, update, start the history), `project/` (the open project they all work on: session, repository, scanner, status, finding projects, disk space), `daw/` (following the DAW, unsaved changes, reading sets, keeping saves), `exports/` (mixes and audio previews), and `problem_report.py`. |
| `api/` | `FrontendApi`, the object the page calls: thin methods grouped by the page's areas (`app_calls.py`, `project_calls.py`, `history_calls.py` with `discard_calls.py` and `export_calls.py`, `cleanup_calls.py`, `project_search_calls.py`, `problem_report_calls.py`) that call a service and return plain dictionaries: their shapes in `payloads/<area>.py`, built by `serializers/<area>.py`. `ports.py` lists what it needs from the system (dialogs, the DAW programs, starting at login), which `desktop/` provides. |
| `desktop/` | The composition root: creates everything, opens the window, and holds all code that differs per system (opening files, finding Live, the tray, starting at login). |
| `texts/` | Every text Python shows the user, one class per area. Any layer may use it. |

## The frontend

The page follows one path for everything the user does:

```mermaid
flowchart LR
    component["Component<br/>(header-bar, history-tree…)"]
    action["An action service or a<br/>dialog's service"]
    queue["TaskQueue<br/>one at a time, in order"]
    backend["Area backend service<br/>(backend/app, project, history…)"]
    bridge["PythonBridge"]
    python["FrontendApi"]
    store["ProjectStore<br/>(signals)"]

    component -- "click" --> action
    action --> queue
    queue --> backend
    backend --> bridge
    bridge -- "window.pywebview.api" --> python
    python -- "answer" --> action
    action -- "new state" --> store
    store -- "redraw" --> component
```

| Piece | Where | Why |
|---|---|---|
| `ProjectStore` | `project/project.store.ts` | The single source of what the page shows: the project, the selection, the user's preferences. Signals, so components redraw by themselves. |
| Action services and dialog services | `project/`, `dialogs/<name>/` | What a click does: ask Python, put the answer in the store or the dialog's state, show a toast. In `project/`: `ProjectOpening` (opening, switching, relinking, closing), `VersionActions` (a version's note, main branch, undoing an update), `PreviewActions` (audio previews) and `ProjectActions` (the project's folder, the DAW, the details panel, the status check). |
| `TaskQueue` | `shared/task-queue/` | Runs user actions one at a time, in order (Python handles one call at a time anyway), names the running one in the header, and says what a new action waits for. Background work (status checks) runs only when nothing else does. |
| Backend services | `backend/<area>/` | One per area of the Python API, each with its payload models. `PythonBridge` is the only code that touches pywebview, so tests fake everything with `TestBackends.provide(fake)`. |
| Toasts and recent problems | `shared/toasts/`, `shared/recent-problems/` | Short messages in the corner. An error stays until closed (the same one already showing isn't stacked again) and goes in `RecentProblemsService`, the last 20 of the session in memory, listed by Help › Recent problems (`dialogs/recent-problems/`) to copy or report. |
| Texts | `shared/texts/` | Every text the page writes in code: an interface per area in `models/`, the English wording in `en/`. |

## Background work

Some things happen without a click. They run on Python threads of their own:

```mermaid
flowchart TB
    subgraph threads["Python threads"]
        checks["Background checks<br/>every 4 s"]
        unsaved["Unsaved changes in the DAW<br/>every 5 s"]
        tray["Tray icon<br/>own message loop"]
        instance["Single instance<br/>listens on 127.0.0.1"]
        previews["Preview server<br/>127.0.0.1"]
    end
    api["FrontendApi<br/>(one lock for every call)"]
    page["The page"]

    checks -- "keep_new_save()" --> api
    checks -- "find_project_opened_in_daw()" --> api
    checks -- "keep_new_export()" --> api
    checks -- "event: a save was kept,<br/>a project opened in Live,<br/>a mix was exported" --> page
    unsaved -- "UnsavedSetCheck<br/>(reads only, no lock)" --> session["AppSession"]
    unsaved -- "reminder" --> tray
    unsaved -- "Ctrl+S" --> daw["The DAW's window"]
    tray -- "Open / Quit" --> window["The window"]
    instance -- "a second start: show" --> window
    previews -- "audio" --> page
```

- **Keeping saves** (`desktop/background_save_checks.py` → `services/daw/auto_save.py`). Between saves, a check looks only at the set files; it looks at every file when a set changed, when the page asks (you came back to the window), and every 5 minutes. A save is kept once the set file looked the same at two checks in a row (Live has finished writing), it can be read, and more than Live's bookkeeping changed. Because every call goes through the API's lock, a check never runs at the same time as something you clicked.
- **Following Live** (`services/daw/follow.py`). Live writes `Loading document "…"` to its own `Log.txt` when it opens a set. The check reads only what Live added since the last look (`daws/ableton/live_log.py`), and the page switches, or offers the project in a bar (`frontend/src/app/daw-follow/`).
- **Exports** (`desktop/background_save_checks.py` → `api/export_calls.py` → `services/exports/watch.py`, `services/exports/attach.py`, `core/export_rules.py`). The same checks look for an audio file that is new or rewritten since the project opened, outside the folders where the DAW writes audio itself (`DawFormat.own_audio_folder_names`: Live's `Samples/`) and not played by the set. Like a save, it counts once it looked the same twice and can be read. Of several at once (stems), the shortest name is the full mix. Live renders what is in the set, so the mix sounds like the version the project is on as long as Live's title has no `*`: then it is attached there, and the page shows it with Undo. Otherwise (unsaved changes, another project's set, a version with audio already, windows that can't be seen) the page asks, with a toast that stays until answered. With the **attaches_exports** preference off, nothing is scanned; turning it on takes the audio files there as the new baseline.
- **The export folder** (`services/exports/folder.py`, `core/export_folder_rules.py`, `api/export_calls.py`). A project's mixes go to its own choice or else to the user's default (`default_export_folder` in `settings.json`, `Exports` to begin with). A choice inside the project is kept in its history's `state.json` (`mix_export_folder`, so it moves with the project); one outside it is a place on this computer, so it is kept in this computer's `settings.json` (`outside_export_folders`, by project folder and bound to its history's name (`history_id`), so another project put at the same path, a copy of another one or a restored backup, never inherits it and is never watched for it, on any drive; `AppSession.set_project_export_folder` puts each choice in its one place), and `state.json` is never read for one: a history travels with its project, and one naming `C:\` or someone's home folder would have the watcher walk all of it every few seconds and take any new audio there for this project's mix. A folder inside the project is kept relative (`Mixes/Final`), one outside absolute; the project folder itself, a folder it lies in, and the DAW's or ReDAWnance's own folders are refused. The one inside the project is left out of its history: `ProjectRepository.left_out_folders` keeps the scan out of it, and every comparison with a snapshot goes through `ProjectRepository.tracked`, which drops what a version kept there before, so Restore and Discard never put an old mix over a new one. The watcher looks at every audio file in the export folder, and at the rest of the project as before; a mix found outside the export folder adds a one-time tip (`export_folder_tip_shown` in `settings.json`).
- **Unsaved changes in the DAW** (`desktop/unsaved_set_reminders.py` → `services/daw/unsaved_set_check.py` → `core/unsaved_set_rules.py`). The DAW keeps unsaved changes only in memory, so ReDAWnance can't copy them; it reads the DAW's window title instead (`DawFormat.read_window_title`; for Live, `Song* - Ableton Live 12 Suite`, `daws/ableton/live_window_title.py`). `desktop/desktop_windows.py` asks Windows for the visible windows' titles, the active one and the time since the last keyboard or mouse input. After the user's interval the rules decide, from two independent preferences (remind, save): a reminder from the tray, again after each interval, or, when saving is on, Ctrl+S through `SendInput`, but only to the DAW's main window while it is the active one, after a few seconds without input, for a set that has a file and belongs to the open project. Whether that still holds is checked again just before the keypress, and the keys go out only while the very window that check saw is still the active one: `press_save_shortcut` compares the window's handle (`DesktopWindows.front_window`) with the active one right before `SendInput`, so a switch to another program in between gets nothing. When it doesn't hold, a reminder if reminders are on; otherwise the save waits quietly for its moment. The check only reads the session (preferences, the project folder), so it takes no lock and never waits for a click's work. macOS needs a one-time Accessibility permission for titles and keys; until that is built, the option is offered on Windows only (`api/ports.py UnsavedSetWatching`). The same look answers `has_unsaved_daw_set`, whatever the preferences: the Save as copy dialog says to save in the DAW first only when its title has the `*` (or where the title can't be read).
- **The tray** (`desktop/tray/`, `desktop/background_running.py`). Closing the window hides it while there is a tray, unless the user turned **Keep running when the window is closed** off in Settings; then closing quits. The tray uses each system's own calls, with no extra library: `Shell_NotifyIcon` through `ctypes` on Windows, an `NSStatusItem` through PyObjC on macOS, none on Linux, where desktops don't share one tray (the old XEmbed tray is gone from GTK 4, and plain GNOME shows no StatusNotifierItem without an extension). It imports nothing else of ReDAWnance (a test checks it), so it can become a package of its own.
- **Finding projects** (`services/project/project_search.py` → `services/project/project_finder.py`). A search of a folder runs on a thread of its own and never takes the API lock: it only reads folder names (`os.scandir`). A folder is a project when the history folder (`HISTORY_STORE_FOLDER_NAME`) is in it, or a set of a supported DAW (`DawFormat.set_file_extension`); the search doesn't descend into a project, hidden folders or the system's and programs' own, and stops at a sane depth. The window follows it every 300 ms (`get_project_search`) and stops it when the dialog closes. Every project ever opened is kept in `settings.json` (`known_project_folders`), beside the 10 recent ones.
- **One ReDAWnance at a time** (`desktop/single_instance.py`). The first start holds a lock on a file in the app data folder and listens on a local port written next to it. A later start asks it to show its window and ends; a start at login just ends.

## The user's preferences

Preferences are the user's, the same for every project, and kept per user on this computer. The page shows them in the Settings window (`dialogs/settings/`) and changes them with one call, `update_preferences`, sending only what changed.

```mermaid
flowchart LR
    settings["Settings window"] -- "update_preferences({keepsEverySave: false})" --> api["FrontendApi"]
    api --> session["AppSession<br/>preferences()"]
    session --> file[("settings.json<br/>its preferences group")]
    api -- "startsAtLogin" --> login["LoginStart port<br/>desktop/login_start.py"]
    login --> system[("The system's startup list<br/>Run key · LaunchAgent · autostart")]
```

| Preference | Kept in | Read |
|---|---|---|
| Keep every save, follow the DAW, keep running when the window is closed, attach exports and the export folder, reminding of and saving unsaved changes in the DAW, and after how long | `settings.json`, in its `preferences` group (`core/models/user_preferences.py`); a value that doesn't fit keeps its default | From the file each time; the last one when the window closes. Keep running is offered only with a tray (`api/ports.py BackgroundRunning`), unsaved changes only where the DAW's window can be seen (`UnsavedSetWatching`) |
| Start when you log in | The system's own startup list: the user's Run key on Windows, a LaunchAgent on macOS, an autostart entry on Linux | From the system each time, so turning it off in the system's settings shows in the app too |

A new preference is one field in `UserPreferences` (and its reading rule in `storage/app_settings_file.py`), one in `PreferencesPayload` and `PreferencesChanges`, and one row in the Settings window: a switch, or a choice of a few options side by side.

## Supporting several DAWs

Everything that differs between music programs sits behind one interface, `DawFormat` in `core/daw.py`. The rest of the app never names a DAW.

```mermaid
flowchart LR
    services["services/<br/>ProjectRepository, scanner, set summaries"] -- "uses" --> port["core/daw.py<br/><b>DawFormat</b> (interface)"]
    registry["daws/registry.py<br/>SUPPORTED_DAWS"] -- "lists" --> live["daws/ableton/<br/><b>AbletonLive</b>"]
    live -. "implements" .-> port
    services -- "asks which DAW" --> registry
    desktop["desktop/<br/>process list, startup"] -- "asks" --> port
```

- Each DAW is one class: its set extension (`.als`), the folders and caches the program writes for itself (`Backup/`, `.asd`), how to read a set into a `ProjectSummary`, how its program shows in the process list, and where its log says which set it opened.
- The history remembers its DAW (`daw_id` in `state.json`). A history copied next to another program's project is refused, so two projects' files never mix.
- The page gets the DAW's name with the project and uses it in buttons and messages ("Open in Ableton").

**Adding a DAW:** a package `daws/<name>/` with a class implementing `DawFormat` and a reader for its sets, listed in `SUPPORTED_DAWS`, with tests in `tests/daws/<name>/`.

## Taking a snapshot

From the **Save snapshot** button to `services/history/snapshots.py`:

```mermaid
sequenceDiagram
    participant U as page
    participant P as api
    participant S as services
    participant St as storage
    participant A as daws
    participant C as core

    Note over U: Save snapshot (or Ctrl+S)
    U->>P: prepare_snapshot()
    P-->>U: suggested name "v1.2" + what changed so far
    U->>P: create_snapshot("v1.2", note)
    P->>S: create_snapshot(label, note)
    S->>St: scan the project folder
    St-->>S: files + content hashes (unchanged files skipped)
    S->>St: store only new contents in objects/
    S->>A: read the set
    A-->>S: tempo, tracks, devices, notes, automation, samples
    S->>C: compare with the version before
    C-->>S: "Tempo 120 → 124 BPM", "'Keys': notes 12 added"…
    S->>St: write snapshots/<id>.json, move head to it
    P-->>U: the updated project → the tree selects the new version
```

## Restoring a version

From **Restore this version…** to `services/history/restore.py`:

```mermaid
sequenceDiagram
    participant U as page
    participant P as api
    participant S as services
    participant St as storage

    Note over U: Restore this version… → confirm
    U->>P: restore_snapshot(v1.0)
    P->>S: restore_into_working_project(v1.0)
    opt the folder changed since the last snapshot
        S->>St: keep it as a save first, so nothing is lost
    end
    S->>St: delete files v1.0 does not have
    S->>St: copy back files whose content differs
    S->>St: move head to v1.0
    P-->>U: restored + the updated project
    Note over U: Open in Ableton
```

The next snapshot after a restore starts a **branch** by itself: v1.0 already has a child, so the new one forks, named v1.0.1 (a later fork v1.0a, `core/version_label.py`). In the tree a branch gets a lane to the right of the one it forks from (`HistoryGraph.layout`). **Open as copy** copies the same way into a new, empty folder and leaves the project alone.

**Discard changes** (`services/history/discard.py`, `api/discard_calls.py`) is the one way back that keeps nothing in the history: the folder goes back to the head as it was kept. Instead of a safety save, each file it overwrites goes to the Recycle Bin first (a file the bin won't take is left as it is, never overwritten without a copy), deleted files are copied back from the store, and new files go to the bin only when ticked. Like Restore, it first checks that no file it would change is held open, so it never ends halfway. The head doesn't move, so the next save check finds the set as the head has it and keeps nothing.

## On disk

In each project folder:

```
<your project>/
  .redawnance/                   hidden
    objects/ab/cdef…              file contents, named by their SHA-256 hash
    snapshots/<id>.json           one record per snapshot: kind, label, note, files, summary
    state.json                    head (where you are), branch names, the DAW
    hash-cache.json               size + modified time → known hash (only a speed-up)
```

Per user (`%APPDATA%\ReDAWnance` on Windows, `~/Library/Application Support/ReDAWnance` on macOS, `~/.config/ReDAWnance` on Linux):

```
ReDAWnance/
  settings.json                   recent projects, window layout, "preferences"
  logs/redawnance.log               what the app did, kept up to 5 older files
  instance.lock, instance.port    while ReDAWnance runs: one at a time
```

## Key decisions

| Decision | Why |
|---|---|
| **Files are stored by content hash**, as in Git | A sample used by ten versions is stored once. Nothing in `objects/` is deleted except by cleanup, which removes only what no snapshot or preview refers to. |
| **A hash cache** instead of re-reading files | Checking for changes costs one `stat` per file, not reading gigabytes of audio. |
| **Atomic writes** | Every file is written to a temporary name and swapped in, so a crash never leaves half a record. Every swap goes through `storage/files/file_swap.py replace_file`: on Windows a rename fails with "Access is denied" while another program (an antivirus, the search indexer) holds the file a moment after it was written, so it is tried again for about a second before it counts as failed; once, a project's first open stopped halfway on it. |
| **Never lose work** | Restoring over changes not in the history keeps them as a save first (an automatic version when keeping saves is off). |
| **A restore changes every file or none** | Restore and Save as copy go through `storage/files/staged_changes.py`: each new file is first copied next to its place under a hidden name, where a full disk or a read error stops it with the folder untouched; then every file is swapped in by renames (the old one moved aside first), which need no space, and a rename that fails undoes the ones before it. Only if undoing fails too does the folder stay mixed: the message names the version that holds it as it was (the safety version, or the one the project was on), and each old file left over waits next to its place as `*.replaced`. Once every file is in, the restore has happened: deleting the old files moved aside is then only tidying up, and one that can't be deleted (an antivirus holding it) is logged and left as a hidden leftover, which the scan skips like every temporary file of the app: exactly the names `storage/files/atomic_write.py` gives them (`.<file>.<8 hex characters>.partial` / `.replaced`, with only the first 40 bytes of a long file name as the system stores it (`os.fsencode`, so a name that is no valid UTF-8 on macOS or Linux is cut safely too), so a file named as long as the system allows can still be replaced), so a user's own `.notes.partial` is still kept. Discard still works file by file, since every file it overwrites goes to the Recycle Bin first. |
| **A history starts with the project as it is** | The **Starting point** gives every later change something to compare with, and the untouched project can always come back. Starting is all or nothing (`services/history/starting_point.py`): a start that fails halfway, some of the DAW's backups already saves and no starting point yet, is undone (`ProjectRepository.forget_history_start`: at once in memory, so the project opens on an empty history; on disk the state as it was first, then the records), so the next open starts it afresh; left half-made, the next version followed the first save and made a branch of its own. A marker file (`.redawnance/starting`) is there while a start runs: should the undo fail on disk, or a crash cut the start short, the next open finishes it before anything else, removing the saves made from the backups when there is no starting point yet (they are imported again), or, when there is one but the start isn't recorded as finished, putting "you are here" on it: the starting point's record is written first, then `state.json`, which moves "you are here" onto it and records the start as finished (`RepositoryState.is_start_finished`) in the same write. A start recorded as finished is never touched again, whatever "you are here" points to: where it points proves nothing, since the user may have restored the save right before the starting point. And should the user have saved since, in the session that went on with an empty history after an undo that couldn't remove everything, only the start's leftovers go (its starting point, the saves from the backups: `ProjectRepository.forget_start_leftovers`), and the user's work stays as it is. |
| **…after the song's past from the DAW's own backups** | On the first open, the older sets the DAW kept (`DawFormat.find_backup_sets`; for Live, `Backup/Song [2026-12-01 101010].als`, `daws/ableton/live_backups.py`) become saves first, oldest first, dated when the DAW wrote them (`services/history/backup_import.py`). Each is the project as it is then, with that set put back; `Snapshot.imported_from` names the copy. Copies saved again with nothing changed (`is_only_saved_again`, as for automatic saves) or unreadable are left out. |
| **Saves are snapshots too**, of another kind | Restoring, copies, deleting and cleanup work on them unchanged. A version describes its changes against the version before it, not the last save (`HistoryGraph.compared_to`). |
| **Every record carries its format version** | Older records are upgraded step by step (`storage/records/record_versions.py`); a history written by a newer app is refused, so an older app can't damage it. |
| **A history is input from outside** | It travels with its project folder, so it may have been damaged or made by hand. A record is read only when every path stays inside the project and out of `.redawnance`, every blob hash is a SHA-256 and every id a plain file name (`core/history_record_rules.py`), every value has the type the app relies on (texts, sizes, times with their time zone: `storage/records/record_values.py`), and its id is its file's name, which also leaves no two records with one id; otherwise it counts as damaged, is listed as unreadable and left alone, and the rest of the history opens. The same goes for a file that isn't UTF-8 or JSON at all, and `state.json` is checked the same way. Restore, Open as copy and Discard also check, before writing anything, that no file would land outside the folder through a linked folder (`services/project/project_paths.py`). |
| **A history is never opened through a link** | `.redawnance`, `objects/`, `objects/incoming/` and `snapshots/` must be real folders, or the project doesn't open (`storage/history_store.py`), with nothing read or written: through a link the app would write somewhere else, and Clean up, which deletes every file in `objects/incoming/`, would empty another folder. Inside `objects/` a linked folder or file is never listed, so never deleted, a blob behind a link is never read, and storing stops at a linked two-letter folder or `incoming/` before writing anything, while a blob file that is a link is replaced by the real file (the link swapped, not what it points to; `storage/blobs/blob_store.py`). |
| **A project folder that moved away is never taken for an empty one** | Every use of the open project goes through `AppSession.repository`, which first checks that the project folder and its history folder are still where they were opened from, and are still the same folders, by the identity the file system gives them (`storage/files/folder_identity.py`: NTFS's file index, the inode on macOS and Linux, which moving keeps), and raises `ProjectFolderGoneError` otherwise, so another folder put at the same path (a copy, a restored backup, a sync tool's) is never taken for the open project and never gets its versions; and its history still has the name it got when first opened (`RepositoryState.history_id` in `state.json`, random), which tells another history apart even where the file system gives a folder made right after a deleted one the deleted one's identity (Linux reuses inodes) or gives no usable file number at all (FAT and exFAT drives, some network drives); there only a copy of the very same history put in its place goes unnoticed; the scan does the same if the project folder itself is missing (a folder inside it that vanishes mid-scan is simply gone). Without that, a folder moved in Explorer or Finder, renamed, or on a drive that was pulled out looked like a project whose files were all deleted: a save made an empty version and wrote a new `.redawnance` where the folder had been. Closing the project, the recent list and opening another one don't go through it, so there is always a way out. On the page, two failed status checks in a row with that error (pywebview passes Python's class name, kept as `BackendError.kind`) replace the history with `project-unavailable/`, Python's message and the ways on: **Relink…** (`AppSession.relink_project`: opens the folder chosen only if its `state.json` has this project's `history_id`, else `NotTheSameProjectError`, so no other project takes its place and no history is started in a wrong folder; the new folder replaces the old in the recent list, with this computer's export folder for it) or **Close project**, or **Remove from list** (closing it, then taking it off the recent list); the header leaves out the status, Save and Open in the DAW, which would all fail. Only the history folder gone is `HistoryFolderGoneError`, a kind of it: the project folder is still there, so the panel offers **Start a new history** (opening it again) and showing the folder. The next status check that works brings the history back. A project picked from the recent list that isn't in its folder (`RecentProjectGoneError`, or `isAvailable` false already) is no error on the page: `dialogs/missing-project/` asks to relink it (`AppSession.relocate_recent_project`: each open remembers the project's `history_id` in the settings, by folder, and only a folder with that history is taken; the new folder replaces the old in both lists), take it off the list, or cancel; the project open behind it stays open whatever the answer. A `.redawnance` alone on another drive (a mount point in the project folder) is refused like a link on Windows; elsewhere, its disappearing shows as the history folder gone or replaced. |
| **No copy fills a drive** | Before every copy into the history or the project folder (the first copy, Live's backups imported on it, a version's or a save's new files, files stored once the DAW lets go, a restore's staged files, a copy, a mix), `services/project/disk_space.py check_room` compares what it will write with the drive's free space, and refuses with `NotEnoughSpaceError` when less than `SPACE_LEFT_FREE_BYTES` (1 GB) would be left: a full drive would stop the DAW saving the set and other programs writing. What a version will copy is an upper bound (files whose content is stored already are only known once read). The first copy is checked by `AppSession.open_project` before the history folder is even made, so a project too big for its drive is never half started; its size counts the backups too. Backups that no longer fit by then are left out, and the history starts with the starting point alone. Saving a preview to a place the user picks is not checked (it is their Save As), but it is written next to the target and swapped in, so a failure leaves no half file. |
| **A folder that can't be read stops everything** | When the scan can't list a folder of the project (no permission, a failing drive), it raises `UnreadableFolderError` naming the folder (`services/project/project_scanner.py`) instead of skipping it, so no version, save, restore or discard goes ahead as if the folder were empty. A folder deleted while the scan runs is simply gone, and so is a file deleted between being listed and being read, copied into a version or fingerprinted for the status (the DAW makes and removes temporary files, such as Live's `Samples/Recorded/AbletonTmp-*`, while it works): `project_scanner.is_gone` leaves it out only when it is really no longer there, so a "not found" for a file that still exists (trouble with the history's own folder, say) still stops. A path too long to read stops it the same way (`PathTooLongError`, a kind of `UnreadableFolderError`): macOS and Linux say `ENAMETOOLONG`, but Windows, without long paths turned on, says the folder or file is not there, so a "not found" for a path at its 260-character limit counts as too long, never as deleted. The status, asked every few seconds, fails the same way and is logged once until its message changes (`api/frontend_call.py`); the set read-ahead leaves it to the call. On the page, two failed status checks in a row (one can be a hiccup) replace the status with **Can't check for changes** (`ProjectStore.statusProblem`, `header-bar/`), since what it showed is out of date, with Python's reason in a panel (`dialogs/status-problem/`); the next status from Python clears it. |
| **A project inside a project keeps its own history** | A history folder at any depth belongs to the project around it, not to this one: the scan skips every `.redawnance` folder (`services/project/project_scanner.py`), and `ProjectRepository.tracked` leaves paths inside one out of every comparison, restore and discard (`core/history_record_rules.py is_in_a_history_folder`), as Open as copy does. Versions kept before this still hold such paths: they load, but those files are never written, deleted, counted as changes or as files still to store (`services/project/pending_files.py`), nor reported missing after a restore or on the page; matching an earlier version and summaries worked out again compare the same way (`tracked_view`). Paths are read as the system's own files are: on Windows a backslash separates folders, so a record with one is refused (the app writes `/` only); on macOS and Linux it is a letter of a file name, and such a file is kept and restored like any other, which matters for projects shared between systems. The inner project's own files (its sets, samples) stay part of the outer project's versions. |
| **Links are left out of versions** | A symlink or a Windows junction in the project, file or folder, points outside it, so the scan skips it (`services/project/project_scanner.py`, from the folder listing, without an extra call per file): a version never copies what lies elsewhere into the history that travels with the folder. Restore and Discard leave the link alone, as they do any file no version has. |
| **Logic in Python, the page only displays** | The page never touches files; one lock in the API keeps two operations from changing the history at once. Opening a project is one step for both sides: should starting its history, watching it or reading it for the window fail after the session switched (`api/project_calls._show_opened`), the session goes back to the project open before, or to none, and the page, after a failed open, shows what Python has open (`ProjectOpening.openAndShow`), so the two never disagree. |
| **Big sets are read before the lock** | Reading a set's musical facts takes up to two seconds for a big one (Live's demo "Patience": 1.9 s), and after every save the status check needs them. Under the lock, every click waited that long. Calls that need the set on disk (status, keeping a save, View changes, saving a version) first read it outside the lock (`services/daw/set_read_ahead.py`); the result is remembered by content hash (`services/daw/set_summaries.py`, thread-safe), so the locked part finds it read. Only reading happens there: no history, no hash cache. A set saved again mid-read is not remembered under the old content. |
| **Two kinds of dialogs** | Every dialog closes with its **×** and Esc, never while it is busy. A *panel* (`kind="panel"`: Settings, View changes, files in use, samples outside, Find projects, the documents) shows information or applies changes at once, so a click outside closes it too and it needs no Done button. A *form* (saving, restoring, deleting, naming) keeps its Cancel button and ignores a click outside, so a stray click never loses a typed note (`shared/modal-dialog/`). |
| **Wording in text catalogs** | Python's texts in `redawnance/texts/`, the page's in `shared/texts/`. A translation adds a folder; the type checkers make sure it has every text. |
| **One code base for Windows, macOS and Linux** | What differs per system sits in `desktop/` and `app_data_folder.py`. |
| **Tolerant set reading** | A missing XML element gives a partial summary, not an error. Device settings are fingerprinted: ReDAWnance can say *that* a plug-in changed, not *how*. |
| **No new dependencies without a reason** | The tray and starting at login use the system's own calls rather than a library. |

## Where to start reading

1. `core/models/snapshot.py`: what a snapshot is.
2. `services/history/snapshots.py`: the snapshot flow above, in code.
3. `core/history_graph.py`: how the tree and its branches are worked out.
4. `frontend/src/app/project/project-actions.ts`: what the page does on each click.

Every module starts with a short docstring saying what it does.
