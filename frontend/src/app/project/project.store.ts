import { Injectable, computed, signal } from "@angular/core";

import type { AppInfo } from "../backend/models/app-info";
import type { ProjectPayload } from "../backend/models/project-payload";
import type { RecentProjectPayload } from "../backend/models/recent-project-payload";
import type { WorkingStatusPayload } from "../backend/models/working-status-payload";
import { ProjectUtils } from "./utils/project.utils";

/** The single source of UI state. Components read its signals; ProjectActions updates it. */
@Injectable({ providedIn: "root" })
export class ProjectStore {
  private readonly appInfoState = signal<AppInfo | null>(null);
  private readonly projectState = signal<ProjectPayload | null>(null);
  private readonly recentProjectsState = signal<RecentProjectPayload[]>([]);
  private readonly selectedIdState = signal<string | null>(null);
  private readonly busyState = signal(false);
  private readonly detailsPanelCollapsedState = signal(false);
  // The app starts by looking for the last project, so it is loading until start() says otherwise.
  private readonly loadingMessageState = signal<string | null>("Starting…");

  readonly appInfo = this.appInfoState.asReadonly();
  readonly project = this.projectState.asReadonly();
  readonly recentProjects = this.recentProjectsState.asReadonly();
  readonly selectedSnapshotId = this.selectedIdState.asReadonly();
  /** True while an action runs; the background status check waits for it. */
  readonly isBusy = this.busyState.asReadonly();
  readonly isDetailsPanelCollapsed = this.detailsPanelCollapsedState.asReadonly();
  /** While a project opens: what to show instead of the welcome screen or the old project. */
  readonly loadingMessage = this.loadingMessageState.asReadonly();

  readonly selectedSnapshot = computed(() =>
    ProjectUtils.findSnapshot(this.projectState(), this.selectedIdState()),
  );
  readonly headSnapshot = computed(() => {
    const project = this.projectState();
    return ProjectUtils.findSnapshot(project, project?.status.headSnapshotId ?? null);
  });

  setAppInfo(appInfo: AppInfo): void {
    this.appInfoState.set(appInfo);
  }

  setRecentProjects(recentProjects: RecentProjectPayload[]): void {
    this.recentProjectsState.set(recentProjects);
  }

  /** Replace the project, keeping the selection if that snapshot still exists. */
  setProject(project: ProjectPayload, selectSnapshotId?: string): void {
    const preferredId = selectSnapshotId ?? this.selectedIdState();
    const keepsSelection = ProjectUtils.findSnapshot(project, preferredId) !== undefined;
    this.projectState.set(project);
    this.selectedIdState.set(keepsSelection ? preferredId : ProjectUtils.defaultSelection(project));
  }

  /** No project open: the welcome screen. */
  clearProject(): void {
    this.projectState.set(null);
    this.selectedIdState.set(null);
  }

  setDetailsPanelCollapsed(isCollapsed: boolean): void {
    this.detailsPanelCollapsedState.set(isCollapsed);
  }

  /** Update the status of the open project; unchanged statuses don't trigger a redraw. */
  setWorkingStatus(status: WorkingStatusPayload): void {
    const project = this.projectState();
    if (!project || ProjectUtils.isSameStatus(project.status, status)) return;
    this.projectState.set({ ...project, status });
  }

  select(snapshotId: string): void {
    this.selectedIdState.set(snapshotId);
  }

  setLoadingMessage(message: string | null): void {
    this.loadingMessageState.set(message);
  }

  setBusy(isBusy: boolean): void {
    this.busyState.set(isBusy);
  }

  /** Runs `task` with the app marked busy, so the background status check waits for it. */
  async whileBusy<Result>(task: () => Promise<Result>): Promise<Result> {
    this.busyState.set(true);
    try {
      return await task();
    } finally {
      this.busyState.set(false);
    }
  }
}
