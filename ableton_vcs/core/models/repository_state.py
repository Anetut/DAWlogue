"""Mutable-over-time facts about a project's history, stored apart from the immutable snapshots."""

import dataclasses
from collections.abc import Mapping
from dataclasses import dataclass, field
from types import MappingProxyType


@dataclass(frozen=True, slots=True)
class RepositoryState:
    """Head = the snapshot the working project was last saved as or restored from."""

    head_snapshot_id: str | None = None
    branch_names: Mapping[str, str] = field(default_factory=dict)
    export_folder: str | None = None

    def __post_init__(self) -> None:
        object.__setattr__(self, "branch_names", MappingProxyType(dict(self.branch_names)))

    def with_head(self, snapshot_id: str) -> "RepositoryState":
        return dataclasses.replace(self, head_snapshot_id=snapshot_id)

    def with_branch_name(self, branch_id: str, name: str) -> "RepositoryState":
        return dataclasses.replace(self, branch_names={**self.branch_names, branch_id: name})

    def with_export_folder(self, export_folder: str | None) -> "RepositoryState":
        return dataclasses.replace(self, export_folder=export_folder)
