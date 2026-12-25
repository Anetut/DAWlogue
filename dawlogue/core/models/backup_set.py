"""An older copy of a set that the DAW kept by itself (Live's Backup folder)."""

from dataclasses import dataclass
from datetime import datetime
from pathlib import Path


@dataclass(frozen=True, slots=True)
class BackupSet:
    path: Path  # the copy on disk
    set_name: str  # the set it is a copy of, as it was named then: "Song.als"
    saved_at: datetime  # when the DAW wrote it, timezone-aware
