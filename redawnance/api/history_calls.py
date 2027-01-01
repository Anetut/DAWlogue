"""Frontend calls about the history: snapshots, audio previews, restoring, and cleaning up."""

from pathlib import Path

from redawnance.api.frontend_api_base import FrontendApiBase
from redawnance.api.frontend_call import exclusive_frontend_call
from redawnance.api.payloads import (
    CleanupPlanPayload,
    CleanupResultPayload,
    CopiedPayload,
    CopyPlanPayload,
    DeletedPayload,
    DeletionPlanPayload,
    ExternalSamplePayload,
    HistoryRemovalPlanPayload,
    MovedAudioPayload,
    PendingSnapshotPayload,
    ProjectPayload,
    RecentProjectPayload,
    RestoredPayload,
    SelectionDeletionPlanPayload,
    SnapshotCreatedPayload,
    ThinningPlanPayload,
    UnsavedChangesPayload,
    UnusedAudioPayload,
)
from redawnance.api.serializers import (
    serialize_cleanup_plan,
    serialize_cleanup_result,
    serialize_copy,
    serialize_deletion,
    serialize_deletion_plan,
    serialize_external_samples,
    serialize_history_removal_plan,
    serialize_moved_audio,
    serialize_recent_projects,
    serialize_restore,
    serialize_selection_deletion_plan,
    serialize_snapshot_creation,
    serialize_thinning_plan,
    serialize_unsaved_changes,
    serialize_unused_audio,
)
from redawnance.core.models.snapshot_kind import SnapshotKind
from redawnance.errors import RedawnanceError
from redawnance.services.exports.previews import (
    attach_preview,
    get_preview_file,
    remove_preview,
    save_preview_copy,
)
from redawnance.services.history.cleanup import clean_up, plan_cleanup
from redawnance.services.history.delete import (
    delete_selection,
    delete_version,
    plan_deleting_selection,
    plan_deletion,
)
from redawnance.services.history.history_removal import delete_project_history, plan_history_removal
from redawnance.services.history.main_branch import make_main_branch
from redawnance.services.history.restore import (
    copy_name_problem,
    restore_as_named_copy,
    restore_into_working_project,
    suggest_copy_name,
)
from redawnance.services.history.save_thinning import plan_thinning
from redawnance.services.history.snapshots import (
    create_snapshot,
    name_save_as_version,
    suggest_label_for_save,
    suggest_next_label,
)
from redawnance.services.history.unsaved_changes import describe_unsaved_changes
from redawnance.services.history.update_version import (
    undo_update,
    update_head,
    why_head_cannot_be_updated,
)
from redawnance.services.project.external_samples import list_current_external_samples
from redawnance.services.project.unused_audio import find_unused_audio, move_unused_audio_to_trash
from redawnance.texts import texts


class HistoryCalls(FrontendApiBase):
    # Snapshots

    @exclusive_frontend_call
    def keep_new_save(self) -> bool:
        """Keep a save if the set was saved in the DAW since the last snapshot; True when one was
        kept. Called every few seconds by the desktop's background thread, not by the frontend."""
        if not self._session.has_open_project or not self._session.preferences().keeps_every_save:
            return False
        return self._save_watcher.check_for_new_save(self._session.repository) is not None

    @exclusive_frontend_call
    def get_unsaved_changes(self) -> UnsavedChangesPayload:
        """What changed since the snapshot the project is on ("View changes")."""
        repository = self._session.repository
        return serialize_unsaved_changes(describe_unsaved_changes(repository, SnapshotKind.SAVE))

    @exclusive_frontend_call
    def prepare_snapshot(self) -> PendingSnapshotPayload:
        repository = self._session.repository
        return {
            **serialize_unsaved_changes(describe_unsaved_changes(repository)),
            "suggestedLabel": suggest_next_label(repository),
            "updateBlockedReason": why_head_cannot_be_updated(repository),
            "unusedAudioBytes": find_unused_audio(repository).total_bytes,
        }

    @exclusive_frontend_call
    def create_snapshot(self, label: str, note: str) -> SnapshotCreatedPayload:
        creation = create_snapshot(self._session.repository, label, note)
        return serialize_snapshot_creation(creation, self._project_payload())

    @exclusive_frontend_call
    def suggest_save_label(self, snapshot_id: str) -> str:
        """The name a save would get as a version: the one after the version it came from."""
        return suggest_label_for_save(self._session.repository, snapshot_id)

    @exclusive_frontend_call
    def name_save(self, snapshot_id: str, label: str, note: str) -> ProjectPayload:
        """Turn a save into a version with the same files."""
        name_save_as_version(self._session.repository, snapshot_id, label, note)
        return self._project_payload()

    @exclusive_frontend_call
    def update_current_version(self) -> SnapshotCreatedPayload:
        """Put the project folder's changes into the version it is on, instead of a new one."""
        creation = update_head(self._session.repository)
        return serialize_snapshot_creation(creation, self._project_payload())

    @exclusive_frontend_call
    def undo_version_update(self, snapshot_id: str) -> ProjectPayload:
        """Give the version back the files it had before its last update."""
        undo_update(self._session.repository, snapshot_id)
        return self._project_payload()

    @exclusive_frontend_call
    def update_note(self, snapshot_id: str, note: str) -> ProjectPayload:
        self._session.repository.update_note(snapshot_id, note)
        return self._project_payload()

    @exclusive_frontend_call
    def rename_branch(self, branch_id: str, name: str) -> ProjectPayload:
        """An empty name brings back the automatic one ("branch from v1.0")."""
        self._session.repository.rename_branch(branch_id, name)
        return self._project_payload()

    @exclusive_frontend_call
    def make_main_branch(self, snapshot_id: str) -> ProjectPayload:
        """Make the version's branch the main one: the leftmost line, from the first version on."""
        make_main_branch(self._session.repository, snapshot_id)
        return self._project_payload()

    @exclusive_frontend_call
    def get_external_samples(self) -> list[ExternalSamplePayload]:
        """Samples the set on disk uses from outside the project folder."""
        samples = list_current_external_samples(self._session.repository)
        return serialize_external_samples(samples)

    # Audio previews

    @exclusive_frontend_call
    def choose_preview(self, snapshot_id: str) -> ProjectPayload | None:
        """Ask for an audio file (a mix exported from the DAW) and attach it to the version.

        None when the file choice is cancelled.
        """
        self._session.repository.get_snapshot(snapshot_id)  # fail before asking for a file
        audio_file = self._dialogs.choose_audio_file()
        if audio_file is None:
            return None
        attach_preview(self._session.repository, snapshot_id, audio_file)
        return self._project_payload()

    @exclusive_frontend_call
    def remove_preview(self, snapshot_id: str) -> ProjectPayload:
        remove_preview(self._session.repository, snapshot_id)
        return self._project_payload()

    @exclusive_frontend_call
    def download_preview(self, snapshot_id: str) -> str | None:
        """Ask where to download the version's audio preview to; the saved path, or None."""
        _stored_path, file_name = get_preview_file(self._session.repository, snapshot_id)
        target = self._dialogs.choose_save_path(file_name)
        if target is None:
            return None
        save_preview_copy(self._session.repository, snapshot_id, target)
        return str(target)

    # Cleaning up

    @exclusive_frontend_call
    def get_deletion_plan(self, snapshot_id: str) -> DeletionPlanPayload:
        """What deleting the version would do; nothing changes yet."""
        return serialize_deletion_plan(plan_deletion(self._session.repository, snapshot_id))

    @exclusive_frontend_call
    def delete_version(self, snapshot_id: str, with_later_versions: bool = False) -> DeletedPayload:
        """With `with_later_versions`, everything saved from it goes too."""
        result = delete_version(self._session.repository, snapshot_id, with_later_versions)
        return serialize_deletion(result, self._project_payload())

    @exclusive_frontend_call
    def get_selection_deletion_plan(self, snapshot_ids: list[str]) -> SelectionDeletionPlanPayload:
        """What deleting the snapshots ticked in delete mode would free; nothing changes yet."""
        plan = plan_deleting_selection(self._session.repository, snapshot_ids)
        return serialize_selection_deletion_plan(plan)

    @exclusive_frontend_call
    def delete_selection(self, snapshot_ids: list[str]) -> DeletedPayload:
        """Delete the ticked snapshots; what came after them stays."""
        result = delete_selection(self._session.repository, snapshot_ids)
        return serialize_deletion(result, self._project_payload())

    @exclusive_frontend_call
    def get_thinning_plan(self) -> ThinningPlanPayload:
        """The older saves "Tidy up saves" would delete; deleting them is delete_selection."""
        return serialize_thinning_plan(plan_thinning(self._session.repository))

    @exclusive_frontend_call
    def get_cleanup_plan(self) -> CleanupPlanPayload:
        """How much space "Clean up history" would free; nothing is removed yet."""
        return serialize_cleanup_plan(plan_cleanup(self._session.repository))

    @exclusive_frontend_call
    def clean_up_history(self) -> CleanupResultPayload:
        return serialize_cleanup_result(clean_up(self._session.repository))

    @exclusive_frontend_call
    def get_unused_audio(self) -> UnusedAudioPayload:
        """Audio files no set in the project folder uses; nothing is moved yet."""
        return serialize_unused_audio(find_unused_audio(self._session.repository))

    @exclusive_frontend_call
    def move_unused_audio_to_trash(self, paths: list[str]) -> MovedAudioPayload:
        """Move the chosen files (if still unused) to the Recycle Bin."""
        if self._shell is None:
            raise RedawnanceError(texts().app.recycle_bin_unavailable)
        moved = move_unused_audio_to_trash(
            self._session.repository, paths, self._shell.move_to_trash
        )
        return serialize_moved_audio(moved, self._project_payload())

    @exclusive_frontend_call
    def get_history_removal_plan(self) -> HistoryRemovalPlanPayload:
        """What "Delete project history" would throw away; nothing is removed yet."""
        return serialize_history_removal_plan(plan_history_removal(self._session.repository))

    @exclusive_frontend_call
    def delete_project_history(self) -> list[RecentProjectPayload]:
        """Close the project and move its history to the Recycle Bin; the recent projects left."""
        if self._shell is None:
            raise RedawnanceError(texts().app.history_removal_unavailable)
        delete_project_history(self._session, self._shell.move_to_trash)
        return serialize_recent_projects(self._session.recent_projects())

    # Restore and copies

    @exclusive_frontend_call
    def restore_snapshot(self, snapshot_id: str) -> RestoredPayload:
        result = restore_into_working_project(
            self._session.repository,
            snapshot_id,
            keeps_saves=self._session.preferences().keeps_every_save,
        )
        return serialize_restore(result, self._project_payload())

    @exclusive_frontend_call
    def get_copy_plan(self, snapshot_id: str) -> CopyPlanPayload:
        """Where "Save as copy" starts: next to the project folder, under a free name."""
        repository = self._session.repository
        parent_folder = repository.project_folder.parent
        return {
            "name": suggest_copy_name(repository, snapshot_id, parent_folder),
            "parentFolder": str(parent_folder),
        }

    @exclusive_frontend_call
    def choose_copy_folder(self, start_in: str) -> str | None:
        """Another folder to save the copy in; None when the choice was cancelled."""
        folder = self._dialogs.choose_folder(start_in=Path(start_in))
        return str(folder) if folder is not None else None

    @exclusive_frontend_call
    def check_copy_name(self, parent_folder: str, name: str) -> str | None:
        """Why the copy can't be saved under this name there, asked while it is typed; None
        when it can."""
        return copy_name_problem(Path(parent_folder), name)

    @exclusive_frontend_call
    def save_snapshot_as_copy(
        self, snapshot_id: str, parent_folder: str, name: str
    ) -> CopiedPayload:
        """Write the version into a new folder `name` in `parent_folder`; the project stays as
        it is."""
        result = restore_as_named_copy(
            self._session.repository, snapshot_id, Path(parent_folder), name
        )
        return serialize_copy(result)
