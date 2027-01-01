import { ErrorUtils } from "../shared/utils/error.utils";
import { Injectable, computed, signal } from "@angular/core";

import type { AppInfo } from "../backend/app/models/app-info";
import type { PreferencesPayload } from "../backend/app/models/preferences-payload";
import type { ProjectPayload } from "../backend/project/models/project-payload";
import type { RecentProjectPayload } from "../backend/project/models/recent-project-payload";
import type { WorkingStatusPayload } from "../backend/project/models/working-status-payload";
import { ProjectUtils } from "./utils/project.utils";

/** The single source of UI state. Components read its signals; the action services in project/ update it. */
@Injectable({ providedIn: "root" })
export class ProjectStore {
  /** A failed check can be a hiccup (the DAW writing a file): only this many in a row warn. */
  private static readonly FAILED_CHECKS_BEFORE_WARNING = 2;

  private readonly appInfoState = signal<AppInfo | null>(null);
  private readonly projectState = signal<ProjectPayload | null>(null);
  private readonly recentProjectsState = signal<RecentProjectPayload[]>([]);
  private readonly selectedIdState = signal<string | null>(null);
  private readonly detailsPanelCollapsedState = signal(false);
  private readonly preferencesState = signal<PreferencesPayload>({
    keepsEverySave: true,
    followsDaw: true,
    startsAtLogin: null,
    keepsRunningWhenClosed: null,
    attachesExports: true,
    defaultExportFolder: "Exports",
    defaultExportFolderIsInProject: true,
    remindsOfUnsavedChanges: null,
    savesUnsavedChanges: null,
    unsavedChangesMinutes: 15,
    unsavedChangesMinutesLeast: 1,
    unsavedChangesMinutesMost: 60,
  });
  // Runs of saves the tree shows one by one, by the id of the oldest save in the run.
  private readonly expandedSaveGroupsState = signal<ReadonlySet<string>>(new Set());
  // The app starts by looking for the last project, so it is loading until start() says otherwise.
  private readonly loadingMessageState = signal<string | null>("Starting…");
  private readonly statusProblemState = signal<string | null>(null);
  private readonly statusProblemKindState = signal<string | null>(null); // Python's error class
  private failedStatusChecks = 0;

  readonly appInfo = this.appInfoState.asReadonly();
  readonly project = this.projectState.asReadonly();
  readonly recentProjects = this.recentProjectsState.asReadonly();
  readonly selectedSnapshotId = this.selectedIdState.asReadonly();
  readonly isDetailsPanelCollapsed = this.detailsPanelCollapsedState.asReadonly();
  /** The user's preferences, the same for every project (the Settings window). */
  readonly preferences = this.preferencesState.asReadonly();
  /** Whether a save is kept each time the set is saved in the DAW. */
  readonly keepsEverySave = computed(() => this.preferencesState().keepsEverySave);
  /** Whether the window switches to the project opened in the DAW. */
  readonly followsDaw = computed(() => this.preferencesState().followsDaw);
  readonly expandedSaveGroups = this.expandedSaveGroupsState.asReadonly();
  /** While a project opens: what to show instead of the welcome screen or the old project. */
  readonly loadingMessage = this.loadingMessageState.asReadonly();
  /** Why the project's status can't be checked (Python's message), after checks failed in a row;
   * null while it can. The status shown meanwhile is out of date, so the header shows this. */
  readonly statusProblem = this.statusProblemState.asReadonly();
  /** The status problem is that the project folder is gone: there is no folder to show. */
  readonly isProjectFolderGone = computed(() =>
    ErrorUtils.isProjectFolderGone(this.statusProblemKindState()),
  );
  /** The status problem is that the history can't be reached: nothing can be saved. */
  readonly isHistoryUnreachable = computed(() =>
    ErrorUtils.isHistoryUnreachable(this.statusProblemKindState()),
  );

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
    this.clearStatusProblem(); // Python just worked out its status
  }

  /** A background status check failed with `message`; the second in a row shows the problem. */
  noteFailedStatusCheck(message: string, kind: string | null = null): void {
    this.failedStatusChecks += 1;
    if (this.failedStatusChecks >= ProjectStore.FAILED_CHECKS_BEFORE_WARNING) {
      this.statusProblemState.set(message);
      this.statusProblemKindState.set(kind);
    }
  }

  /** No project open: the welcome screen. */
  clearProject(): void {
    this.clearStatusProblem();
    this.projectState.set(null);
    this.selectedIdState.set(null);
    this.expandedSaveGroupsState.set(new Set());
  }

  setPreferences(preferences: PreferencesPayload): void {
    this.preferencesState.set(preferences);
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
    this.clearStatusProblem();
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

  private clearStatusProblem(): void {
    this.failedStatusChecks = 0;
    this.statusProblemState.set(null);
    this.statusProblemKindState.set(null);
  }
}
