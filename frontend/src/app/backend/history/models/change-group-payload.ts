import type { ChangeGroupKind } from "./change-group-kind";

/** Changes about one thing, e.g. one track. Mirrors ChangeGroupPayload in redawnance/api/payloads/snapshots.py. */
export interface ChangeGroupPayload {
  kind: ChangeGroupKind;
  title: string; // "Song", "Tracks", the track's name, "Samples and files"; empty for "general"
  lines: string[];
}
