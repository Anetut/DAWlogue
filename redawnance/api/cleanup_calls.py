"""Frontend calls that delete or clean up: a version, a selection, old saves (tidy up), stored
files no version needs, unused audio, and a project's whole history, or several projects'
histories at once (ticked in Find projects)."""

from pathlib import Path

from redawnance.api.frontend_api_base import FrontendApiBase
from redawnance.api.frontend_call import exclusive_frontend_call
from redawnance.api.payloads.cleanup import (
    CleanupPlanPayload,
    CleanupResultPayload,
    DeletedPayload,
    DeletionPlanPayload,
    HistoriesDeletedPayload,
    HistoryRemovalPlanPayload,
    HistoryToRemovePayload,
    MovedAudioPayload,
    SelectionDeletionPlanPayload,
    ThinningPlanPayload,
    UnusedAudioPayload,
)
from redawnance.api.payloads.project import (
    RecentProjectPayload,
)
from redawnance.api.serializers.cleanup import (
    serialize_cleanup_plan,
    serialize_cleanup_result,
    serialize_deletion,
    serialize_deletion_plan,
    serialize_histories_removal,
    serialize_histories_removal_plan,
    serialize_history_removal_plan,
    serialize_moved_audio,
    serialize_selection_deletion_plan,
    serialize_thinning_plan,
    serialize_unused_audio,
)
from redawnance.api.serializers.project import serialize_recent_projects
from redawnance.errors import RedawnanceError
from redawnance.services.history.cleanup import clean_up, plan_cleanup
from redawnance.services.history.delete import (
    delete_selection,
    delete_version,
    plan_deleting_selection,
    plan_deletion,
)
from redawnance.services.history.history_removal import (
    delete_histories,
    delete_project_history,
    plan_histories_removal,
    plan_history_removal,
)
from redawnance.services.history.save_thinning import plan_thinning
from redawnance.services.project.unused_audio import find_unused_audio, move_unused_audio_to_trash
from redawnance.texts import texts


class CleanupCalls(FrontendApiBase):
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

    @exclusive_frontend_call
    def get_histories_removal_plan(self, folders: list[str]) -> list[HistoryToRemovePayload]:
        """What deleting these projects' histories would throw away; nothing is removed yet."""
        plans = plan_histories_removal(self._session, [Path(folder) for folder in folders])
        return serialize_histories_removal_plan(plans)

    @exclusive_frontend_call
    def delete_histories(self, folders: list[str]) -> HistoriesDeletedPayload:
        """Move these projects' histories to the Recycle Bin; one that can't go stays, and the
        others go all the same."""
        if self._shell is None:
            raise RedawnanceError(texts().app.history_removal_unavailable)
        removal = delete_histories(
            self._session, [Path(folder) for folder in folders], self._shell.move_to_trash
        )
        return serialize_histories_removal(
            removal,
            serialize_recent_projects(self._session.known_projects()),
            serialize_recent_projects(self._session.recent_projects()),
        )
