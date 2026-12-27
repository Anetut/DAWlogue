import type { FoundProjectPayload } from "./found-project-payload";

/** How a search for projects is going. Mirrors ProjectSearchPayload in payloads.py. */
export interface ProjectSearchPayload {
  folder: string | null; // where the search looks; null before the first search
  isRunning: boolean;
  foldersLookedAt: number;
  currentFolder: string | null;
  found: FoundProjectPayload[];
  wasCancelled: boolean;
}
