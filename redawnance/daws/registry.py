"""The DAWs the app supports, and which one a project folder or set file belongs to.

Adding a DAW: implement core.daw.DawFormat in a package next to ableton/ and list it here.
"""

from pathlib import Path

from redawnance.core.daw import DawFormat
from redawnance.daws.ableton.ableton_live import AbletonLive
from redawnance.texts import texts

SUPPORTED_DAWS: tuple[DawFormat, ...] = (AbletonLive(),)


def find_daw_for_folder(folder: Path) -> DawFormat | None:
    """The DAW whose set files are directly in `folder` (the first one listed when several are)."""
    return next((daw for daw in SUPPORTED_DAWS if has_sets_of(folder, daw)), None)


def has_sets_of(folder: Path, daw: DawFormat) -> bool:
    """Whether `folder` directly holds a set file of this DAW."""
    return any(folder.glob(f"*{daw.set_file_extension}"))


def find_daw_for_set_path(set_path: str) -> DawFormat | None:
    """The DAW whose sets have this file's extension ("Song.als" → Ableton Live)."""
    suffix = Path(set_path).suffix.lower()
    return next((daw for daw in SUPPORTED_DAWS if daw.set_file_extension == suffix), None)


def find_daw_by_id(daw_id: str) -> DawFormat | None:
    """The DAW a history recorded (RepositoryState.daw_id), if this app version supports it."""
    return next((daw for daw in SUPPORTED_DAWS if daw.daw_id == daw_id), None)


def describe_supported_sets() -> str:
    """For messages: "Ableton Live set (.als)"; with more DAWs, a list joined by "or"."""
    project = texts().project
    return project.supported_sets_separator.join(
        project.supported_set(daw.name, daw.set_file_extension) for daw in SUPPORTED_DAWS
    )
