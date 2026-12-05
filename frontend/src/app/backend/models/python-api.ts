import type { AppInfo } from "./app-info";
import type { CleanupPlanPayload } from "./cleanup-plan-payload";
import type { CleanupResultPayload } from "./cleanup-result-payload";
import type { CopiedPayload } from "./copied-payload";
import type { DeletedPayload } from "./deleted-payload";
import type { DeletionPlanPayload } from "./deletion-plan-payload";
import type { ExternalSamplePayload } from "./external-sample-payload";
import type { PendingSnapshotPayload } from "./pending-snapshot-payload";
import type { ProjectPayload } from "./project-payload";
import type { RecentProjectPayload } from "./recent-project-payload";
import type { RestoredPayload } from "./restored-payload";
import type { SnapshotCreatedPayload } from "./snapshot-created-payload";
import type { UnsavedChangesPayload } from "./unsaved-changes-payload";
import type { WorkingStatusPayload } from "./working-status-payload";

/** The raw Python methods exactly as pywebview exposes them (snake_case). */
export interface PythonApi {
  get_app_info(): Promise<AppInfo>;
  log_frontend_error(message: string, details: string): Promise<null>;
  open_log_folder(): Promise<null>;
  reopen_last_project(): Promise<ProjectPayload | null>;
  choose_and_open_project(): Promise<ProjectPayload | null>;
  get_recent_projects(): Promise<RecentProjectPayload[]>;
  open_recent_project(folder: string): Promise<ProjectPayload>;
  remove_recent_project(folder: string): Promise<RecentProjectPayload[]>;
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
  get_cleanup_plan(): Promise<CleanupPlanPayload>;
  clean_up_history(): Promise<CleanupResultPayload>;
  restore_snapshot(snapshot_id: string): Promise<RestoredPayload>;
  restore_snapshot_as_copy(snapshot_id: string): Promise<CopiedPayload | null>;
  open_set_in_ableton(set_path: string): Promise<null>;
  update_note(snapshot_id: string, note: string): Promise<ProjectPayload>;
  rename_branch(branch_id: string, name: string): Promise<ProjectPayload>;
  get_external_samples(): Promise<ExternalSamplePayload[]>;
  is_ableton_running(): Promise<boolean>;
  open_working_set(): Promise<null>;
}
