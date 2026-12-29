import { TestBed } from "@angular/core/testing";

import { TestPayloads } from "../testing/test-payloads";
import { BackendError } from "./backend-error";
import { ProjectBackendService } from "./project/project-backend.service";
import type { PythonApi } from "./python-api";
import { PythonBridge } from "./python-bridge";

function installPythonApi(api: Partial<PythonApi>): void {
  window.pywebview = { api: api as PythonApi };
}

describe("PythonBridge", () => {
  afterEach(() => {
    delete window.pywebview;
  });

  it("calls the Python method and returns its answer", async () => {
    installPythonApi({ get_project: () => Promise.resolve(TestPayloads.project()) });
    const project = await TestBed.inject(PythonBridge).call((api) => api.get_project());
    expect(project.name).toBe("Song Project");
  });

  it("waits for pywebview to inject its API", async () => {
    const answer = TestBed.inject(PythonBridge).call((api) => api.get_project());
    installPythonApi({
      get_project: () => Promise.resolve(TestPayloads.project({ name: "Late" })),
    });
    window.dispatchEvent(new Event("pywebviewready"));
    expect((await answer).name).toBe("Late");
  });

  it("turns Python errors into a BackendError with Python's message", async () => {
    // pywebview rejects with a plain object, not an Error.
    const rejection = { name: "ProjectNotOpenError", message: "No project is open." };
    // eslint-disable-next-line @typescript-eslint/prefer-promise-reject-errors -- like pywebview
    installPythonApi({ get_project: () => Promise.reject(rejection) });
    const answer = TestBed.inject(PythonBridge).call((api) => api.get_project());
    await expect(answer).rejects.toThrow(BackendError);
    await expect(answer).rejects.toThrow("No project is open.");
    await expect(answer).rejects.toMatchObject({ kind: "ProjectNotOpenError" });
  });

  it("is what each area's backend service calls through", async () => {
    installPythonApi({ get_project: () => Promise.resolve(TestPayloads.project()) });
    const project = await TestBed.inject(ProjectBackendService).getProject();
    expect(project.name).toBe("Song Project");
  });
});
