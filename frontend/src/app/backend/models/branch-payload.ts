/** A branch of the history tree. Mirrors BranchPayload in ableton_vcs/api/payloads.py. */
export interface BranchPayload {
  id: string;
  name: string;
  lane: number;
  tipId: string;
  forkedFromId: string | null;
}
