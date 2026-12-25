/** The older saves "Tidy up saves" would delete. Mirrors ThinningPlanPayload in payloads.py. */
export interface ThinningPlanPayload {
  saveIds: string[]; // newest first
  saveCount: number; // every save in the history, these included
  freedBytes: number;
}
