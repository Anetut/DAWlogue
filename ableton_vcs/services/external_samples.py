"""Samples a set uses from outside the project folder: snapshots cannot store them.

They stay wherever they are on disk (a sample library, Downloads, another project), so a restored
or copied version only sounds right while they are still there. Live's File > Collect All and Save
copies them into the project, after which snapshots include them.
"""

from dataclasses import dataclass
from pathlib import Path, PureWindowsPath

from ableton_vcs.core.models.file_manifest import FileManifest
from ableton_vcs.core.models.project_summary import ProjectSummary
from ableton_vcs.services.project.project_repository import ProjectRepository
from ableton_vcs.services.project.project_scanner import find_main_set
from ableton_vcs.services.set_summaries import read_set_summary_by_content
from ableton_vcs.storage.blobs.file_hashing import hash_file


@dataclass(frozen=True, slots=True)
class ExternalSample:
    path: str
    is_missing: bool  # no longer at that path: the set already plays silence there


def find_external_samples(project_folder: Path, summary: ProjectSummary | None) -> tuple[str, ...]:
    """Samples a copy of the project would miss: outside it and not from Ableton's own library.

    The .als says how each sample is referenced; the folder check also catches a sample inside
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
    summary = read_current_set_summary(repository)
    return [
        ExternalSample(path, is_missing=not Path(path).is_file())
        for path in find_external_samples(repository.project_folder, summary)
    ]


def read_current_set_summary(repository: ProjectRepository) -> ProjectSummary | None:
    """The newest set in the project folder, read once per content (see set_summaries.py)."""
    scanned_files = repository.scan_working_files()
    main_set = find_main_set(scanned_files)
    if main_set is None:
        return None
    manifest = repository.working_manifest(scanned_files)
    return read_set_summary_by_content(
        main_set.absolute_path, manifest.entries[main_set.relative_path].blob_hash
    )


def _is_inside_folder(sample_path: str, folder: str) -> bool:
    r"""Windows-style containment check (case-insensitive, / or \); relative paths are inside."""
    sample = PureWindowsPath(sample_path)
    return not sample.is_absolute() or sample.is_relative_to(PureWindowsPath(folder))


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
