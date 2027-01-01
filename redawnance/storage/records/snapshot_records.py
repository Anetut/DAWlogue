"""One JSON file per snapshot in `.redawnance/snapshots/`."""

from dataclasses import dataclass
from pathlib import Path

from redawnance.core.models.snapshot import Snapshot
from redawnance.errors import HistoryStoreError
from redawnance.storage.files.json_files import read_json_file, write_json_atomically
from redawnance.storage.records.snapshot_serialization import snapshot_from_json, snapshot_to_json
from redawnance.texts import texts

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
                snapshots.append(_load_record(record_path))
            except HistoryStoreError:
                unreadable_file_names.append(record_path.name)
        return LoadedSnapshotRecords(snapshots, unreadable_file_names)

    def count(self) -> int:
        """How many records there are, readable or not, without reading them."""
        if not self._folder.is_dir():
            return 0
        return sum(1 for _ in self._folder.glob(f"*{_RECORD_SUFFIX}"))

    def _record_path(self, snapshot_id: str) -> Path:
        return self._folder / f"{snapshot_id}{_RECORD_SUFFIX}"


def _load_record(record_path: Path) -> Snapshot:
    """A record is saved and deleted by its id, so one under another name (a copy, a record
    edited by hand) would never be deleted with its version and come back: damaged. Names
    are unique in a folder, so this also leaves no two records with one id."""
    snapshot = snapshot_from_json(read_json_file(record_path))
    if record_path.name != f"{snapshot.snapshot_id}{_RECORD_SUFFIX}":
        raise HistoryStoreError(texts().history_format.record_under_another_name(record_path.name))
    return snapshot
