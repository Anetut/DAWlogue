/** What the "Copy created" dialog shows after "Open as copy". */
export interface CopyDialogState {
  label: string;
  folder: string;
  mainSetPath: string | null;
  isAbletonRunning: boolean; // Live will ask about the set that is open now
  isBusy: boolean; // asking Ableton to open the copy
  errorMessage: string | null;
}
