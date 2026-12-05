"""One JSON file per snapshot in `.ableton-vcs/snapshots/`."""

from dataclasses import dataclass
from pathlib import Path

from ableton_vcs.core.models.snapshot import Snapshot
from ableton_vcs.errors import HistoryStoreError
from ableton_vcs.storage.files.json_files import read_json_file, write_json_atomically
from ableton_vcs.storage.records.snapshot_serialization import snapshot_from_json, snapshot_to_json

_RECORD_SUFFIX = ".json"


@dataclass(frozen=True, slots=True)
class LoadedSnapshotRecords:
    snapshots: list[Snapshot]
    # Records that could not be read (damaged, e.g. by a crash or a sync tool). They stay on disk
    # untouched; the rest of the history still opens.
    unreadable_file_names: list[str]


class SnapshotRecords:
    """The `snapshots/` folder: saves and loads one JSON record per snapshot."""

    def __init__(self, folder: Path) -> None:
        self._folder = folder

    def save(self, snapshot: Snapshot) -> None:
        write_json_atomically(self._record_path(snapshot.snapshot_id), snapshot_to_json(snapshot))

    def delete(self, snapshot_id: str) -> None:
        self._record_path(snapshot_id).unlink(missing_ok=True)

    def load_all(self) -> LoadedSnapshotRecords:
        """A record from a newer app version stops the load (HistoryFromNewerAppError): the
        history must not be used, let alone written, by an app that cannot read all of it."""
        snapshots: list[Snapshot] = []
        unreadable_file_names: list[str] = []
        if not self._folder.is_dir():
            return LoadedSnapshotRecords(snapshots, unreadable_file_names)
        for record_path in sorted(self._folder.glob(f"*{_RECORD_SUFFIX}")):
            try:
                snapshots.append(snapshot_from_json(read_json_file(record_path)))
            except HistoryStoreError:
                unreadable_file_names.append(record_path.name)
        return LoadedSnapshotRecords(snapshots, unreadable_file_names)

    def _record_path(self, snapshot_id: str) -> Path:
        return self._folder / f"{snapshot_id}{_RECORD_SUFFIX}"
