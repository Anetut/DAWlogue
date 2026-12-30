import { BackendError } from "../../backend/backend-error";

/** Errors as the text shown to the user. */
export class ErrorUtils {
  // Python's errors (redawnance/errors.py): the project folder moved away or was replaced while
  // open, or only its history folder is gone (the project folder is still there).
  private static readonly PROJECT_FOLDER_GONE = "ProjectFolderGoneError";
  private static readonly HISTORY_FOLDER_GONE = "HistoryFolderGoneError";
  private static readonly PROJECT_NOT_OPEN = "ProjectNotOpenError";
  private static readonly RECENT_PROJECT_GONE = "RecentProjectGoneError";

  /** Python's error class, e.g. "ProjectFolderGoneError"; null for an error of the page. */
  static kindOf(error: unknown): string | null {
    return error instanceof BackendError ? error.kind : null;
  }

  /** Python has no project open (the welcome screen). */
  static isNoProjectOpen(error: unknown): boolean {
    return ErrorUtils.kindOf(error) === ErrorUtils.PROJECT_NOT_OPEN;
  }

  /** A project picked from the recent list is no longer in its folder: ask what to do. */
  static isRecentProjectGone(error: unknown): boolean {
    return ErrorUtils.kindOf(error) === ErrorUtils.RECENT_PROJECT_GONE;
  }

  /** The open project's folder is no longer where it was opened: there is nothing to show. */
  static isProjectFolderGone(kind: string | null): boolean {
    return kind === ErrorUtils.PROJECT_FOLDER_GONE;
  }

  /** The project's history can't be reached (its folder or the project's is gone): nothing can
   * be kept until the project is opened again. */
  static isHistoryUnreachable(kind: string | null): boolean {
    return kind === ErrorUtils.PROJECT_FOLDER_GONE || kind === ErrorUtils.HISTORY_FOLDER_GONE;
  }

  /** Python's readable message (see BackendError), or whatever was thrown, as text. */
  static messageOf(error: unknown): string {
    return error instanceof Error ? error.message : String(error);
  }
}
