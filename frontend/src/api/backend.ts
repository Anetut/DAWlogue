// The only module that talks to Python. Everything else imports `backend` from here.

import type { AppInfo, PythonApi } from "./types";

declare global {
  interface Window {
    pywebview?: { api: PythonApi };
  }
}

const pythonApiReady: Promise<PythonApi> = new Promise((resolve) => {
  if (window.pywebview) {
    resolve(window.pywebview.api);
    return;
  }
  // pywebview injects its API asynchronously after the page loads.
  window.addEventListener("pywebviewready", () => resolve(window.pywebview!.api), { once: true });
});

export const backend = {
  async getAppInfo(): Promise<AppInfo> {
    return (await pythonApiReady).get_app_info();
  },
};
