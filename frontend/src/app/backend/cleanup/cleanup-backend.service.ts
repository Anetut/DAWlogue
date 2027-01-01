import { Injectable, inject } from "@angular/core";

import { PythonBridge } from "../python-bridge";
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
 * Python calls about freeing space: deleting versions and saves, cleaning up, unused audio,
 * deleting a project's history, or several at once.
 */
@Injectable({ providedIn: "root" })
export class CleanupBackendService {
  private readonly python = inject(PythonBridge);

  /** What deleting the version would do; nothing changes yet. */
  getDeletionPlan(snapshotId: string): Promise<DeletionPlanPayload> {
    return this.python.call((api) => api.get_deletion_plan(snapshotId));
  }

  /** With `withLaterVersions`, everything saved from it is deleted too. */
  deleteVersion(snapshotId: string, withLaterVersions = false): Promise<DeletedPayload> {
    return this.python.call((api) => api.delete_version(snapshotId, withLaterVersions));
  }

  /** What deleting the snapshots ticked in delete mode would free; nothing changes yet. */
  getSelectionDeletionPlan(snapshotIds: string[]): Promise<SelectionDeletionPlanPayload> {
    return this.python.call((api) => api.get_selection_deletion_plan(snapshotIds));
  }

  /** Delete the ticked snapshots; what came after them stays. */
  deleteSelection(snapshotIds: string[]): Promise<DeletedPayload> {
    return this.python.call((api) => api.delete_selection(snapshotIds));
  }

  /** The older saves "Tidy up saves" would delete; deleting them is `deleteSelection`. */
  getThinningPlan(): Promise<ThinningPlanPayload> {
    return this.python.call((api) => api.get_thinning_plan());
  }

  /** How much space "Clean up history" would free; nothing is removed yet. */
  getCleanupPlan(): Promise<CleanupPlanPayload> {
    return this.python.call((api) => api.get_cleanup_plan());
  }

  cleanUpHistory(): Promise<CleanupResultPayload> {
    return this.python.call((api) => api.clean_up_history());
  }

  /** What "Delete project history" would throw away; nothing is removed yet. */
  getHistoryRemovalPlan(): Promise<HistoryRemovalPlanPayload> {
    return this.python.call((api) => api.get_history_removal_plan());
  }

  /** Audio files no set in the project folder uses; nothing is moved yet. */
  getUnusedAudio(): Promise<UnusedAudioPayload> {
    return this.python.call((api) => api.get_unused_audio());
  }

  /** Move the chosen files (if still unused) to the Recycle Bin. */
  moveUnusedAudioToTrash(paths: string[]): Promise<MovedAudioPayload> {
    return this.python.call((api) => api.move_unused_audio_to_trash(paths));
  }

  /** Close the project and move its history to the Recycle Bin; the recent projects left. */
  deleteProjectHistory(): Promise<RecentProjectPayload[]> {
    return this.python.call((api) => api.delete_project_history());
  }

  /** What deleting these projects' histories would throw away; nothing is removed yet. */
  getHistoriesRemovalPlan(folders: string[]): Promise<HistoryToRemovePayload[]> {
    return this.python.call((api) => api.get_histories_removal_plan(folders));
  }

  /** Move these projects' histories to the Recycle Bin; one that can't go stays. */
  deleteHistories(folders: string[]): Promise<HistoriesDeletedPayload> {
    return this.python.call((api) => api.delete_histories(folders));
  }
}
