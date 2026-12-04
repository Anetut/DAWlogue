"""One JSON file per snapshot in `.ableton-vcs/snapshots/`."""

from pathlib import Path

from ableton_vcs.core.models.snapshot import Snapshot
from ableton_vcs.storage.files.json_files import read_json_file, write_json_atomically
from ableton_vcs.storage.records.snapshot_serialization import snapshot_from_json, snapshot_to_json

_RECORD_SUFFIX = ".json"


class SnapshotRecords:
    """The `snapshots/` folder: saves and loads one JSON record per snapshot."""

    def __init__(self, folder: Path) -> None:
        self._folder = folder

    def save(self, snapshot: Snapshot) -> None:
        write_json_atomically(self._record_path(snapshot.snapshot_id), snapshot_to_json(snapshot))

    def load_all(self) -> list[Snapshot]:
        if not self._folder.is_dir():
            return []
        return [
            snapshot_from_json(read_json_file(record_path))
            for record_path in sorted(self._folder.glob(f"*{_RECORD_SUFFIX}"))
        ]

    def _record_path(self, snapshot_id: str) -> Path:
        return self._folder / f"{snapshot_id}{_RECORD_SUFFIX}"
