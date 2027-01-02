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

- **pywebview** opens the window with the system's own web view (Edge WebView2 on Windows, WebKit on macOS and Linux) and connects the page to one Python object, `FrontendApi`.
- **Nothing leaves the computer.** There is no server and no account. The only network socket is on 127.0.0.1: it streams audio previews to the page and lets a second start find the running ReDAWnance.
- **The log holds no words the user wrote.** Every call from the page is logged (`api/frontend_call.py`), and the log goes into problem reports. So an argument is logged only when it is on `LOGGED_ARGUMENTS` (ids, paths, names, switches); notes, problem descriptions and window titles are logged as their size only. A test fails when an argument is on neither list, so each new one is a choice. The home folder is written as `~` in every line (`core/home_folder_redaction.py`).

## Words used in the code

The page and the guide speak to musicians; the code has a few words of its own.

| In the code | On screen | What it is |
|---|---|---|
| snapshot | a version, a save… | Anything kept in the history: the project folder as it was at one moment. It has a kind (`core/models/snapshot_kind.py`). |
| version (`SnapshotKind.VERSION`) | v1.0, v1.1… | A snapshot the user named with **Save version**. |
| save (`SAVE`) | a save, 8:20 PM | A snapshot kept by itself each time the set is saved in the DAW. It has no name until the user names it. |
| automatic version (`AUTOMATIC`) | ⚡ automatic | Unsaved work kept just before going back, when **Keep every save** is off. |
| starting point (`STARTING_POINT`) | Starting point | The project as it was when ReDAWnance first opened it. |
| head | You are here | The snapshot the project folder matches (`RepositoryState.head_snapshot_id`). |
| branch, main branch | a lane in the tree, main | A line of snapshots that forked from another. The main one runs in the leftmost lane (`core/main_branch.py`). |
| blob | (never shown) | One stored file content in `.redawnance/objects/`, named by its SHA-256 hash, shared by every snapshot that has that content. |
| pending file | Files Live keeps open | A file the DAW held open when a snapshot was taken. It is recorded now and stored once the DAW lets go (`services/project/pending_files.py`). |
| project summary, change summary | What changed | What a set holds (tempo, tracks, devices…), read by the DAW adapter, and the differences between two summaries, in words (`core/changes/`). |
| history id | (never shown) | A random name a history gets when it starts, kept in `state.json`. It tells one history from another, whatever folder it is in. |
| recent projects, known projects | Recent projects, Opened here before | The last 10 opened, and every project ever opened here (`settings.json`). |
| tour song | Night Drive | The sample song the tour runs on, made in a temporary folder and deleted after (`services/project/tour_song.py`). |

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
| `daws/` | One package per DAW. `daws/ableton/` reads Live's `.als` sets (gzipped XML) into a `ProjectSummary`, one module per part of a set in `als/parts/`, and knows Live's own folders, backups, window title and log. `registry.py` lists the supported DAWs. |
| `storage/` | Files on disk: the hidden `.redawnance/` history (blobs, snapshot records, state) and the per-user settings file. Every write is atomic. |
| `services/` | One module per thing the user can do, grouped by feature: `history/` (save, restore, discard, delete, clean up, tidy up, update, start the history, delete histories), `project/` (the open project and the session, scanning, status, finding projects, disk space, the tour song), `daw/` (following the DAW, unsaved changes, reading sets, keeping saves), `exports/` (mixes and audio previews), and `problem_report.py`. |
| `api/` | `FrontendApi`, the object the page calls. Its methods are thin and grouped by the page's areas (`app_calls.py`, `project_calls.py`, `history_calls.py`, `discard_calls.py`, `export_calls.py`, `cleanup_calls.py`, `project_search_calls.py`, `problem_report_calls.py`, `tour_calls.py`). Each calls a service and returns a plain dictionary, whose shape is in `payloads/<area>.py` and which `serializers/<area>.py` builds. `ports.py` lists what the API needs from the system (dialogs, the DAW programs, starting at login), which `desktop/` provides. |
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
| Action services | `project/` | What a click does: ask Python, put the answer in the store, show a toast. `ProjectOpening` (opening, switching, relinking, closing), `VersionActions` (a version's note, the main branch, undoing an update), `PreviewActions` (audio previews), `ProjectActions` (the project's folder, the DAW, the details panel, the status check). |
| Dialogs | `dialogs/<name>/` | One folder per dialog: the component, its service (opening it, its state, what its buttons do) and its state model. All are placed in `dialogs/dialogs.html`. |
| `TaskQueue` | `shared/task-queue/` | Runs user actions one at a time, in order (Python handles one call at a time anyway), names the running one in the header, and says what a new action waits for. Background work (status checks) runs only when nothing else does. A task never runs another task. |
| Backend services | `backend/<area>/` | One per area of the Python API, each with its payload models. `PythonBridge` is the only code that touches pywebview, so tests fake every area with `TestBackends.provide(fake)`. |
| Toasts and recent problems | `shared/toasts/`, `shared/recent-problems/` | Short messages in the corner. While a dialog is open they move into it, because the page outside an open modal dialog is drawn under it and can't be clicked. An error stays until closed and goes into `RecentProblemsService`, listed by Help › Recent problems. |
| The guide | `dialogs/guide/` | `docs/USER_GUIDE.md`, bundled into the page: `##` headings are groups, `###` headings are topics, one topic at a time, with search (`GuideUtils`). |
| The tour | `tour/` | `TourService` runs the steps (`utils/tour-steps.utils.ts`) on the tour song; `TourOverlay` dims the window and lights each step's target, found by its `data-tour` attribute. It opens menus and Settings the way a click does, and keeps the keyboard's focus in its bubble. |
| Texts | `shared/texts/` | Every text the page writes in code: an interface per area in `models/`, the English wording in `en/`. |

## Where to change what

| To change… | Look in |
|---|---|
| A text the page shows | `frontend/src/app/shared/texts/en/<area>-texts.en.ts` (its shape in `models/`). A few fixed labels are still written in templates. |
| A text Python writes (errors, notes in the tour song) | `redawnance/texts/<area>_texts.py` |
| What a change summary says ("Tempo 120 → 124 BPM") | `core/changes/` (one module per part: song, tracks, devices, clips…) and `core/changes/wording.py` |
| What is read from a Live set | `daws/ableton/als/parts/` (one module per part of a set), then the summary model in `core/models/` |
| How versions are named (v1.0, v1.0.1, v1.0a) | `core/version_label.py` |
| How the tree is laid out | `core/history_graph.py` (Python's order and lanes), `frontend/src/app/history-tree/` (drawing) |
| What Save version, Restore, Discard, Delete or Clean up do | `services/history/snapshots.py`, `restore.py`, `discard.py`, `delete.py`, `cleanup.py` |
| When a save in the DAW is kept | `services/daw/auto_save.py`, run by `desktop/background_save_checks.py` |
| What is left out of versions | `services/project/project_scanner.py`, `DawFormat` (the DAW's own folders and caches) |
| A preference | see [A preference](#a-preference) below |
| The header's buttons and menus | `frontend/src/app/header-bar/` (menus in `utils/header-menus.utils.ts`) |
| A version's details panel | `frontend/src/app/snapshot-details/` |
| The start screen | `frontend/src/app/welcome-screen/` |
| The guide | `docs/USER_GUIDE.md`, with its pictures in `docs/images/` |
| The tour's steps | `frontend/src/app/tour/utils/tour-steps.utils.ts` and their texts in `shared/texts/en/tour-texts.en.ts`; the tour song in `services/project/tour_song.py` |
| Colours, spacing, buttons | `frontend/src/styles/` (`_tokens.scss` first) |
| The app's name | `redawnance/constants.py` `APP_NAME` and `frontend/src/app/shared/texts/app-name.ts`; the history folder's name is `HISTORY_STORE_FOLDER_NAME` |
| The version number | `redawnance/__init__.py`; `tools/check_version_bump.py` says how each kind of commit changes it |
| The installer | `packaging/` and `tools/build_app.py` |

## How to extend

### A call from the page to Python

1. A method on the calls class for the page's area in `api/`, marked `@exclusive_frontend_call`, calling one service.
2. Its result's shape in `api/payloads/<area>.py` and its serializer in `api/serializers/<area>.py`.
3. A new argument name goes on `LOGGED_ARGUMENTS` or `UNLOGGED_ARGUMENTS` in `api/frontend_call.py`.
4. On the page: the method in `backend/<area>/<area>-python-api.ts`, a method on that area's backend service, and the payload model in `backend/<area>/models/`, one per file.

### A text

Python's: an attribute or a small method on the area's class in `redawnance/texts/`. The page's: a field in the area's interface in `shared/texts/models/`, then its English wording in `en/`. A new area of texts is registered in `texts/catalog.py` or `models/app-texts.ts` and `en/app-texts.en.ts`.

### A language

The page: a folder like `shared/texts/en/` with every area's wording (the type checker fails when one text is missing), chosen in `shared/texts/texts.ts`, with `TextUtils.useLocale` for plurals. Python: a subclass of each area's class in `redawnance/texts/` that overrides what it translates, returned by `texts()` for that language.

### A preference

One field in `UserPreferences` (`core/models/user_preferences.py`) and its reading rule in `storage/app_settings_file.py`, one in `PreferencesPayload` and `PreferencesChanges` (`api/payloads/app.py` and their page models), and one row in the Settings window (`dialogs/settings/`): a switch, or a choice of a few options side by side.

### A tour step

A `data-tour="name"` attribute on what it points at, a step in `tour/utils/tour-steps.utils.ts` (`opensMenu` for a menu button, `opensDialog` for a button that opens a dialog), its id in `shared/texts/models/tour-step-id.ts` and its title and text in `en/tour-texts.en.ts`.

### A DAW

A package `daws/<name>/` with a class implementing `DawFormat` (`core/daw.py`) and a reader for its sets, listed in `SUPPORTED_DAWS` (`daws/registry.py`), with tests in `tests/daws/<name>/`. See [Supporting several DAWs](#supporting-several-daws).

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

- **Keeping saves** (`desktop/background_save_checks.py` → `services/daw/auto_save.py`). Between saves, a check looks only at the set files. It looks at every file when a set changed, when the page asks (you came back to the window), and every 5 minutes. A save is kept once the set file looked the same at two checks in a row (Live has finished writing), it can be read, and more than Live's bookkeeping changed. Every call goes through the API's lock, so a check never runs at the same time as something you clicked.
- **Following Live** (`services/daw/follow.py`). Live writes `Loading document "…"` to its own `Log.txt` when it opens a set. The check reads only what Live added since the last look (`daws/ableton/live_log.py`), and the page switches, or offers the project in a bar (`frontend/src/app/daw-follow/`). It pauses while the tour runs.
- **Exports** (`services/exports/watch.py`, `attach.py`, `core/export_rules.py`). The same checks look for an audio file that is new or rewritten since the project opened, outside the DAW's own audio folders (Live's `Samples/`) and not played by the set. Like a save, it counts once it looked the same twice. Of several at once (stems), the shortest name is the full mix. When Live's title has no `*`, the mix sounds like the version the project is on, so it is attached there, with Undo; otherwise the page asks. With **Attach mixes you export** off, nothing is scanned.
- **The export folder** (`services/exports/folder.py`, `core/export_folder_rules.py`). A project's mixes go to its own choice, or else to the user's default (`Exports`, to begin with). A choice inside the project is kept in the history's `state.json`, relative, so it moves with the project. One outside the project is a place on this computer, so it is kept in `settings.json`, by project folder and tied to the history id: another project at the same path never inherits it. `state.json` is never read for an outside folder, since a history travels and could name any folder. The export folder is left out of the project's versions (`ProjectRepository.left_out_folders`, `tracked`), so Restore and Discard never put an old mix over a new one.
- **Unsaved changes in the DAW** (`desktop/unsaved_set_reminders.py` → `services/daw/unsaved_set_check.py` → `core/unsaved_set_rules.py`). Unsaved changes are only in the DAW's memory, so ReDAWnance reads the DAW's window title instead (`Song* - Ableton Live 12 Suite`, `daws/ableton/live_window_title.py`). After the user's interval it reminds from the tray, or, when saving is on, presses Ctrl+S through `SendInput`. It does that only in the DAW's main window while it is the active one, after a few seconds without input, for a saved set of the open project, and checks again just before the keypress that the same window is still active. The check only reads the session, so it takes no lock. Offered on Windows only for now (`api/ports.py UnsavedSetWatching`).
- **The tray** (`desktop/tray/`, `desktop/background_running.py`). Closing the window hides it while there is a tray, unless **Keep running when the window is closed** is off. It uses each system's own calls, with no extra library: `Shell_NotifyIcon` on Windows, an `NSStatusItem` on macOS, none on Linux (desktops there don't share one tray). It imports nothing else of ReDAWnance, so it can become a package of its own.
- **Finding projects** (`services/project/project_search.py`, `project_finder.py`). A search runs on a thread of its own and never takes the API lock: it only reads folder names. A folder is a project when it holds a history or a set of a supported DAW. The search doesn't go into a project, hidden folders or the system's own, and the page follows it every 300 ms.
- **One ReDAWnance at a time** (`desktop/single_instance.py`). The first start holds a lock on a file in the app data folder and listens on a local port written next to it. A later start asks it to show its window and ends.

## The user's preferences

Preferences are the user's, the same for every project, kept per user on this computer. The page shows them in the Settings window (`dialogs/settings/`) and changes them with one call, `update_preferences`, sending only what changed.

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
| Keep every save, follow the DAW, keep running when the window is closed, attach exports and the export folder, the unsaved-changes reminder and saving, and after how long | `settings.json`, in its `preferences` group (`core/models/user_preferences.py`); a value that doesn't fit keeps its default | From the file each time. Keep running is offered only with a tray, unsaved changes only where the DAW's window can be seen |
| Start when you log in | The system's own startup list: the user's Run key on Windows, a LaunchAgent on macOS, an autostart entry on Linux | From the system each time, so turning it off in the system's settings shows in the app too |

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

- Each DAW is one class: its set extension (`.als`), the folders and caches the program writes for itself (`Backup/`, `.asd`), how to read a set into a `ProjectSummary`, how its program shows in the process list, where its log says which set it opened, and how its window title shows unsaved changes.
- The history remembers its DAW (`daw_id` in `state.json`). A history next to another program's project is refused, so two projects' files never mix.
- The page gets the DAW's name with the project and uses it in buttons and messages ("Open in Ableton").

## Saving a version

From the **Save version** button to `services/history/snapshots.py`:

```mermaid
sequenceDiagram
    participant U as page
    participant P as api
    participant S as services
    participant St as storage
    participant A as daws
    participant C as core

    Note over U: Save version (or Ctrl+S)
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
    S->>St: stage every changed file next to its place
    S->>St: swap them all in (or none)
    S->>St: move head to v1.0
    P-->>U: restored + the updated project
    Note over U: Open in Ableton
```

The next snapshot after a restore starts a **branch** by itself: v1.0 already has a child, so the new one forks, named v1.0.1 (a later fork v1.0a, `core/version_label.py`). In the tree a branch gets a lane to the right of the one it forks from (`HistoryGraph.layout`). **Save as copy** writes a version into a new folder the same way and leaves the project alone.

**Discard changes** (`services/history/discard.py`) is the one way back that keeps nothing in the history: the folder goes back to the head. Instead of a safety save, each file it overwrites goes to the Recycle Bin first, and new files go there only when ticked. Like Restore, it first checks that no file it would change is held open, so it never ends halfway.

## On disk

In each project folder:

```
<your project>/
  .redawnance/                   hidden
    objects/ab/cdef…              file contents (blobs), named by their SHA-256 hash
    snapshots/<id>.json           one record per snapshot: kind, label, note, files, summary
    state.json                    head (where you are), branch names, the DAW, the history id
    hash-cache.json               size + modified time → known hash (only a speed-up)
```

Per user (`%APPDATA%\ReDAWnance` on Windows, `~/Library/Application Support/ReDAWnance` on macOS, `~/.config/ReDAWnance` on Linux):

```
ReDAWnance/
  settings.json                   recent and known projects, window layout, "preferences"
  logs/redawnance.log             what the app did, kept up to 5 older files
  instance.lock, instance.port    while ReDAWnance runs: one at a time
```

In the system's temporary folder, only during the tour: `ReDAWnance tour/Night Drive/`, the tour song, emptied when a tour starts and deleted when it ends.

## Key decisions

| Decision | Why, and where |
|---|---|
| **Files are stored by content hash**, as in Git | A sample used by ten versions is stored once. Nothing in `objects/` is deleted except by Clean up, which removes only what no snapshot or preview refers to. |
| **A hash cache** instead of reading files again | Checking for changes costs one `stat` per file, not reading gigabytes of audio. |
| **Atomic writes** | Every file is written under a temporary name and swapped in, so a crash never leaves half a record. On Windows a swap is tried again for about a second while an antivirus or the search indexer holds the file (`storage/files/file_swap.py`). |
| **Never lose work** | Restoring over changes not in the history keeps them as a save first (an automatic version when keeping saves is off). |
| **A restore changes every file or none** | Restore and Save as copy first stage every new file next to its place, where a full disk or a read error stops with the folder untouched, then swap them all in by renames, undoing the ones before if one fails (`storage/files/staged_changes.py`). Only if undoing fails too does the folder stay mixed, and the message names the version that holds it as it was. The app's temporary files have exact names (`storage/files/atomic_write.py`), so the scan skips them and never a user's own file. |
| **A history starts with the project as it is** | The starting point gives every later change something to compare with, and the untouched project can always come back. Starting is all or nothing: a start that fails halfway is undone, and a marker file (`.redawnance/starting`) lets the next open finish or clean up a start a crash cut short (`services/history/starting_point.py`). |
| **…after the song's past from the DAW's own backups** | On the first open, the older sets Live kept in `Backup/` become saves before the starting point, oldest first, dated when Live wrote them (`services/history/backup_import.py`). Backups with nothing changed, or that can't be read, are left out. |
| **Saves are snapshots too**, of another kind | Restoring, copies, deleting and Clean up work on them unchanged. A version describes its changes against the version before it, not the last save (`HistoryGraph.compared_to`). |
| **Every record carries its format version** | Older records are upgraded step by step (`storage/records/record_versions.py`). A history written by a newer app is refused, so an older app can't damage it. |
| **A history is input from outside** | It travels with its project folder, so it may be damaged or made by hand. A record is read only when its paths stay inside the project, its hashes and ids are well formed and its values have the types the app relies on (`core/history_record_rules.py`, `storage/records/record_values.py`). Otherwise it is listed as unreadable and left alone, and the rest of the history opens. |
| **Nothing is opened or written through a link** | The history's own folders must be real folders or the project doesn't open (`storage/history_store.py`): through a link the app would write somewhere else, and Clean up could empty another folder. Links inside the project are left out of versions (`services/project/project_scanner.py`), and Restore, Save as copy and Discard check that no file would land outside the folder through one (`services/project/project_paths.py`). |
| **A moved project is never taken for an empty one** | Every use of the open project goes through `AppSession.repository`, which checks that the project and history folders are still the same folders, by the identity the file system gives them, and that the history still has its history id (`storage/files/folder_identity.py`). Otherwise it raises `ProjectFolderGoneError`, and the page offers **Relink…**, which takes only a folder with the same history id. Without this, a project moved in Explorer looked like one whose files were all deleted. |
| **No copy fills a drive** | Before every copy into the history or the project folder, `services/project/disk_space.py check_room` refuses when less than 1 GB would be left, since a full drive would stop the DAW saving the set. |
| **A folder that can't be read stops everything** | When the scan can't list a folder (no permission, a failing drive, a path too long), it stops with an error naming the folder, so nothing goes ahead as if the folder were empty (`services/project/project_scanner.py`). A file the DAW deletes while the scan runs is simply gone. |
| **A project inside a project keeps its own history** | The scan skips every `.redawnance` folder, and paths inside one are left out of every comparison, restore and discard (`core/history_record_rules.py is_in_a_history_folder`). |
| **Logic in Python, the page only displays** | The page never touches files, and one lock in the API keeps two operations from changing the history at once. Should opening a project fail after the session switched, the session goes back to the project open before, and the page asks which one is open, so the two never disagree (`api/project_calls._show_opened`). |
| **Big sets are read before the lock** | Reading a big set takes up to two seconds. Calls that need it read it first, outside the lock, and remember it by content hash (`services/daw/set_read_ahead.py`, `set_summaries.py`), so clicks don't wait behind a status check. |
| **Two kinds of dialogs** | Every dialog closes with its **×** and Esc, never while it is busy. A *panel* (Settings, View changes, Find projects, the guide…) shows information or applies changes at once, so a click outside closes it too. A *form* (saving, restoring, deleting, naming) keeps its Cancel button and ignores a click outside, so a stray click never loses a typed note (`shared/modal-dialog/`). |
| **The tour runs on a song of its own** | The user's songs are never touched, and every button exists even on a first start. The tour song is opened without joining any list (`AppSession.open_project(remember=False)`), so quitting during the tour reopens the user's own project next time (`api/tour_calls.py`). |
| **Wording in text catalogs** | Python's texts in `redawnance/texts/`, the page's in `shared/texts/`. A translation adds its own; the type checkers make sure it has every text. |
| **One code base for Windows, macOS and Linux** | What differs per system sits in `desktop/` and `app_data_folder.py`. |
| **Tolerant set reading** | A missing XML element gives a partial summary, not an error. Device settings are fingerprinted: ReDAWnance can say *that* a plug-in changed, not *how*. |
| **No new dependencies without a reason** | The tray and starting at login use the system's own calls rather than a library. |

## Where to start reading

1. `core/models/snapshot.py`: what a snapshot is.
2. `services/history/snapshots.py`: saving a version, in code.
3. `core/history_graph.py`: how the tree and its branches are worked out.
4. `api/frontend_api.py`: every call the page can make, by area.
5. `frontend/src/app/project/project-opening.ts`: what the page does when a project opens.

Every module starts with a short docstring saying what it does.
