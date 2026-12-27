/** A mix exported from the DAW into the project folder, attached by itself or asked about. */
export interface ExportTexts {
  attached(fileName: string, versionName: string): string;
  undo: string;
  /** The DAW's set had unsaved changes: the mix sounds like no version that is kept. */
  askUnsaved(fileName: string, dawShortName: string, versionName: string): string;
  /** Which set the DAW had open could not be told. */
  askUnknown(fileName: string, versionName: string): string;
  attach: string;
  ignore: string;
  /** The version has audio already. */
  askReplace(fileName: string, versionName: string): string;
  /** The buttons say which mix stays: a bare "Keep" could mean either one. */
  replace: string;
  keep: string;
  /** Once, after a mix exported outside the export folder: it became part of the history. */
  folderTip(exportFolder: string): string;
  /** A link on the questions, to the switch that turns them off. */
  settings: string;
}
