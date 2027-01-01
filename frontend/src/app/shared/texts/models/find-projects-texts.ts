/** Find projects: the projects opened here before, and a search of a folder for more. */
export interface FindProjectsTexts {
  title: string;
  intro(appName: string): string;
  lookIn: string;
  chooseFolder: string;
  searching(folder: string): string;
  foldersLookedAt(count: number): string;
  stop: string;
  found(count: number): string;
  noneFound(folder: string): string;
  stopped: string;
  knownTitle: string;
  withHistory: string;
  withoutHistory: string;
  open: string;
  startHistory: string;
  notFound: string;
  // Ticking projects to delete their histories in one go.
  deleteHistories: string; // starts ticking
  tickHint: string;
  ticked(count: number): string;
  deleteTicked(count: number): string;
  /** On the start screen and in the project switcher. */
  link: string;
}
