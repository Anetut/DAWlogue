"""The project folder as it is on disk right now, read once.

Listing and hashing the folder is the expensive part of every question about the working project
(is it modified, what changed, which samples are outside it), so it happens once per question and
everything else is derived from the result.
"""

import functools
from dataclasses import dataclass
from pathlib import Path

from redawnance.core.daw import DawFormat
from redawnance.core.models.file_manifest import FileManifest
from redawnance.core.models.project_summary import ProjectSummary
from redawnance.services.daw.set_summaries import read_set_summary_by_content
from redawnance.services.project.project_repository import ProjectRepository
from redawnance.services.project.project_scanner import ScannedFile, find_main_set


@dataclass(frozen=True)
class WorkingProject:
    folder: Path
    daw: DawFormat
    files: list[ScannedFile]
    manifest: FileManifest  # path → content hash of every file in `files`
    main_set: ScannedFile | None  # the set saved most recently

    @classmethod
    def read(cls, repository: ProjectRepository) -> "WorkingProject":
        files = repository.scan_working_files()
        return cls.from_files(repository, files, repository.working_manifest(files))

    @classmethod
    def from_files(
        cls, repository: ProjectRepository, files: list[ScannedFile], manifest: FileManifest
    ) -> "WorkingProject":
        """For a manifest built elsewhere: creating a snapshot hashes files while storing them."""
        daw = repository.daw
        return cls(repository.project_folder, daw, files, manifest, find_main_set(files, daw))

    @property
    def main_set_path(self) -> str | None:
        return self.main_set.relative_path if self.main_set else None

    @functools.cached_property
    def set_summary(self) -> ProjectSummary | None:
        """The main set's musical facts; read on first use and remembered per file content."""
        if self.main_set is None or self.main_set.relative_path not in self.manifest.entries:
            return None  # no set, or the DAW holds the set open right now
        content_hash = self.manifest.entries[self.main_set.relative_path].blob_hash
        return read_set_summary_by_content(self.daw, self.main_set.absolute_path, content_hash)
