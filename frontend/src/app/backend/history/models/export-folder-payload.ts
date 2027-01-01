/** Where the open project's mixes are exported. Mirrors ExportFolderPayload in redawnance/api/payloads/history.py. */
export interface ExportFolderPayload {
  folder: string; // as shown: "Exports", "Mixes\Final", or a full path outside the project
  isInProject: boolean; // inside the project: left out of its history
  isProjectsOwn: boolean; // false: the user's default
  defaultFolder: string; // the default, as shown
  defaultIsInProject: boolean;
}
