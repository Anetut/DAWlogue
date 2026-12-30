/** A branch of the history tree. Mirrors BranchPayload in redawnance/api/payloads.py. */
export interface BranchPayload {
  id: string;
  name: string;
  lane: number;
  tipId: string;
  forkedFromId: string | null;
}
