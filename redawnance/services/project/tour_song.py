"""The tour's sample song: a small Live project with a history to show (saves, named versions, a
branch, an audio preview), made in a temporary folder so the tour never touches the user's songs.

Its sets are real Live 12 saves (tour_song_files/, the same as the test fixtures): see
tests/builders/live_12_project.py for what each one holds.
"""

import itertools
import shutil
import tempfile
from collections.abc import Iterator
from datetime import datetime, timedelta
from pathlib import Path

from redawnance.constants import APP_NAME
from redawnance.errors import RedawnanceError
from redawnance.services.exports.previews import attach_preview
from redawnance.services.history.restore import restore_into_working_project
from redawnance.services.history.snapshots import create_save, create_snapshot
from redawnance.services.history.starting_point import start_history
from redawnance.services.project.project_repository import ProjectRepository, utc_now
from redawnance.texts import texts

_SONG_FILES = Path(__file__).resolve().parent / "tour_song_files"
_SAVES = tuple(sorted((_SONG_FILES / "saves").glob("*.als")))
# The sample each save brought into the project, as Live's Collect All and Save copied it.
_SAMPLES_AT_SAVE = {3: ("tone-a.wav",), 4: ("tone-a.wav", "tone-c.wav")}
_HOURS_BETWEEN_SAVES = 5


def tour_folder() -> Path:
    """Where the sample song is made: a folder of the app's own in the system's temporary folder,
    emptied each time, so nothing of the tour is ever left among the user's files."""
    return Path(tempfile.gettempdir()) / f"{APP_NAME} tour"


def make_tour_song(parent: Path) -> Path:
    """Make the song in `parent`, emptied first (a tour the app quit during left it), and return
    its project folder. Its history looks like a few days' work, the project on v1.1."""
    remove_tour_song(parent)
    folder = parent / texts().tour.song_name
    folder.mkdir(parents=True)
    _write_save(folder, 1)
    repository = ProjectRepository.open(folder, clock=_days_of_work())
    start_history(repository)
    _write_save(folder, 2)
    create_save(repository)
    _write_save(folder, 3)
    first = create_snapshot(repository, "v1.0", texts().tour.first_version_note).snapshot
    attach_preview(repository, first.snapshot_id, _SONG_FILES / "Samples" / "tone-a.wav")
    _write_save(folder, 4)
    create_save(repository, texts().tour.save_note)
    _write_save(folder, 3)
    create_save(repository)
    _write_save(folder, 4)
    second = create_snapshot(repository, "v1.1", texts().tour.second_version_note).snapshot
    restore_into_working_project(repository, first.snapshot_id, keeps_saves=True)
    _write_save(folder, 2)
    create_snapshot(repository, "v1.0.1", texts().tour.branch_note)
    restore_into_working_project(repository, second.snapshot_id, keeps_saves=True)
    return folder


def remove_tour_song(parent: Path) -> None:
    """Delete the folder the song was made in; only ever the tour's own folder."""
    if parent.name != tour_folder().name:
        raise RedawnanceError(f"Refusing to delete '{parent}': not the tour's folder.")
    shutil.rmtree(parent, ignore_errors=True)


def _write_save(folder: Path, number: int) -> None:
    """Do what Live did on that save: rewrite the set and collect its samples."""
    shutil.copyfile(_SAVES[number - 1], folder / f"{texts().tour.song_name}.als")
    samples = folder / "Samples" / "Imported"
    for sample in _SAMPLES_AT_SAVE.get(number, ()):
        samples.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(_SONG_FILES / "Samples" / sample, samples / sample)


def _days_of_work() -> "_Clock":
    """A clock that starts three days ago and moves a few hours on each time it is read, never
    past now."""
    return _Clock(utc_now() - timedelta(days=3))


class _Clock:
    def __init__(self, start: datetime) -> None:
        self._steps: Iterator[int] = itertools.count()
        self._start = start

    def __call__(self) -> datetime:
        later = self._start + timedelta(hours=_HOURS_BETWEEN_SAVES * next(self._steps))
        return min(later, utc_now())
