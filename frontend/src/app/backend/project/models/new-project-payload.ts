/** What a first open starts the history with. Mirrors NewProjectPayload in redawnance/api/payloads/project.py. */
export interface NewProjectPayload {
  sizeBytes: number; // copied into the new history
  backupCount: number; // older copies of its sets the DAW kept, which become saves
  freeBytes: number; // free on its drive now: a big first copy is asked about first
}
