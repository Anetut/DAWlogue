import { Injectable } from "@angular/core";

import { BackendError } from "./backend-error";
import type { AppInfo } from "./models/app-info";
import type { CleanupPlanPayload } from "./models/cleanup-plan-payload";
import type { CleanupResultPayload } from "./models/cleanup-result-payload";
import type { HistoryRemovalPlanPayload } from "./models/history-removal-plan-payload";
import type { MovedAudioPayload } from "./models/moved-audio-payload";
import type { UnusedAudioPayload } from "./models/unused-audio-payload";
import type { CopiedPayload } from "./models/copied-payload";
import type { DeletedPayload } from "./models/deleted-payload";
import type { DeletionPlanPayload } from "./models/deletion-plan-payload";
import type { SelectionDeletionPlanPayload } from "./models/selection-deletion-plan-payload";
import type { EmailService } from "./models/email-service";
import type { ExternalSamplePayload } from "./models/external-sample-payload";
import type { LayoutPayload } from "./models/layout-payload";
import type { PendingSnapshotPayload } from "./models/pending-snapshot-payload";
import type { PreferencesPayload } from "./models/preferences-payload";
import type { PreparedReportPayload } from "./models/prepared-report-payload";
import type { ProblemReportInfoPayload } from "./models/problem-report-info-payload";
import type { ProjectPayload } from "./models/project-payload";
import type { PythonApi } from "./models/python-api";
import type { RecentProjectPayload } from "./models/recent-project-payload";
import type { RestoredPayload } from "./models/restored-payload";
import type { SnapshotCreatedPayload } from "./models/snapshot-created-payload";
import type { UnsavedChangesPayload } from "./models/unsaved-changes-payload";
import type { WorkingStatusPayload } from "./models/working-status-payload";
import { PythonApiUtils } from "./utils/python-api.utils";

/** The only code that talks to Python. Everything else injects this service. */
@Injectable({ providedIn: "root" })
export class BackendService {
  private readonly pythonApi = PythonApiUtils.waitForApi();

  /** Write an error of the window's own code into the app's log file. */
  async logFrontendError(message: string, details: string): Promise<void> {
    await this.call((api) => api.log_frontend_error(message, details));
  }

  /** Show the folder with the log files (Explorer, Finder or the Linux file manager). */
  async openLogFolder(): Promise<void> {
    await this.call((api) => api.open_log_folder());
  }

  /** The open project's folder, in Explorer, Finder or the Linux file manager. */
  async showProjectFolder(): Promise<void> {
    await this.call((api) => api.show_project_folder());
  }

  /** Where problem reports go, and the setup details every report includes. */
  getProblemReportInfo(): Promise<ProblemReportInfoPayload> {
    return this.call((api) => api.get_problem_report_info());
  }

  /** Pick screenshots for a problem report; empty when cancelled. */
  chooseReportScreenshots(): Promise<string[]> {
    return this.call((api) => api.choose_report_screenshots());
  }

  /** Save the report zip and show it in its folder. */
  prepareProblemReport(
    description: string,
    screenshotPaths: string[],
  ): Promise<PreparedReportPayload> {
    return this.call((api) => api.prepare_problem_report(description, screenshotPaths));
  }

  /**
   * Open a new email to the report address in Gmail, Outlook.com or the email program, asking for
   * the report file when there is one. False: nothing could open it.
   */
  writeProblemEmail(
    service: EmailService,
    description: string,
    reportFileName: string | null,
  ): Promise<boolean> {
    return this.call((api) => api.write_problem_email(service, description, reportFileName));
  }

  getAppInfo(): Promise<AppInfo> {
    return this.call((api) => api.get_app_info());
  }

  /** How the window was arranged last time. */
  getLayout(): Promise<LayoutPayload> {
    return this.call((api) => api.get_layout());
  }

  async setDetailsPanelCollapsed(isCollapsed: boolean): Promise<void> {
    await this.call((api) => api.set_details_panel_collapsed(isCollapsed));
  }

  getPreferences(): Promise<PreferencesPayload> {
    return this.call((api) => api.get_preferences());
  }

  setKeepEverySave(keepsEverySave: boolean): Promise<PreferencesPayload> {
    return this.call((api) => api.set_keep_every_save(keepsEverySave));
  }

  /** Bytes opening the folder copies into a new history; null when it has a history. */
  getNewProjectSize(folder: string): Promise<number | null> {
    return this.call((api) => api.get_new_project_size(folder));
  }

  reopenLastProject(): Promise<ProjectPayload | null> {
    return this.call((api) => api.reopen_last_project());
  }

  /** The folder picked in the folder dialog, or null when cancelled; opening it is separate. */
  chooseProjectFolder(): Promise<string | null> {
    return this.call((api) => api.choose_project_folder());
  }

  openProject(folder: string): Promise<ProjectPayload> {
    return this.call((api) => api.open_project(folder));
  }

  /** Most recently opened first, the open project included. */
  getRecentProjects(): Promise<RecentProjectPayload[]> {
    return this.call((api) => api.get_recent_projects());
  }

  openRecentProject(folder: string): Promise<ProjectPayload> {
    return this.call((api) => api.open_recent_project(folder));
  }

  /** Take a project off the recent list (nothing on disk changes); the updated list. */
  removeRecentProject(folder: string): Promise<RecentProjectPayload[]> {
    return this.call((api) => api.remove_recent_project(folder));
  }

  /** Close the open project (nothing on disk changes); the recent projects to show instead. */
  closeProject(): Promise<RecentProjectPayload[]> {
    return this.call((api) => api.close_project());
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

  /** Ask for an audio file and attach it to the version; null when the choice is cancelled. */
  choosePreview(snapshotId: string): Promise<ProjectPayload | null> {
    return this.call((api) => api.choose_preview(snapshotId));
  }

  /** Ask where to download the version's audio to; the saved path, or null when cancelled. */
  downloadPreview(snapshotId: string): Promise<string | null> {
    return this.call((api) => api.download_preview(snapshotId));
  }

  /** Unlink the audio preview from the version; the version itself is not changed. */
  removePreview(snapshotId: string): Promise<ProjectPayload> {
    return this.call((api) => api.remove_preview(snapshotId));
  }

  /** What deleting the version would do; nothing changes yet. */
  getDeletionPlan(snapshotId: string): Promise<DeletionPlanPayload> {
    return this.call((api) => api.get_deletion_plan(snapshotId));
  }

  /** With `withLaterVersions`, everything saved from it is deleted too. */
  deleteVersion(snapshotId: string, withLaterVersions = false): Promise<DeletedPayload> {
    return this.call((api) => api.delete_version(snapshotId, withLaterVersions));
  }

  /** What deleting the snapshots ticked in delete mode would free; nothing changes yet. */
  getSelectionDeletionPlan(snapshotIds: string[]): Promise<SelectionDeletionPlanPayload> {
    return this.call((api) => api.get_selection_deletion_plan(snapshotIds));
  }

  /** Delete the ticked snapshots; what came after them stays. */
  deleteSelection(snapshotIds: string[]): Promise<DeletedPayload> {
    return this.call((api) => api.delete_selection(snapshotIds));
  }

  /** How much space "Clean up history" would free; nothing is removed yet. */
  getCleanupPlan(): Promise<CleanupPlanPayload> {
    return this.call((api) => api.get_cleanup_plan());
  }

  cleanUpHistory(): Promise<CleanupResultPayload> {
    return this.call((api) => api.clean_up_history());
  }

  /** Audio files no set in the project folder uses; nothing is moved yet. */
  getUnusedAudio(): Promise<UnusedAudioPayload> {
    return this.call((api) => api.get_unused_audio());
  }

  /** Move the chosen files (if still unused) to the Recycle Bin. */
  moveUnusedAudioToTrash(paths: string[]): Promise<MovedAudioPayload> {
    return this.call((api) => api.move_unused_audio_to_trash(paths));
  }

  /** What "Delete project history" would throw away; nothing is removed yet. */
  getHistoryRemovalPlan(): Promise<HistoryRemovalPlanPayload> {
    return this.call((api) => api.get_history_removal_plan());
  }

  /** Close the project and move its history to the Recycle Bin; the recent projects left. */
  deleteProjectHistory(): Promise<RecentProjectPayload[]> {
    return this.call((api) => api.delete_project_history());
  }

  /** Make the project folder identical to the version; unsnapshotted changes are saved first. */
  restoreSnapshot(snapshotId: string): Promise<RestoredPayload> {
    return this.call((api) => api.restore_snapshot(snapshotId));
  }

  /** Ask for a folder, then write the version into a new folder there; null when cancelled. */
  restoreSnapshotAsCopy(snapshotId: string): Promise<CopiedPayload | null> {
    return this.call((api) => api.restore_snapshot_as_copy(snapshotId));
  }

  async openSetInDaw(setPath: string): Promise<void> {
    await this.call((api) => api.open_set_in_daw(setPath));
  }

  updateNote(snapshotId: string, note: string): Promise<ProjectPayload> {
    return this.call((api) => api.update_note(snapshotId, note));
  }

  /** An empty name brings back the automatic one ("branch from v1.0"). */
  renameBranch(branchId: string, name: string): Promise<ProjectPayload> {
    return this.call((api) => api.rename_branch(branchId, name));
  }

  /** Put the project folder's changes into the version it is on, instead of a new version. */
  updateCurrentVersion(): Promise<SnapshotCreatedPayload> {
    return this.call((api) => api.update_current_version());
  }

  /** Give the version back the files it had before its last update. */
  undoVersionUpdate(snapshotId: string): Promise<ProjectPayload> {
    return this.call((api) => api.undo_version_update(snapshotId));
  }

  /** The version's branch becomes the main one: the leftmost line, from the first version on. */
  makeMainBranch(snapshotId: string): Promise<ProjectPayload> {
    return this.call((api) => api.make_main_branch(snapshotId));
  }

  /** Samples the set on disk uses from outside the project folder, and which are missing. */
  getExternalSamples(): Promise<ExternalSamplePayload[]> {
    return this.call((api) => api.get_external_samples());
  }

  isDawRunning(): Promise<boolean> {
    return this.call((api) => api.is_daw_running());
  }

  /** Open the set of the version the project folder is on, like a double-click in Explorer. */
  async openWorkingSet(): Promise<void> {
    await this.call((api) => api.open_working_set());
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
