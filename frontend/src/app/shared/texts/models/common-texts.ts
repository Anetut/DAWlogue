/** Texts used all over the app: how long ago, and counts of things. */
export interface CommonTexts {
  justNow: string;
  minutesAgo(minutes: number): string;
  hoursAgo(hours: number): string;
  yesterday: string;
  daysAgo(days: number): string;
  files(count: number): string; // "1 file", "3 files"
  samples(count: number): string;
  versions(count: number): string;
  ok: string; // the only button of a dialog that just informs
  close: string; // a dialog's close button (an X)
  cancel: string; // a question's way out
  clickToClose: string; // over a toast
}
