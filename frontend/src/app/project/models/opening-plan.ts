import type { NewProjectPayload } from "../../backend/project/models/new-project-payload";

/** What opening a folder goes on to do, once announced (and, for a big first copy, agreed to). */
export interface OpeningPlan {
  newProject: NewProjectPayload | null; // null: it has a history already
}
