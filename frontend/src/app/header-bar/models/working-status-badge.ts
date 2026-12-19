/** The header's status badge: "On v1.2 · nothing changed on disk" or "Modified on disk since v1.2". */
export interface WorkingStatusBadge {
  text: string;
  isModified: boolean;
  isBlocked?: boolean; // a file is in use, so whether anything changed is unknown
  details: string; // tooltip: how many files changed, and that only saved changes count
}
