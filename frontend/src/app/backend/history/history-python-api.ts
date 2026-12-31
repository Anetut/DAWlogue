import type { CopiedPayload } from "./models/copied-payload";
import type { CopyPlanPayload } from "./models/copy-plan-payload";
import type { ExportFolderPayload } from "./models/export-folder-payload";
import type { DiscardPlanPayload } from "./models/discard-plan-payload";
import type { DiscardedPayload } from "./models/discarded-payload";
import type { PendingSnapshotPayload } from "./models/pending-snapshot-payload";
import type { ProjectPayload } from "../project/models/project-payload";
import type { RestoredPayload } from "./models/restored-payload";
import type { SnapshotCreatedPayload } from "./models/snapshot-created-payload";
import type { UnsavedChangesPayload } from "./models/unsaved-changes-payload";

/**
 * The Python calls about the history: saving and updating versions, restoring, notes, branches,
 * previews (redawnance/api/history_calls.py), as pywebview exposes them.
 */
export interface HistoryPythonApi {
  get_unsaved_changes(): Promise<UnsavedChangesPayload>;
  prepare_snapshot(): Promise<PendingSnapshotPayload>;
  create_snapshot(label: string, note: string): Promise<SnapshotCreatedPayload>;
  update_current_version(): Promise<SnapshotCreatedPayload>;
  suggest_save_label(snapshot_id: string): Promise<string>;
  name_save(snapshot_id: string, label: string, note: string): Promise<ProjectPayload>;
  undo_version_update(snapshot_id: string): Promise<ProjectPayload>;
  restore_snapshot(snapshot_id: string): Promise<RestoredPayload>;
  get_copy_plan(snapshot_id: string): Promise<CopyPlanPayload>;
  choose_copy_folder(start_in: string): Promise<string | null>;
  check_copy_name(parent_folder: string, name: string): Promise<string | null>;
  save_snapshot_as_copy(
    snapshot_id: string,
    parent_folder: string,
    name: string,
  ): Promise<CopiedPayload>;
  update_note(snapshot_id: string, note: string): Promise<ProjectPayload>;
  rename_branch(branch_id: string, name: string): Promise<ProjectPayload>;
  make_main_branch(snapshot_id: string): Promise<ProjectPayload>;
  choose_preview(snapshot_id: string): Promise<ProjectPayload | null>;
  download_preview(snapshot_id: string): Promise<string | null>;
  remove_preview(snapshot_id: string): Promise<ProjectPayload>;
  // redawnance/api/discard_calls.py
  get_discard_plan(): Promise<DiscardPlanPayload>;
  discard_changes(new_files_to_remove: string[]): Promise<DiscardedPayload>;
  // redawnance/api/export_calls.py
  attach_export(snapshot_id: string, export_path: string): Promise<ProjectPayload>;
  get_export_folder(): Promise<ExportFolderPayload>;
  choose_export_folder(for_other_projects_too: boolean): Promise<ExportFolderPayload | null>;
  use_default_export_folder(): Promise<ExportFolderPayload>;
}
