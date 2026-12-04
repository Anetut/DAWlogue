"""Load and save the RepositoryState (`.ableton-vcs/state.json`)."""

from pathlib import Path

from ableton_vcs.constants import HISTORY_SCHEMA_VERSION
from ableton_vcs.core.models.repository_state import RepositoryState
from ableton_vcs.errors import HistoryStoreError
from ableton_vcs.storage.files.json_files import read_json_file, write_json_atomically


class RepositoryStateFile:
    """`state.json`: where the working project is (head), branch names, export folder."""

    def __init__(self, path: Path) -> None:
        self._path = path

    def load(self) -> RepositoryState:
        if not self._path.is_file():
            return RepositoryState()
        data = read_json_file(self._path)
        try:
            return RepositoryState(
                head_snapshot_id=data["head_snapshot_id"],
                branch_names=data["branch_names"],
                export_folder=data["export_folder"],
            )
        except (KeyError, TypeError) as error:
            raise HistoryStoreError(f"The history state file is damaged: {error!r}") from error

    def save(self, state: RepositoryState) -> None:
        write_json_atomically(
            self._path,
            {
                "schema_version": HISTORY_SCHEMA_VERSION,
                "head_snapshot_id": state.head_snapshot_id,
                "branch_names": dict(state.branch_names),
                "export_folder": state.export_folder,
            },
        )
