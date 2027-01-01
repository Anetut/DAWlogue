/** What "Discard changes" would do, by project-relative path. Mirrors DiscardPlanPayload in
 * redawnance/api/payloads/history.py. */
export interface DiscardPlanPayload {
  putBack: string[]; // changed since the version: its content comes back
  broughtBack: string[]; // deleted since the version: it comes back
  newFiles: string[]; // not in the version: removed only when chosen
}
