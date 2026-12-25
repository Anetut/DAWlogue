import { Injectable, computed, signal } from "@angular/core";

import type { AppInfo } from "../backend/app/models/app-info";
import type { ProjectPayload } from "../backend/project/models/project-payload";
import type { RecentProjectPayload } from "../backend/project/models/recent-project-payload";
import type { WorkingStatusPayload } from "../backend/project/models/working-status-payload";
import { ProjectUtils } from "./utils/project.utils";

/** The single source of UI state. Components read its signals; ProjectActions updates it. */
@Injectable({ providedIn: "root" })
export class ProjectStore {
  private readonly appInfoState = signal<AppInfo | null>(null);
  private readonly projectState = signal<ProjectPayload | null>(null);
  private readonly recentProjectsState = signal<RecentProjectPayload[]>([]);
  private readonly selectedIdState = signal<string | null>(null);
  private readonly detailsPanelCollapsedState = signal(false);
  private readonly keepsEverySaveState = signal(true);
  private readonly followsDawState = signal(true);
  private readonly startsAtLoginState = signal<boolean | null>(null);
  // Runs of saves the tree shows one by one, by the id of the oldest save in the run.
  private readonly expandedSaveGroupsState = signal<ReadonlySet<string>>(new Set());
  // The app starts by looking for the last project, so it is loading until start() says otherwise.
  private readonly loadingMessageState = signal<string | null>("Starting…");

  readonly appInfo = this.appInfoState.asReadonly();
  readonly project = this.projectState.asReadonly();
  readonly recentProjects = this.recentProjectsState.asReadonly();
  readonly selectedSnapshotId = this.selectedIdState.asReadonly();
  readonly isDetailsPanelCollapsed = this.detailsPanelCollapsedState.asReadonly();
  /** Whether a save is kept each time the set is saved in the DAW. */
  readonly keepsEverySave = this.keepsEverySaveState.asReadonly();
  /** Whether the window switches to the project opened in the DAW. */
  readonly followsDaw = this.followsDawState.asReadonly();
  /** Whether DAWlogue starts when the user logs in; null where the system doesn't offer it. */
  readonly startsAtLogin = this.startsAtLoginState.asReadonly();
  readonly expandedSaveGroups = this.expandedSaveGroupsState.asReadonly();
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
    this.expandedSaveGroupsState.set(new Set());
  }

  setKeepsEverySave(keepsEverySave: boolean): void {
    this.keepsEverySaveState.set(keepsEverySave);
  }

  setFollowsDaw(followsDaw: boolean): void {
    this.followsDawState.set(followsDaw);
  }

  setStartsAtLogin(startsAtLogin: boolean | null): void {
    this.startsAtLoginState.set(startsAtLogin);
  }

  /** Show a run of saves one by one, or as one row again. */
  toggleSaveGroup(groupId: string): void {
    const expanded = new Set(this.expandedSaveGroupsState());
    if (!expanded.delete(groupId)) expanded.add(groupId);
    this.expandedSaveGroupsState.set(expanded);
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
}
