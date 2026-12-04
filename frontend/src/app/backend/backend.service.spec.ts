import { TestBed } from "@angular/core/testing";

import { TestPayloads } from "../testing/test-payloads";
import { BackendError } from "./backend-error";
import { BackendService } from "./backend.service";
import type { PythonApi } from "./models/python-api";

function installPythonApi(api: Partial<PythonApi>): void {
  window.pywebview = { api: api as PythonApi };
}

describe("BackendService", () => {
  afterEach(() => {
    delete window.pywebview;
  });

  it("calls the Python method and returns its answer", async () => {
    installPythonApi({ get_project: () => Promise.resolve(TestPayloads.project()) });
    const project = await TestBed.inject(BackendService).getProject();
    expect(project.name).toBe("Song Project");
  });

  it("waits for pywebview to inject its API", async () => {
    const backend = TestBed.inject(BackendService);
    const answer = backend.getProject();
    installPythonApi({
      get_project: () => Promise.resolve(TestPayloads.project({ name: "Late" })),
    });
    window.dispatchEvent(new Event("pywebviewready"));
    expect((await answer).name).toBe("Late");
  });

  it("turns Python errors into a BackendError with Python's message", async () => {
    // pywebview rejects with a plain object, not an Error.
    const rejection = { message: "No project is open." };
    // eslint-disable-next-line @typescript-eslint/prefer-promise-reject-errors -- like pywebview
    installPythonApi({ get_project: () => Promise.reject(rejection) });
    const answer = TestBed.inject(BackendService).getProject();
    await expect(answer).rejects.toThrow(BackendError);
    await expect(answer).rejects.toThrow("No project is open.");
  });
});
