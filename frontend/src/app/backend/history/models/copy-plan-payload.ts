/** What "Save as copy" suggests. Mirrors CopyPlanPayload in redawnance/api/payloads/history.py. */
export interface CopyPlanPayload {
  name: string; // a free folder name, like "Night Drive Project v1.0"
  parentFolder: string; // the folder that holds the project
}
