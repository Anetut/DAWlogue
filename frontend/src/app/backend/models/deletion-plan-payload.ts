/** What deleting a version would do. Mirrors DeletionPlanPayload in ableton_vcs/api/payloads.py. */
export interface DeletionPlanPayload {
  label: string;
  laterLabels: string[]; // versions saved from it, which stay
  parentLabel: string | null; // where they will follow on from; null: they become a start
  freedBytes: number;
  isCurrent: boolean; // the version the project is on: can't be deleted
  allLaterLabels: string[]; // everything that came from it, newest first
  freedBytesWithLater: number; // deleting it with everything that came from it
  laterIncludeCurrent: boolean; // the project is on one of them: they can't all go
}
