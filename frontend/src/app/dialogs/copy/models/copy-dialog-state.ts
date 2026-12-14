/** What the "Copy created" dialog shows after "Open as copy". */
export interface CopyDialogState {
  label: string;
  folder: string;
  mainSetPath: string | null;
  dawShortName: string; // "Ableton": the button reads "Open in Ableton"
  isDawRunning: boolean; // the DAW will ask about the set that is open now
  isBusy: boolean; // asking the DAW to open the copy
  errorMessage: string | null;
}
