import { Injectable } from "@angular/core";

import { BackendError } from "./backend-error";
import type { AppInfo } from "./models/app-info";
import type { PendingSnapshotPayload } from "./models/pending-snapshot-payload";
import type { ProjectPayload } from "./models/project-payload";
import type { PythonApi } from "./models/python-api";
import type { SnapshotCreatedPayload } from "./models/snapshot-created-payload";
import type { UnsavedChangesPayload } from "./models/unsaved-changes-payload";
import type { WorkingStatusPayload } from "./models/working-status-payload";
import { PythonApiUtils } from "./utils/python-api.utils";

/** The only code that talks to Python. Everything else injects this service. */
@Injectable({ providedIn: "root" })
export class BackendService {
  private readonly pythonApi = PythonApiUtils.waitForApi();

  getAppInfo(): Promise<AppInfo> {
    return this.call((api) => api.get_app_info());
  }

  reopenLastProject(): Promise<ProjectPayload | null> {
    return this.call((api) => api.reopen_last_project());
  }

  chooseAndOpenProject(): Promise<ProjectPayload | null> {
    return this.call((api) => api.choose_and_open_project());
  }

  getProject(): Promise<ProjectPayload> {
    return this.call((api) => api.get_project());
  }

  getWorkingStatus(): Promise<WorkingStatusPayload> {
    return this.call((api) => api.get_working_status());
  }

  /** What changed in the project folder since the current snapshot, in words. */
  getUnsavedChanges(): Promise<UnsavedChangesPayload> {
    return this.call((api) => api.get_unsaved_changes());
  }

  /** The suggested version name and what changed since the current snapshot, before saving. */
  prepareSnapshot(): Promise<PendingSnapshotPayload> {
    return this.call((api) => api.prepare_snapshot());
  }

  createSnapshot(label: string, note: string): Promise<SnapshotCreatedPayload> {
    return this.call((api) => api.create_snapshot(label, note));
  }

  private async call<Result>(invoke: (api: PythonApi) => Promise<Result>): Promise<Result> {
    const api = await this.pythonApi;
    try {
      return await invoke(api);
    } catch (error) {
      throw new BackendError(PythonApiUtils.describeError(error));
    }
  }
}
