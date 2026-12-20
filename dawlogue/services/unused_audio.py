"""Audio files in the project folder that no set in it uses, to move to the Recycle Bin.

Consolidating leaves the clips it replaced behind, and takes you never use pile up, so a project
folder slowly fills with audio no set plays. Every set in the folder counts (an alternative mix
keeps its samples), and the files go to the Recycle Bin, never deleted for good.

Only offered when the project folder matches its version: then every one of these files is also
kept in the history, whatever happens to the Recycle Bin. Plug-ins that load audio themselves
(a sampler with its own file browser) are not seen; the dialog says so.
"""

from collections.abc import Callable, Collection
from dataclasses import dataclass
from pathlib import Path, PurePosixPath

from dawlogue.constants import AUDIO_FILE_SUFFIXES
from dawlogue.errors import DawlogueError
from dawlogue.services.external_samples import project_relative_sample_path
from dawlogue.services.project.project_repository import ProjectRepository
from dawlogue.services.project.working_project import WorkingProject
from dawlogue.services.set_summaries import read_set_summary_by_content

MoveToTrash = Callable[[Path], None]  # raises DawlogueError when nothing was moved


@dataclass(frozen=True, slots=True)
class UnusedFile:
    path: str  # project-relative, "Samples/Processed/Consolidate/Lead [2026-01-01].wav"
    size_bytes: int


@dataclass(frozen=True, slots=True)
class UnusedAudio:
    files: tuple[UnusedFile, ...]  # sorted by path
    # Why nothing can be moved now, for the user; None when the files can be moved.
    blocked_reason: str | None = None

    @property
    def total_bytes(self) -> int:
        return sum(file.size_bytes for file in self.files)


@dataclass(frozen=True, slots=True)
class MovedAudio:
    moved: tuple[UnusedFile, ...]
    failed: tuple[str, ...]  # could not be moved (in use); left where they are

    @property
    def moved_bytes(self) -> int:
        return sum(file.size_bytes for file in self.moved)


def find_unused_audio(repository: ProjectRepository) -> UnusedAudio:
    """The project's audio files that no set in the folder uses, and whether they can be moved."""
    working = WorkingProject.read(repository)
    used = _paths_the_sets_use(working)
    if used is None:
        return UnusedAudio((), _UNREADABLE_SET)
    files = tuple(
        UnusedFile(file.relative_path, file.status.size_bytes)
        for file in working.files
        if PurePosixPath(file.relative_path).suffix.lower() in AUDIO_FILE_SUFFIXES
        and file.relative_path.lower() not in used
        and file.relative_path not in working.manifest.pending  # in use right now
    )
    return UnusedAudio(files, _why_not_now(repository, working))


def move_unused_audio_to_trash(
    repository: ProjectRepository, paths: Collection[str], move_to_trash: MoveToTrash
) -> MovedAudio:
    """Move the chosen files, worked out again first: only ones still unused now are moved."""
    unused = find_unused_audio(repository)
    if unused.blocked_reason is not None:
        raise DawlogueError(unused.blocked_reason)
    chosen = [file for file in unused.files if file.path in set(paths)]
    moved, failed = [], []
    for file in chosen:
        try:
            move_to_trash(repository.project_folder / file.path)
        except DawlogueError:
            failed.append(file.path)
        else:
            moved.append(file)
    return MovedAudio(tuple(moved), tuple(failed))


_UNREADABLE_SET = (
    "A set in the project folder could not be read, so it is not known which audio it uses. "
    "Nothing is offered, so that no file a set needs is moved."
)


def _paths_the_sets_use(working: WorkingProject) -> set[str] | None:
    """Lower-case project-relative paths of every sample any set uses; None if one is unreadable."""
    used: set[str] = set()
    sets = [
        file
        for file in working.files
        if file.relative_path.lower().endswith(working.daw.set_file_extension)
    ]
    for set_file in sets:
        entry = working.manifest.entries.get(set_file.relative_path)
        if entry is None:
            return None  # held open by the DAW: can't be read now
        summary = read_set_summary_by_content(working.daw, set_file.absolute_path, entry.blob_hash)
        if summary is None:
            return None
        for sample_path in summary.sample_paths:
            relative = project_relative_sample_path(sample_path, working.folder)
            if relative is not None:
                used.add(relative.lower())
    return used


def _why_not_now(repository: ProjectRepository, working: WorkingProject) -> str | None:
    """Only when the folder matches its version: then every file is also kept in the history."""
    head = repository.head_snapshot()
    if head is None:
        return "Save a first snapshot first: then these files are also kept in the history."
    if not working.manifest.compare_to(head.manifest).is_empty:
        return (
            f"Save a snapshot first: the project folder changed since {head.label}, and these "
            "files should also be kept in the history before they go."
        )
    return None
