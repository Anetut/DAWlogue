import type { AppInfo } from "./app-info";
import type { CleanupPlanPayload } from "./cleanup-plan-payload";
import type { CleanupResultPayload } from "./cleanup-result-payload";
import type { HistoryRemovalPlanPayload } from "./history-removal-plan-payload";
import type { MovedAudioPayload } from "./moved-audio-payload";
import type { UnusedAudioPayload } from "./unused-audio-payload";
import type { CopiedPayload } from "./copied-payload";
import type { DeletedPayload } from "./deleted-payload";
import type { DeletionPlanPayload } from "./deletion-plan-payload";
import type { EmailService } from "./email-service";
import type { ExternalSamplePayload } from "./external-sample-payload";
import type { LayoutPayload } from "./layout-payload";
import type { PendingSnapshotPayload } from "./pending-snapshot-payload";
import type { PreferencesPayload } from "./preferences-payload";
import type { PreparedReportPayload } from "./prepared-report-payload";
import type { ProblemReportInfoPayload } from "./problem-report-info-payload";
import type { ProjectPayload } from "./project-payload";
import type { RecentProjectPayload } from "./recent-project-payload";
import type { RestoredPayload } from "./restored-payload";
import type { SelectionDeletionPlanPayload } from "./selection-deletion-plan-payload";
import type { SnapshotCreatedPayload } from "./snapshot-created-payload";
import type { UnsavedChangesPayload } from "./unsaved-changes-payload";
import type { WorkingStatusPayload } from "./working-status-payload";

/** The raw Python methods exactly as pywebview exposes them (snake_case). */
export interface PythonApi {
  get_app_info(): Promise<AppInfo>;
  log_frontend_error(message: string, details: string): Promise<null>;
  open_log_folder(): Promise<null>;
  show_project_folder(): Promise<null>;
  get_problem_report_info(): Promise<ProblemReportInfoPayload>;
  choose_report_screenshots(): Promise<string[]>;
  prepare_problem_report(
    description: string,
    screenshot_paths: string[],
  ): Promise<PreparedReportPayload>;
  write_problem_email(
    service: EmailService,
    description: string,
    report_file_name: string | null,
  ): Promise<boolean>;
  get_layout(): Promise<LayoutPayload>;
  set_details_panel_collapsed(is_collapsed: boolean): Promise<null>;
  get_preferences(): Promise<PreferencesPayload>;
  set_keep_every_save(keeps_every_save: boolean): Promise<PreferencesPayload>;
  reopen_last_project(): Promise<ProjectPayload | null>;
  get_new_project_size(folder: string): Promise<number | null>;
  choose_project_folder(): Promise<string | null>;
  open_project(folder: string): Promise<ProjectPayload>;
  get_recent_projects(): Promise<RecentProjectPayload[]>;
  open_recent_project(folder: string): Promise<ProjectPayload>;
  remove_recent_project(folder: string): Promise<RecentProjectPayload[]>;
  close_project(): Promise<RecentProjectPayload[]>;
  get_project(): Promise<ProjectPayload>;
  get_working_status(): Promise<WorkingStatusPayload>;
  get_unsaved_changes(): Promise<UnsavedChangesPayload>;
  prepare_snapshot(): Promise<PendingSnapshotPayload>;
  create_snapshot(label: string, note: string): Promise<SnapshotCreatedPayload>;
  choose_preview(snapshot_id: string): Promise<ProjectPayload | null>;
  download_preview(snapshot_id: string): Promise<string | null>;
  remove_preview(snapshot_id: string): Promise<ProjectPayload>;
  get_deletion_plan(snapshot_id: string): Promise<DeletionPlanPayload>;
  delete_version(snapshot_id: string, with_later_versions: boolean): Promise<DeletedPayload>;
  get_selection_deletion_plan(snapshot_ids: string[]): Promise<SelectionDeletionPlanPayload>;
  delete_selection(snapshot_ids: string[]): Promise<DeletedPayload>;
  get_cleanup_plan(): Promise<CleanupPlanPayload>;
  clean_up_history(): Promise<CleanupResultPayload>;
  get_history_removal_plan(): Promise<HistoryRemovalPlanPayload>;
  get_unused_audio(): Promise<UnusedAudioPayload>;
  move_unused_audio_to_trash(paths: string[]): Promise<MovedAudioPayload>;
  delete_project_history(): Promise<RecentProjectPayload[]>;
  restore_snapshot(snapshot_id: string): Promise<RestoredPayload>;
  restore_snapshot_as_copy(snapshot_id: string): Promise<CopiedPayload | null>;
  open_set_in_daw(set_path: string): Promise<null>;
  update_note(snapshot_id: string, note: string): Promise<ProjectPayload>;
  rename_branch(branch_id: string, name: string): Promise<ProjectPayload>;
  make_main_branch(snapshot_id: string): Promise<ProjectPayload>;
  update_current_version(): Promise<SnapshotCreatedPayload>;
  undo_version_update(snapshot_id: string): Promise<ProjectPayload>;
  get_external_samples(): Promise<ExternalSamplePayload[]>;
  is_daw_running(): Promise<boolean>;
  open_working_set(): Promise<null>;
}
