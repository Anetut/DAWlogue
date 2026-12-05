"""A throwaway Ableton project folder on disk, for tests of services and the API."""

import gzip
import itertools
from collections.abc import Callable
from datetime import datetime, timedelta
from pathlib import Path

from ableton_vcs.services.project.project_repository import ProjectRepository
from tests.builders.als_files import make_als_xml, make_track_xml, write_als
from tests.builders.files import write_file
from tests.builders.snapshots import BASE_TIME

PROJECT_FOLDER_NAME = "Song Project"
MAIN_SET_NAME = "Song.als"


def make_ticking_clock() -> Callable[[], datetime]:
    """A clock that moves one minute forward on every call, so snapshot order is predictable."""
    minutes = itertools.count()
    return lambda: BASE_TIME + timedelta(minutes=next(minutes))


class SongProject:
    """`Song Project/` with a set, a sample, an Ableton backup and an analysis (.asd) file."""

    def __init__(self, root: Path) -> None:
        self.root = root
        self.folder = root / PROJECT_FOLDER_NAME
        self.saves_again = 0
        self.save_set(tempo=120, track_names=["Drums"])
        write_file(self.folder / "Samples" / "kick.wav", b"kick")
        write_file(self.folder / "Samples" / "kick.wav.asd", b"analysis")
        write_file(self.folder / "Backup" / "Song [2026-01-01].als", b"backup")

    def open_repository(self) -> ProjectRepository:
        return ProjectRepository.open(self.folder, clock=make_ticking_clock())

    def save_set(self, tempo: float, track_names: list[str]) -> None:
        """Simulate pressing Ctrl+S in Ableton with the given tempo and audio tracks."""
        tracks_xml = "".join(
            make_track_xml("AudioTrack", index + 1, name) for index, name in enumerate(track_names)
        )
        write_als(self.folder / MAIN_SET_NAME, make_als_xml(tempo=tempo, tracks_xml=tracks_xml))

    def save_set_again(self) -> None:
        """Simulate an undo, a redo and Ctrl+S: the file changes, nothing musical does."""
        set_path = self.folder / MAIN_SET_NAME
        xml = gzip.decompress(set_path.read_bytes()).decode("utf-8")
        self.saves_again += 1
        write_als(set_path, f"{xml}<!-- selection and playhead, save {self.saves_again} -->")

    def write_set_xml(self, xml: str) -> None:
        write_als(self.folder / MAIN_SET_NAME, xml)

    def read_file(self, relative_path: str) -> bytes:
        return (self.folder / relative_path).read_bytes()
