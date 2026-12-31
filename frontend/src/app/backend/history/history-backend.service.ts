import { Injectable, inject } from "@angular/core";

import { PythonBridge } from "../python-bridge";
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
 * Python calls about the history: saving and updating versions, restoring, notes, branches,
 * previews.
 */
@Injectable({ providedIn: "root" })
export class HistoryBackendService {
  private readonly python = inject(PythonBridge);

  /** What changed in the project folder since the current snapshot, in words. */
  getUnsavedChanges(): Promise<UnsavedChangesPayload> {
    return this.python.call((api) => api.get_unsaved_changes());
  }

  /** The suggested version name and what changed since the current snapshot, before saving. */
  prepareSnapshot(): Promise<PendingSnapshotPayload> {
    return this.python.call((api) => api.prepare_snapshot());
  }

  createSnapshot(label: string, note: string): Promise<SnapshotCreatedPayload> {
    return this.python.call((api) => api.create_snapshot(label, note));
  }

  /** Put the project folder's changes into the version it is on, instead of a new version. */
  updateCurrentVersion(): Promise<SnapshotCreatedPayload> {
    return this.python.call((api) => api.update_current_version());
  }

  /** The name a save would get as a version: the one after the version it came from. */
  suggestSaveLabel(snapshotId: string): Promise<string> {
    return this.python.call((api) => api.suggest_save_label(snapshotId));
  }

  /** Turn a save into a version with the same files; nothing is stored again. */
  nameSave(snapshotId: string, label: string, note: string): Promise<ProjectPayload> {
    return this.python.call((api) => api.name_save(snapshotId, label, note));
  }

  /** Give the version back the files it had before its last update. */
  undoVersionUpdate(snapshotId: string): Promise<ProjectPayload> {
    return this.python.call((api) => api.undo_version_update(snapshotId));
  }

  /** Make the project folder identical to the version; unsnapshotted changes are saved first. */
  restoreSnapshot(snapshotId: string): Promise<RestoredPayload> {
    return this.python.call((api) => api.restore_snapshot(snapshotId));
  }

  /** Where "Save as copy" starts: a free name, next to the project folder. */
  getCopyPlan(snapshotId: string): Promise<CopyPlanPayload> {
    return this.python.call((api) => api.get_copy_plan(snapshotId));
  }

  /** Another folder to save the copy in; null when the choice was cancelled. */
  chooseCopyFolder(startIn: string): Promise<string | null> {
    return this.python.call((api) => api.choose_copy_folder(startIn));
  }

  /** Why the copy can't be saved under this name there; null when it can. */
  checkCopyName(parentFolder: string, name: string): Promise<string | null> {
    return this.python.call((api) => api.check_copy_name(parentFolder, name));
  }

  /** Write the version into the new folder `name` in `parentFolder`; the project stays as is. */
  saveSnapshotAsCopy(
    snapshotId: string,
    parentFolder: string,
    name: string,
  ): Promise<CopiedPayload> {
    return this.python.call((api) => api.save_snapshot_as_copy(snapshotId, parentFolder, name));
  }

  updateNote(snapshotId: string, note: string): Promise<ProjectPayload> {
    return this.python.call((api) => api.update_note(snapshotId, note));
  }

  /** An empty name brings back the automatic one ("branch from v1.0"). */
  renameBranch(branchId: string, name: string): Promise<ProjectPayload> {
    return this.python.call((api) => api.rename_branch(branchId, name));
  }

  /** The version's branch becomes the main one: the leftmost line, from the first version on. */
  makeMainBranch(snapshotId: string): Promise<ProjectPayload> {
    return this.python.call((api) => api.make_main_branch(snapshotId));
  }

  /** Ask for an audio file and attach it to the version; null when the choice is cancelled. */
  choosePreview(snapshotId: string): Promise<ProjectPayload | null> {
    return this.python.call((api) => api.choose_preview(snapshotId));
  }

  /** Ask where to download the version's audio to; the saved path, or null when cancelled. */
  downloadPreview(snapshotId: string): Promise<string | null> {
    return this.python.call((api) => api.download_preview(snapshotId));
  }

  /** Unlink the audio preview from the version; the version itself is not changed. */
  removePreview(snapshotId: string): Promise<ProjectPayload> {
    return this.python.call((api) => api.remove_preview(snapshotId));
  }

  /** What "Discard changes" would do; nothing changes yet. */
  getDiscardPlan(): Promise<DiscardPlanPayload> {
    return this.python.call((api) => api.get_discard_plan());
  }

  /** Put the project folder back as the version it is on; the new files listed go to the
   * Recycle Bin, the others stay. */
  discardChanges(newFilesToRemove: string[]): Promise<DiscardedPayload> {
    return this.python.call((api) => api.discard_changes(newFilesToRemove));
  }

  /** Attach an exported mix (in the project folder or the export folder) to the version. */
  attachExport(snapshotId: string, exportPath: string): Promise<ProjectPayload> {
    return this.python.call((api) => api.attach_export(snapshotId, exportPath));
  }

  /** Where the open project's mixes go. */
  getExportFolder(): Promise<ExportFolderPayload> {
    return this.python.call((api) => api.get_export_folder());
  }

  /** Ask for the project's export folder (also the default with `forOtherProjectsToo`); null when
   * the choice is cancelled. */
  chooseExportFolder(forOtherProjectsToo: boolean): Promise<ExportFolderPayload | null> {
    return this.python.call((api) => api.choose_export_folder(forOtherProjectsToo));
  }

  /** The project follows the default export folder again. */
  useDefaultExportFolder(): Promise<ExportFolderPayload> {
    return this.python.call((api) => api.use_default_export_folder());
  }
}
