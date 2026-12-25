# Architecture

DAWlogue is a Python app that opens a native window showing an Angular UI. All logic and all file access live in Python; the UI only displays data and forwards clicks. The history of a project is kept in a hidden folder next to it.

## Layers

```mermaid
flowchart TB
    frontend["<b>frontend/</b><br/>Angular UI: components, store"]
    desktop["<b>desktop/</b><br/>opens the window, wires everything together"]
    api["<b>api/</b><br/>the methods JavaScript may call"]
    services["<b>services/</b><br/>use cases: snapshot, restore, status, previews"]
    daws["<b>daws/</b><br/>one adapter per DAW: Ableton Live"]
    storage["<b>storage/</b><br/>the history on disk"]
    core["<b>core/</b><br/>the rules · <b>core/models/</b> the data"]

    frontend -- "window.pywebview.api" --> api
    desktop --> api
    api --> services
    services --> daws
    services --> storage
    services --> core
    daws --> core
    storage --> core
```

Each layer may only import the layers below it; `tests/test_package_layout.py` checks this.

| Layer | In one line |
|---|---|
| `core/` | Pure rules, no files: history tree and branches, version labels, change summaries (`core/changes/`). `core/models/` holds the immutable data everything passes around. `core/daw.py` is `DawFormat`, the interface every supported DAW implements. |
| `daws/` | One package per DAW. `daws/ableton/` is Ableton Live: `ableton_live.py` (its set extension, its own folders and caches, how its program shows in the process list) and `als/`, which unzips an `.als` (gzipped XML) and reads it into a `ProjectSummary`, one module per piece of a set in `als/parts/`. `registry.py` lists the supported DAWs and finds the one a folder or set file belongs to. |
| `storage/` | The hidden `.dawlogue/` folder: file contents, snapshot records, state. |
| `services/` | One module per thing the user can do; combines core, daws and storage. `services/project/` is the open project they all work on: its DAW, its history, and `WorkingProject`, the folder as it is on disk, read once per question. |
| `api/` | `FrontendApi`: thin methods that call a service and return plain dictionaries, grouped by area (`project_calls.py`, `history_calls.py`, `problem_report_calls.py`); `frontend_call.py` runs each call under one lock and logs it (`serializers.py` builds them, `payloads.py` describes them, mirrored in the `models/` folders of `frontend/src/app/backend/`). `ports.py` lists what the API needs from the outside (folder and audio file pickers, the DAW programs, preview links), which `desktop/` provides. |
| `desktop/` | Creates everything and opens the window. The only place that knows how the pieces connect. It sets up the log file (`app_logging.py`: every API call, warnings for expected errors, tracebacks for unexpected ones, errors from the window) and also runs `preview_media_server.py`, a tiny server on 127.0.0.1 that streams audio previews to the player (a random secret in every link keeps other programs out). It is also the only place that differs per system: `default_app.py` opens files like a double-click and `daw_programs.py` lists the running processes, in which each DAW recognises its program (Live: Windows, macOS, or Wine on Linux). |
| `texts/` | Every text Python shows the user, one class per area (`restore_texts.py`, `history_texts.py`…): fixed texts are attributes, texts with values in them are small methods whose arguments name the values. Any layer may use it through `texts()`; it uses nothing. |
| `frontend/` | Angular. A click calls `ProjectActions` or a dialog's service (`dialogs/`) → the backend service of its area (`backend/app/`, `project/`, `history/`, `cleanup/`, `problem-report/`, each with its payload models and its part of the Python API), which calls through `PythonBridge` (the only code talking to Python), in its turn: `shared/task-queue/task-queue.ts` runs what the user started one at a time, in order (as Python handles its calls one at a time), names it in the header while it takes a moment and says what a new action waits for, and runs background work (the status check, showing a kept save) only when nothing else runs → the answer goes into `ProjectStore` (signals) or the dialog's state → components redraw. |

## Supporting several DAWs

Everything that differs between music programs sits behind one interface, `DawFormat` in `core/daw.py`; the rest of the app (history, snapshots, restore, change summaries) never names a DAW.

```mermaid
flowchart LR
    services["services/<br/>ProjectRepository, scanner, set summaries"] -- "uses" --> port["core/daw.py<br/><b>DawFormat</b> (interface)"]
    registry["daws/registry.py<br/>SUPPORTED_DAWS, find_daw_for_folder()"] -- "lists" --> live["daws/ableton/<br/><b>AbletonLive</b>"]
    live -. "implements" .-> port
    services -- "asks which DAW" --> registry
    desktop["desktop/daw_programs.py<br/>process list"] -- "asks is_running_in()" --> port
```

- **Strategy:** each DAW is one class with the same methods: its set extension (`.als`), the folders and caches the program writes for itself (`Backup/`, `.asd`), `read_set_summary()` (set file → `ProjectSummary`) and `is_running_in()` (is the program in a process list).
- **Registry:** `daws/registry.py` lists the supported DAWs and picks one for a folder (by the set files in it) or for a set file (by its extension).
- **Ports and adapters:** `DawFormat` is the port, defined in `core`; `daws/` holds the adapters. `ProjectRepository` gets its DAW once when the project opens and passes it on, so nothing below asks "which DAW?" again.
- The history remembers its DAW (`daw_id` in `state.json`), so a folder that later holds sets of two programs still opens as the one it was made for. Older histories get it filled in when they are first opened. A history that ends up next to another program's project (its `.dawlogue` folder copied over) is refused: the folder has no set of the history's DAW but does have another DAW's, and saving or restoring there would mix the two projects' files.
- The `ProjectSummary` model is shared: a DAW fills in what its files record and leaves the rest empty. What only a DAW knows travels as data, not as code in `core`: for example `rendered_sample_paths`, the samples the DAW rendered itself (Live's Consolidate), which `core/changes/consolidation.py` uses to recognise a consolidation.
- The frontend gets the DAW's name with the project (`ProjectPayload.daw`) and uses it in buttons and messages ("Open in Ableton", "Save your set in Ableton first").

**Adding a DAW:** a package `daws/<name>/` with a class implementing `DawFormat` and a reader for its set files, listed in `SUPPORTED_DAWS`; tests in `tests/daws/<name>/`. Still Ableton-specific today: the advice texts in some dialogs (Live's "Collect All and Save", "Don't Save") and the welcome screen; they become per-DAW once a second DAW needs different wording.

## Taking a snapshot

From the **Save snapshot** button to `services/snapshot_service.py`:

```mermaid
sequenceDiagram
    participant U as frontend
    participant P as api
    participant S as services
    participant St as storage
    participant A as daws
    participant C as core

    Note over U: Save snapshot (or Ctrl+S)
    U->>P: prepare_snapshot()
    P-->>U: suggested name "v1.2" + what changed so far (nothing stored yet)
    U->>P: create_snapshot("v1.2", note)
    P->>S: create_snapshot(label, note)
    S->>St: scan the project folder
    St-->>S: files + content hashes (hash cache skips unchanged files)
    S->>St: store only new contents in objects/
    S->>A: read the newest .als
    A-->>S: tempo, tracks, devices, notes, automation, samples
    S->>C: compare with the current snapshot
    C-->>S: "Tempo 120 → 124 BPM", "'Keys': notes 12 added", …
    S->>St: save snapshots/<id>.json, move head to it
    S-->>P: the new snapshot + samples outside the project folder
    P-->>U: snapshot id + updated project → tree selects the new version
```

## Restoring a version

From the **Restore this version…** button to `services/restore_service.py`:

```mermaid
sequenceDiagram
    participant U as frontend
    participant P as api
    participant S as services
    participant St as storage

    Note over U: Restore this version… → confirm
    U->>P: restore_snapshot(v1.0)
    P->>S: restore_into_working_project(v1.0)
    opt project changed since the last snapshot
        S->>St: save an automatic snapshot first, so nothing is lost
    end
    S->>St: delete files v1.0 does not have
    S->>St: copy back files whose content differs (from objects/)
    S->>St: move head to v1.0
    P-->>U: restored + automatic snapshot name + updated project
    Note over U: Open in Ableton
    U->>P: open_working_set()
    Note over P: desktop opens the .als like a double-click
```

Your next snapshot after a restore starts a **new branch** automatically: v1.0 already has a child (v1.1), so the new one forks. It is suggested as v1.0.1; a later fork from v1.0 as v1.0a (`core/version_label.py`). In the tree, a branch always gets a lane to the right of the one it forks from (`HistoryGraph.layout`). **Open as copy** (`restore_as_copy`) does the same copying, but into a new, empty folder, and leaves your project alone.

## On disk

```
<your project>/
  .dawlogue/                  hidden
    objects/ab/cdef…             file contents, named by their SHA-256 hash
    snapshots/<id>.json          one record per snapshot: label, note, file list, summary
    state.json                   head (where you are), branch names
    hash-cache.json              size + modified time → known hash (speed-up only; files saved in the last 2 s are re-read)
```

## Key decisions

- **One code base for Windows, macOS and Linux.** Everything that differs per system sits in `desktop/` (opening files, finding Live) and `app_data_folder.py` (where settings and logs go). Sample paths in a set are read the way the system that saved it reads them (`services/external_samples.py`): `C:/...` ignores case, `/Users/...` does not.
- **Files are stored by content hash.** A sample used by ten snapshots is stored once, as in Git. Nothing in `objects/` is deleted except by **Clean up history** (`services/cleanup_service.py`), which removes only files no snapshot or preview refers to, and does nothing while any snapshot record is unreadable. Deleting a version (`services/delete_service.py`) either re-links its children to its parent (recalculating their change summaries and moving a custom branch name along) or removes it with all its descendants, newest first; then it runs that cleanup. Delete mode (`delete_selection`, frontend `delete-mode/`) deletes several snapshots the same way as a single one kept apart from its descendants, newest first, so the history stays whole if it stops halfway, and runs the cleanup once at the end. **Tidy up saves** (`services/save_thinning.py`) only picks saves to delete (one per hour, day or week as they age, per branch and version they follow; never versions, marked saves, the head or a branch's last save); deleting them goes through the same `delete_selection`.
- **A hash cache instead of re-reading files.** Checking for changes costs one `stat` per file, not reading gigabytes of audio.
- **Atomic writes.** Every file is written to a temporary name and then swapped in, so a crash never leaves a half-written record.
- **Never lose work that is not in a snapshot.** Restoring over changes that were not snapshotted keeps them as a save first (an automatic version when keeping saves is off).
- **A history starts with the project as it is.** Opening a project with no history (`services/starting_point.py`) stores a **Starting point** version first, so every later change is described against something and the untouched project can always be restored. It is stored without a label or note: each side names and describes it by its kind, in the app's language (`texts/`), as with saves. The first open reads every file anyway, and storing a file fingerprints it while copying, so it costs little extra; the window shows the size first (`get_new_project_size`). If storing fails, the project still opens without it.
- **Every save in the DAW is kept, as a snapshot without a label.** `desktop/background_save_checks.py` asks `FrontendApi.keep_new_save` every 4 seconds, on its own thread, so it works while the window is minimized and never runs at the same time as a user action (the API lock). `services/auto_save.py` only counts saves made while it watches (opening a project, or turning the setting on, remembers the set file), and keeps a save once the set file looked the same at two checks (the DAW has finished writing), it can be read, and more than Live's bookkeeping changed. Between saves a check only looks at the sets: those in the project folder itself and those the last full look found further in. It looks at every file when a set changed, when the window refreshes its status (you came back to it, or it is showing), and at least every 5 minutes, which finds a set saved somewhere new. Saves are ordinary snapshots of another kind (`Snapshot.kind`: version, automatic, save or starting point; `core/models/snapshot_kind.py`), so restoring, copies, pending files, deleting and cleanup work on them unchanged; only naming and comparing look past them: a version describes its changes against the version before it (`HistoryGraph.compared_to`), and **Save snapshot** on an unchanged save turns that save into the version instead of storing it twice. Any save can be named the same way (`snapshot_service.name_save_as_version`); the versions after it are then described against it. The tree folds a run of saves into one row (`history-tree/utils/history-rows.utils.ts`). The same background thread follows the project open in the DAW: `services/daw_follow.py` reads what the DAW added to its own log since the last look (`DawFormat.opened_set_logs` / `sets_opened_in_log`; for Live, the `Loading document "…"` lines of `Log.txt` in its preferences folder, `daws/ableton/live_log.py`), and the window switches to that project, or offers it in a bar when it has no history or a dialog is open (`frontend/src/app/daw-follow/`). Starting at login is the system's own way, behind `api/ports.py LoginStart` (`desktop/login_start.py`: the user's Run key on Windows, a LaunchAgent on macOS, an autostart entry on Linux); it starts the app with `--minimized`, and whether it is on is read from the system each time, so turning it off in the system's settings shows in the app too. Closing the window hides it while there is a tray (`desktop/background_running.py`, through pywebview's closing event); the tray is written on each system's own calls, without a dependency (`desktop/tray/`: Shell_NotifyIcon through ctypes on Windows, an NSStatusItem through PyObjC on macOS, none on Linux) and imports nothing else of DAWlogue, a rule `tests/test_package_layout.py` checks, so it can become a package of its own. Only one DAWlogue runs at a time (`desktop/single_instance.py`): the first holds a lock on a file in the app data folder and listens on a 127.0.0.1 port written next to it; a later start asks it to show its window and ends (a start at login just ends).
- **Every record carries its format version.** Reading upgrades older records step by step (`storage/records/record_versions.py`); history written by a newer app is refused, so an older app can never damage it. One damaged snapshot record hides only that version (the project still opens, with a warning) and is left on disk untouched.
- **Wording lives in text catalogs, not in code.** Python's texts are in `dawlogue/texts/`, the window's in `frontend/src/app/shared/texts/` (an interface per area in `models/`, the English wording in `en/`, read through `Texts.current`; plurals through `TextUtils.plural`, which follows each language's plural rules). Changing what the app says means editing those files only. A translation adds a class or folder per language: TypeScript and mypy then check that it has every text, with the same values. Each side keeps the texts it shows itself; Python sends the frontend codes and values, not finished words, wherever it can.
- **Logic in Python, UI only displays.** The frontend never touches files; one lock in the API makes sure two operations never change the history at the same time.
- **Tolerant .als reading.** A missing XML element gives a partial summary, not an error. Device settings are fingerprinted: we can say *that* Serum changed, not *how*. Plugins are judged by the parameter values Live shows for them; their own saved state is opaque and also changes when the sound does not (Addictive Drums 2 stores whether its recorder is running), so it only counts for plugins that show Live no parameters.

## Where to start reading

1. `core/models/snapshot.py`: what a snapshot is.
2. `services/snapshot_service.py`: the snapshot flow above, in code.
3. `core/history_graph.py`: how the tree and its branches are worked out.

Every module starts with a short docstring saying what it does.
