/** Project › Export folder…: where the open project's mixes go. */
export interface ExportFolderDialogTexts {
  title: string;
  intro(projectName: string): string;
  inProject: string;
  outsideProject: string;
  isDefault: string;
  choose: string;
  forOtherProjects: string;
  useDefault(defaultFolder: string): string;
  howItWorks(dawShortName: string): string;
}
