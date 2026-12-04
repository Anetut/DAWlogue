/** What the header's status badge shows: "On v1.2 · no changes" or "Modified since v1.2". */
export interface WorkingStatusBadge {
  text: string;
  isModified: boolean;
  details: string; // tooltip: how many files changed
}
