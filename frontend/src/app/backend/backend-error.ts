/** A failure reported by Python, carrying a message that is safe to show to the user. */
export class BackendError extends Error {
  /** Python's error class, e.g. "ProjectFolderGoneError" (redawnance/errors.py); null if unknown. */
  constructor(
    message: string,
    readonly kind: string | null = null,
  ) {
    super(message);
  }
}
