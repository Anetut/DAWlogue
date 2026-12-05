/** Errors as the text shown to the user. */
export class ErrorUtils {
  /** Python's readable message (see BackendError), or whatever was thrown, as text. */
  static messageOf(error: unknown): string {
    return error instanceof Error ? error.message : String(error);
  }
}
