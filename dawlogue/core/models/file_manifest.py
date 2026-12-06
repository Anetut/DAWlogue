"""Which files a project consisted of at one point in time, and how two such lists differ."""

from collections.abc import Iterator, Mapping
from dataclasses import dataclass, field
from types import MappingProxyType


@dataclass(frozen=True, slots=True)
class FileEntry:
    """One file of a project: its content hash and size."""

    blob_hash: str
    size_bytes: int


@dataclass(frozen=True, slots=True)
class FileChanges:
    """Relative paths that were added, removed or modified between two manifests."""

    added: tuple[str, ...] = ()
    removed: tuple[str, ...] = ()
    modified: tuple[str, ...] = ()

    @property
    def is_empty(self) -> bool:
        return not (self.added or self.removed or self.modified)

    @property
    def total_count(self) -> int:
        return len(self.added) + len(self.removed) + len(self.modified)


@dataclass(frozen=True, slots=True)
class FileManifest:
    """Mapping of project-relative POSIX paths (e.g. "Samples/kick.wav") to file entries."""

    entries: Mapping[str, FileEntry] = field(default_factory=dict)

    def __post_init__(self) -> None:
        # Freeze the mapping so a manifest can never change after creation.
        object.__setattr__(self, "entries", MappingProxyType(dict(self.entries)))

    def __iter__(self) -> Iterator[str]:
        return iter(self.entries)

    def __len__(self) -> int:
        return len(self.entries)

    @property
    def total_size_bytes(self) -> int:
        return sum(entry.size_bytes for entry in self.entries.values())

    def paths_with_suffix(self, suffix: str) -> list[str]:
        return sorted(path for path in self.entries if path.lower().endswith(suffix))

    def compare_to(self, older: "FileManifest") -> FileChanges:
        """Describe what changed going from `older` to this manifest."""
        old_paths, new_paths = set(older.entries), set(self.entries)
        modified = [
            path
            for path in old_paths & new_paths
            if older.entries[path].blob_hash != self.entries[path].blob_hash
        ]
        return FileChanges(
            added=tuple(sorted(new_paths - old_paths)),
            removed=tuple(sorted(old_paths - new_paths)),
            modified=tuple(sorted(modified)),
        )
