import type { CleanupPlanPayload } from "./models/cleanup-plan-payload";
import type { CleanupResultPayload } from "./models/cleanup-result-payload";
import type { DeletedPayload } from "./models/deleted-payload";
import type { DeletionPlanPayload } from "./models/deletion-plan-payload";
import type { HistoriesDeletedPayload } from "./models/histories-deleted-payload";
import type { HistoryRemovalPlanPayload } from "./models/history-removal-plan-payload";
import type { HistoryToRemovePayload } from "./models/history-to-remove-payload";
import type { MovedAudioPayload } from "./models/moved-audio-payload";
import type { RecentProjectPayload } from "../project/models/recent-project-payload";
import type { SelectionDeletionPlanPayload } from "./models/selection-deletion-plan-payload";
import type { ThinningPlanPayload } from "./models/thinning-plan-payload";
import type { UnusedAudioPayload } from "./models/unused-audio-payload";

/**
 * The Python calls about freeing space: deleting versions and saves, cleaning up, unused audio,
 * deleting histories (redawnance/api/cleanup_calls.py), as pywebview exposes them.
 */
export interface CleanupPythonApi {
  get_deletion_plan(snapshot_id: string): Promise<DeletionPlanPayload>;
  delete_version(snapshot_id: string, with_later_versions: boolean): Promise<DeletedPayload>;
  get_selection_deletion_plan(snapshot_ids: string[]): Promise<SelectionDeletionPlanPayload>;
  delete_selection(snapshot_ids: string[]): Promise<DeletedPayload>;
  get_thinning_plan(): Promise<ThinningPlanPayload>;
  get_cleanup_plan(): Promise<CleanupPlanPayload>;
  clean_up_history(): Promise<CleanupResultPayload>;
  get_history_removal_plan(): Promise<HistoryRemovalPlanPayload>;
  get_unused_audio(): Promise<UnusedAudioPayload>;
  move_unused_audio_to_trash(paths: string[]): Promise<MovedAudioPayload>;
  delete_project_history(): Promise<RecentProjectPayload[]>;
  get_histories_removal_plan(folders: string[]): Promise<HistoryToRemovePayload[]>;
  delete_histories(folders: string[]): Promise<HistoriesDeletedPayload>;
}
