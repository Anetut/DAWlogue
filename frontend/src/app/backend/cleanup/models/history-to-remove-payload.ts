/**
 * A project ticked in Find projects, and what deleting its history would throw away. Mirrors
 * HistoryToRemovePayload in redawnance/api/payloads/cleanup.py.
 */
export interface HistoryToRemovePayload {
  folder: string;
  name: string;
  versionCount: number;
  storedBytes: number;
  whyKept: string | null; // it can't be deleted now; the others still are
  isOpenHere: boolean; // the project open in this window: it closes first
}
