"""Load and save the RepositoryState (`.dawlogue/state.json`)."""

from pathlib import Path

from dawlogue.constants import HISTORY_SCHEMA_VERSION
from dawlogue.core.models.repository_state import RepositoryState
from dawlogue.errors import HistoryStoreError
from dawlogue.storage.files.json_files import read_json_file, write_json_atomically
from dawlogue.storage.records.record_versions import STATE_FILE_UPGRADES, upgrade_to_current
from dawlogue.texts import texts


class RepositoryStateFile:
    """`state.json`: where the working project is (head), branch names and the DAW.

    "daw_id" and "continues_at" came later than the other keys, so they are optional when reading:
    older histories load.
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
                head_snapshot_id=data["head_snapshot_id"],
                daw_id=data.get("daw_id"),
                branch_names=data["branch_names"],
                continues_at=data.get("continues_at", {}),
            )
        except (KeyError, TypeError) as error:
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
            },
        )
