# Architecture

Ableton VCS keeps the history of an Ableton Live project in a hidden folder next to it. This page
covers the parts built so far: the rules, reading `.als` files, and the history on disk.

## Layers

```mermaid
flowchart TB
    als["<b>als/</b><br/>reads .als files"]
    storage["<b>storage/</b><br/>the history on disk"]
    core["<b>core/</b><br/>the rules · <b>core/models/</b> the data"]

    als --> core
    storage --> core
```

Each layer may only import the layers below it; `tests/test_package_layout.py` checks this.

| Layer | In one line |
|---|---|
| `core/` | Pure rules, no files: history tree and branches, version labels, change summaries. `core/models/` holds the immutable data everything passes around. |
| `als/` | Unzips an `.als` (gzipped XML) and reads it into a `ProjectSummary`. One module per piece of a set in `als/parts/`. |
| `storage/` | The hidden `.ableton-vcs/` folder: file contents, snapshot records, state. |

## What goes into a snapshot

```mermaid
flowchart LR
    folder["project folder"] -- "hash each file" --> objects["storage: objects/<br/>new contents only"]
    folder -- "newest .als" --> als["als: ProjectSummary<br/>tempo, tracks, devices,<br/>automation, samples"]
    als --> compare["core: compare with<br/>the previous snapshot"]
    compare --> record["storage: snapshots/&lt;id&gt;.json<br/>file list + summary +<br/>&quot;Tempo 120 → 124 BPM&quot;"]
    objects --> record
```

## On disk

```
<your project>/
  .ableton-vcs/                  hidden
    objects/ab/cdef…             file contents, named by their SHA-256 hash
    snapshots/<id>.json          one record per snapshot: label, note, file list, summary
    state.json                   head (where you are), branch names, export folder
    hash-cache.json              size + modified time → known hash (speed-up only)
```

## Key decisions

- **Files are stored by content hash.** A sample used by ten snapshots is stored once, as in Git.
- **A hash cache instead of re-reading files.** Checking for changes costs one `stat` per file,
  not reading gigabytes of audio.
- **Atomic writes.** Every file is written to a temporary name and then swapped in, so a crash
  never leaves a half-written record.
- **Tolerant .als reading.** A missing XML element gives a partial summary, not an error. Plugin
  state is opaque, so it is fingerprinted: we can say *that* Serum changed, not *how*.

## Where to start reading

1. `core/models/snapshot.py`: what a snapshot is.
2. `core/history_graph.py`: how the tree and its branches are worked out.
3. `storage/history_store.py`: how one project's history folder is put together.

Every module starts with a short docstring saying what it does.
