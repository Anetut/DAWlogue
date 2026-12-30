"""Mutable-over-time facts about a project's history, stored apart from the immutable snapshots."""

import dataclasses
from collections.abc import Mapping
from dataclasses import dataclass, field
from types import MappingProxyType


@dataclass(frozen=True, slots=True)
class RepositoryState:
    """Head = the snapshot the working project was last saved as or restored from."""

    head_snapshot_id: str | None = None
    # Which DAW the project is for (core.daw.DawFormat.daw_id). None in histories older than the
    # field: the app then works it out from the folder and records it.
    daw_id: str | None = None
    branch_names: Mapping[str, str] = field(default_factory=dict)
    # Where versions fork, which child carries the line on: fork's id → that child's id. Forks not
    # listed continue with their oldest child. "Make main branch" fills this in.
    continues_at: Mapping[str, str] = field(default_factory=dict)
    # Where this project's mixes are exported, when it has a choice of its own; None: the user's
    # default (core/export_folder_rules.py says how it is kept).
    export_folder: str | None = None
    # A random name this history got once, when first opened: another history put in its place
    # (a copy, a restored backup) has another, even where the file system gives the new folder
    # the old one's identity (Linux reuses a deleted folder's inode). None until then.
    history_id: str | None = None
    # The history's start got to its end: written with "you are here" moving onto the starting
    # point, in the same write, so a start cut short between its starting point's record and this
    # file is told apart from any later move of "you are here" (starting_point.py).
    is_start_finished: bool = False

    def __post_init__(self) -> None:
        object.__setattr__(self, "branch_names", MappingProxyType(dict(self.branch_names)))
        object.__setattr__(self, "continues_at", MappingProxyType(dict(self.continues_at)))

    def with_head(self, snapshot_id: str) -> "RepositoryState":
        return dataclasses.replace(self, head_snapshot_id=snapshot_id)

    def with_export_folder(self, export_folder: str | None) -> "RepositoryState":
        return dataclasses.replace(self, export_folder=export_folder)

    def with_start_finished(self) -> "RepositoryState":
        return dataclasses.replace(self, is_start_finished=True)

    def with_history_id(self, history_id: str) -> "RepositoryState":
        return dataclasses.replace(self, history_id=history_id)

    def with_daw_id(self, daw_id: str) -> "RepositoryState":
        return dataclasses.replace(self, daw_id=daw_id)

    def with_branch_name(self, branch_id: str, name: str) -> "RepositoryState":
        return dataclasses.replace(self, branch_names={**self.branch_names, branch_id: name})

    def with_branch_layout(
        self, continues_at: Mapping[str, str], branch_names: Mapping[str, str]
    ) -> "RepositoryState":
        """Another line made the main one: the forks' choices and the names that moved with it."""
        return dataclasses.replace(self, continues_at=continues_at, branch_names=branch_names)

    def without_snapshot(self, snapshot_id: str) -> "RepositoryState":
        """Forget a deleted version in the forks' choices; the oldest child continues there."""
        continues_at = {
            fork: child
            for fork, child in self.continues_at.items()
            if snapshot_id not in (fork, child)
        }
        return dataclasses.replace(self, continues_at=continues_at)

    def with_branch_name_moved(
        self, old_branch_id: str, new_branch_id: str | None
    ) -> "RepositoryState":
        """The branch now starts at another snapshot (its name goes along), or is gone (None)."""
        names = dict(self.branch_names)
        name = names.pop(old_branch_id, None)
        if name and new_branch_id is not None and new_branch_id not in names:
            names[new_branch_id] = name
        return dataclasses.replace(self, branch_names=names)
