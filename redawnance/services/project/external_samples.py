"""Samples a set uses from outside the project folder: snapshots cannot store them.

They stay wherever they are on disk (a sample library, Downloads, another project), so a restored
or copied version only sounds right while they are still there. Live's File > Collect All and Save
copies them into the project, after which snapshots include them.
"""

import re
from dataclasses import dataclass
from pathlib import Path, PurePath, PurePosixPath, PureWindowsPath

from redawnance.core.models.file_manifest import FileManifest
from redawnance.core.models.project_summary import ProjectSummary
from redawnance.services.project.project_repository import ProjectRepository
from redawnance.services.project.working_project import WorkingProject
from redawnance.storage.blobs.file_hashing import hash_file

# A drive letter (C:/ or C:\) or a network share (\\server\share or //server/share).
_WINDOWS_PATH = re.compile(r"^([A-Za-z]:[\\/]|\\\\|//)")


@dataclass(frozen=True, slots=True)
class ExternalSample:
    path: str
    is_missing: bool  # no longer at that path: the set already plays silence there


def find_external_samples(project_folder: Path, summary: ProjectSummary | None) -> tuple[str, ...]:
    """Samples a copy of the project would miss: outside it and not from the DAW's own library.

    The set file says how each sample is referenced; the folder check also catches a sample inside
    the project that Live happened to reference by its full path.
    """
    if summary is None:
        return ()
    return tuple(
        path
        for path in summary.external_sample_paths
        if not _is_inside_folder(path, str(project_folder))
    )


def list_current_external_samples(repository: ProjectRepository) -> list[ExternalSample]:
    """The external samples of the set in the project folder now, and whether each still exists."""
    working = WorkingProject.read(repository)
    return [
        ExternalSample(path, is_missing=not Path(path).is_file())
        for path in find_external_samples(working.folder, working.set_summary)
    ]


def project_relative_sample_path(sample_path: str, project_folder: Path) -> str | None:
    """ "Samples/Recorded/take.wav" for a sample inside the project, however the set refers to it
    (relatively or by its full path); None for one outside."""
    sample, folder = _pure_path(sample_path), _pure_path(str(project_folder))
    if not sample.is_absolute():
        return sample.as_posix()
    if type(sample) is type(folder) and sample.is_relative_to(folder):
        return sample.relative_to(folder).as_posix()
    return None


def _is_inside_folder(sample_path: str, folder: str) -> bool:
    """Relative paths are inside. Each path is read the way the system that wrote it reads it:
    Live on Windows writes C:/... (case and slash direction do not matter), on macOS /Users/...
    A Windows path is never inside a macOS folder, and the other way round."""
    sample, project_folder = _pure_path(sample_path), _pure_path(folder)
    if not sample.is_absolute():
        return True
    return type(sample) is type(project_folder) and sample.is_relative_to(project_folder)


def _pure_path(path: str) -> PurePath:
    return PureWindowsPath(path) if _WINDOWS_PATH.match(path) else PurePosixPath(path)


def find_collected_samples(
    project_folder: Path,
    older: ProjectSummary | None,
    newer: ProjectSummary | None,
    manifest: FileManifest,
) -> dict[str, str]:
    """Outside samples the set stopped using whose identical copy it now uses inside the project.

    Live's Collect All and Save copies rather than moves, so the original is usually still on
    disk to compare with. Without it there is no proof, and the samples stay "new"/"no longer used".
    """
    if older is None or newer is None:
        return {}
    stopped_using = set(find_external_samples(project_folder, older)) - set(newer.sample_paths)
    started_using = {
        path.replace("\\", "/") for path in set(newer.sample_paths) - set(older.sample_paths)
    }
    project_sample_by_hash = {
        manifest.entries[path].blob_hash: path for path in started_using if path in manifest.entries
    }
    if not stopped_using or not project_sample_by_hash:
        return {}
    collected = {}
    for outside_path in sorted(stopped_using):
        content_hash = _hash_if_present(Path(outside_path))
        if content_hash in project_sample_by_hash:
            collected[outside_path] = project_sample_by_hash.pop(content_hash)
    return collected


def _hash_if_present(path: Path) -> str | None:
    try:
        return hash_file(path).blob_hash
    except OSError:
        return None  # gone, or not readable: no proof it is the same sample
