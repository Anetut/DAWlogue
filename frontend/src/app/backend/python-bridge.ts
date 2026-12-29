import { Injectable } from "@angular/core";

import { BackendError } from "./backend-error";
import type { PythonApi } from "./python-api";
import { PythonApiUtils } from "./utils/python-api.utils";

/**
 * The only code that talks to Python: each area's backend service (app/, project/, history/,
 * cleanup/, problem-report/) makes its calls through it. It waits until pywebview has put its
 * API on the page, and turns a Python error into a BackendError with Python's message and kind.
 */
@Injectable({ providedIn: "root" })
export class PythonBridge {
  private readonly pythonApi = PythonApiUtils.waitForApi();

  async call<Result>(invoke: (api: PythonApi) => Promise<Result>): Promise<Result> {
    const api = await this.pythonApi;
    try {
      return await invoke(api);
    } catch (error) {
      throw new BackendError(
        PythonApiUtils.describeError(error),
        PythonApiUtils.errorKindOf(error),
      );
    }
  }
}
