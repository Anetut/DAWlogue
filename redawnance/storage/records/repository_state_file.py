"""Load and save the RepositoryState (`.redawnance/state.json`)."""

from pathlib import Path

from redawnance.constants import HISTORY_SCHEMA_VERSION
from redawnance.core.export_folder_rules import is_inside_project, is_well_formed
from redawnance.core.models.repository_state import RepositoryState
from redawnance.errors import HistoryStoreError
from redawnance.storage.files.json_files import read_json_file, write_json_atomically
from redawnance.storage.records.record_values import optional_text, text_map
from redawnance.storage.records.record_versions import STATE_FILE_UPGRADES, upgrade_to_current
from redawnance.texts import texts


class RepositoryStateFile:
    """`state.json`: where the working project is (head), branch names, the DAW and where its
    mixes are exported.

    "daw_id", "continues_at", "mix_export_folder" and "history_id" came later than the other
    keys, so they are optional when reading: older histories load. An export folder that doesn't
    fit, or lies outside the project, is left out.
    (Early histories had an "export_folder" key that meant something else: never read.)
    """

    def __init__(self, path: Path) -> None:
        self._path = path

    def load(self) -> RepositoryState:
        if not self._path.is_file():
            return RepositoryState()
        data = read_json_file(self._path)
        if not isinstance(data, dict):
            raise HistoryStoreError(texts().history_format.state_file_not_an_object)
        data = upgrade_to_current(data, STATE_FILE_UPGRADES)
        try:
            return RepositoryState(
                head_snapshot_id=optional_text(data["head_snapshot_id"]),
                daw_id=optional_text(data.get("daw_id")),
                branch_names=text_map(data["branch_names"]),
                continues_at=text_map(data.get("continues_at", {})),
                export_folder=_export_folder(data.get("mix_export_folder")),
                history_id=optional_text(data.get("history_id")),
                is_start_finished=data.get("start_finished") is True,
            )
        except (KeyError, TypeError, ValueError, AttributeError) as error:
            raise HistoryStoreError(texts().history_format.state_file_damaged(error)) from error

    def save(self, state: RepositoryState) -> None:
        write_json_atomically(
            self._path,
            {
                "schema_version": HISTORY_SCHEMA_VERSION,
                "head_snapshot_id": state.head_snapshot_id,
                "daw_id": state.daw_id,
                "branch_names": dict(state.branch_names),
                "continues_at": dict(state.continues_at),
                "mix_export_folder": state.export_folder,
                "history_id": state.history_id,
                "start_finished": state.is_start_finished,
            },
        )


def _export_folder(value: object) -> str | None:
    """Only one inside the project: a history travels with its project, and one outside it (any
    folder on any computer) is this computer's to say (app_settings_file.py)."""
    if isinstance(value, str) and is_well_formed(value) and is_inside_project(value):
        return value
    return None
