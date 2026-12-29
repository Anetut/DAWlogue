import type { NewProjectPayload } from "../../../backend/project/models/new-project-payload";

/** What the open "Copy … into a history?" question shows. */
export interface BigFirstCopyDialogState {
  projectName: string;
  newProject: NewProjectPayload;
}
