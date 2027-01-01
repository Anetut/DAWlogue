/** A branch of the history tree. Mirrors BranchPayload in redawnance/api/payloads/snapshots.py. */
export interface BranchPayload {
  id: string;
  name: string;
  lane: number;
  tipId: string;
  forkedFromId: string | null;
}
