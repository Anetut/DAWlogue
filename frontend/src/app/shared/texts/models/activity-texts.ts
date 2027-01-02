/**
 * What the window is doing, shown in the header while it takes a moment ("Restoring v1.2…") and
 * in "Waiting for: Restoring v1.2" when a new action has to wait. Names without the dots.
 */
export interface ActivityTexts {
  running(activity: string): string; // the header's activity line
  waitingFor(activity: string): string;
  // The app and the project.
  startingUp: string;
  openingProject(projectName: string): string;
  closingProject: string;
  changingSetting: string;
  updatingProjectList: string;
  openingFolder: string;
  openingInDaw(dawName: string): string;
  // The history.
  lookingAtChanges: string; // before Save snapshot, or for View changes
  savingVersion(versionLabel: string): string;
  updatingVersion(versionLabel: string): string;
  undoingUpdate(versionLabel: string): string;
  namingSave: string;
  restoring(name: string): string;
  discarding(name: string): string;
  lookingAtDiscard: string;
  writingCopy(name: string): string;
  savingNote: string;
  renamingBranch: string;
  changingMainLine: string;
  attachingAudio: string;
  savingAudio: string;
  removingAudio: string;
  // Freeing space.
  workingOutSpace: string; // a delete or clean-up plan, before its dialog opens
  deleting(name: string): string;
  cleaningUp: string;
  lookingForUnusedAudio: string;
  movingUnusedAudio: string;
  deletingHistory(projectName: string): string;
  deletingHistories(count: number): string;
  startingTour: string;
  endingTour: string;
  gettingReady: string; // anything quick without a better name
}
