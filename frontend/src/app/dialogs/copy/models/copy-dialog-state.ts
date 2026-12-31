/** What the "Save as copy" dialog shows: first the copy's name and folder, then the copy. */
export interface CopyDialogState {
  step: "name" | "saved";
  snapshotId: string;
  versionName: string; // "v1.0"
  name: string; // the copy's folder name, as typed
  parentFolder: string; // where it goes
  nameProblem: string | null; // why that name can't be used there (Python checks it)
  folder: string | null; // once saved: the copy's folder
  mainSetPath: string | null; // once saved: its set, to open in the project's DAW
  dawShortName: string; // "Ableton": the button reads "Open in Ableton"
  asksToSaveFirst: boolean; // the DAW is open with unsaved changes (or may be): save them first
  isBusy: boolean; // saving the copy, or asking the DAW to open it
  errorMessage: string | null;
}
