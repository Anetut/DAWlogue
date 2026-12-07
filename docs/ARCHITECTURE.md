# Architecture

DAWlogue is a Python app that opens a native window showing an Angular UI. All logic and all file access live in Python; the UI only displays data and forwards clicks. The history of a project is kept in a hidden folder next to it.

## Layers

```mermaid
flowchart TB
    frontend["<b>frontend/</b><br/>Angular UI: components, store"]
    desktop["<b>desktop/</b><br/>opens the window, wires everything together"]
    api["<b>api/</b><br/>the methods JavaScript may call"]
    services["<b>services/</b><br/>use cases: snapshot, restore, status, previews"]
    als["<b>als/</b><br/>reads .als files"]
    storage["<b>storage/</b><br/>the history on disk"]
    core["<b>core/</b><br/>the rules · <b>core/models/</b> the data"]

    frontend -- "window.pywebview.api" --> api
    desktop --> api
    api --> services
    services --> als
    services --> storage
    services --> core
    als --> core
    storage --> core
```

Each layer may only import the layers below it; `tests/test_package_layout.py` checks this.

| Layer | In one line |
|---|---|
| `core/` | Pure rules, no files: history tree and branches, version labels, change summaries (`core/changes/`). `core/models/` holds the immutable data everything passes around. |
| `als/` | Unzips an `.als` (gzipped XML) and reads it into a `ProjectSummary`. One module per piece of a set in `als/parts/`. |
| `storage/` | The hidden `.dawlogue/` folder: file contents, snapshot records, state. |
| `services/` | One module per thing the user can do; combines core, als and storage. `services/project/` is the open project they all work on: its history, and `WorkingProject`, the folder as it is on disk, read once per question. |
| `api/` | `FrontendApi`: thin methods that call a service and return plain dictionaries (`serializers.py` builds them, `payloads.py` describes them, mirrored in `frontend/src/app/backend/models/`). `ports.py` lists what the API needs from the outside (folder and audio file pickers, Ableton, preview links), which `desktop/` provides. |
| `desktop/` | Creates everything and opens the window. The only place that knows how the pieces connect. It sets up the log file (`app_logging.py`: every API call, warnings for expected errors, tracebacks for unexpected ones, errors from the window) and also runs `preview_media_server.py`, a tiny server on 127.0.0.1 that streams audio previews to the player (a random secret in every link keeps other programs out). It is also the only place that differs per system: `default_app.py` opens files like a double-click and `ableton_app.py` finds Live in the process list (Windows, macOS, or Wine on Linux). |
| `frontend/` | Angular. A click calls `ProjectActions` or a dialog's service (`dialogs/`) → `BackendService` (the only code talking to Python) → the answer goes into `ProjectStore` (signals) or the dialog's state → components redraw. |

## Taking a snapshot

From the **Save snapshot** button to `services/snapshot_service.py`:

```mermaid
sequenceDiagram
    participant U as frontend
    participant P as api
    participant S as services
    participant St as storage
    participant A as als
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
- **Files are stored by content hash.** A sample used by ten snapshots is stored once, as in Git. Nothing in `objects/` is deleted except by **Clean up history** (`services/cleanup_service.py`), which removes only files no snapshot or preview refers to, and does nothing while any snapshot record is unreadable. Deleting a version (`services/delete_service.py`) either re-links its children to its parent (recalculating their change summaries and moving a custom branch name along) or removes it with all its descendants, newest first; then it runs that cleanup.
- **A hash cache instead of re-reading files.** Checking for changes costs one `stat` per file, not reading gigabytes of audio.
- **Atomic writes.** Every file is written to a temporary name and then swapped in, so a crash never leaves a half-written record.
- **Never lose work that is not in a snapshot.** Restoring over changes that were not snapshotted saves them as an automatic snapshot first.
- **Every record carries its format version.** Reading upgrades older records step by step (`storage/records/record_versions.py`); history written by a newer app is refused, so an older app can never damage it. One damaged snapshot record hides only that version (the project still opens, with a warning) and is left on disk untouched.
- **Logic in Python, UI only displays.** The frontend never touches files; one lock in the API makes sure two operations never change the history at the same time.
- **Tolerant .als reading.** A missing XML element gives a partial summary, not an error. Device settings are fingerprinted: we can say *that* Serum changed, not *how*. Plugins are judged by the parameter values Live shows for them; their own saved state is opaque and also changes when the sound does not (Addictive Drums 2 stores whether its recorder is running), so it only counts for plugins that show Live no parameters.

## Where to start reading

1. `core/models/snapshot.py`: what a snapshot is.
2. `services/snapshot_service.py`: the snapshot flow above, in code.
3. `core/history_graph.py`: how the tree and its branches are worked out.

Every module starts with a short docstring saying what it does.
