/** What a snapshot is. Mirrors SnapshotKind in redawnance/core/models/snapshot_kind.py. */
export type SnapshotKind =
  | "version" // saved and named by the user ("Save snapshot")
  | "automatic" // changes not in a snapshot yet, kept before a restore (when saves are not kept)
  | "save" // kept by itself when the set was saved in the DAW; no label until named
  | "starting_point"; // the project as it was when the app first opened it
