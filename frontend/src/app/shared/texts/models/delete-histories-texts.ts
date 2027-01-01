/** "Delete histories": several projects' histories ticked in Find projects, deleted in one go. */
export interface DeleteHistoriesTexts {
  title: string;
  confirm(count: number): string; // "Delete 3 histories"
  deleting: string; // the confirm button while it works
  whatGoes: string;
  whatStays: string;
  sizeOf(versions: string, size: string): string; // beside each project: "12 versions · 1.2 GB"
  openHere: string; // beside the project open in this window
  total(size: string): string;
  noneCanGo: string;
  // "Type <word> to confirm", around the word.
  typeBefore: string;
  typeAfter: string;
  /** After: the toasts. */
  deleted(count: number): string;
  kept(count: number, names: string): string;
  keptItem(name: string, reason: string): string;
}
