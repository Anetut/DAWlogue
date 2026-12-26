/** The header's status badge: "On v1.2 · nothing changed on disk" or "Modified on disk since v1.2". */
export interface WorkingStatusBadge {
  text: string;
  shortText: string; // in a small window: "On v1.2", "Modified · v1.2"
  isModified: boolean;
  details: string; // tooltip: how many files changed, and that only saved changes count
}
