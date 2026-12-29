import type { PythonApi } from "../python-api";

declare global {
  interface Window {
    pywebview?: { api: PythonApi };
  }
}

/** Reaching the Python API that pywebview puts on `window`. Used only by PythonBridge. */
export class PythonApiUtils {
  /** pywebview injects its API asynchronously after the page loads. */
  static waitForApi(): Promise<PythonApi> {
    return new Promise((resolve) => {
      const resolveWhenInjected = (): void => {
        if (window.pywebview) resolve(window.pywebview.api);
      };
      resolveWhenInjected();
      window.addEventListener("pywebviewready", resolveWhenInjected, { once: true });
    });
  }

  /** pywebview rejects with a plain `{ name, message }` object: `name` is Python's error class. */
  static errorKindOf(error: unknown): string | null {
    if (typeof error === "object" && error !== null && "name" in error) {
      return typeof error.name === "string" ? error.name : null;
    }
    return null;
  }

  /** pywebview rejects with a plain `{ message }` object rather than an Error. */
  static describeError(error: unknown): string {
    if (error instanceof Error) return error.message;
    if (typeof error === "object" && error !== null && "message" in error) {
      return String(error.message);
    }
    return String(error);
  }
}
