"""A line of development in the history tree."""

from dataclasses import dataclass


@dataclass(frozen=True, slots=True)
class Branch:
    """Snapshots that continue one another. `branch_id` is the id of its first snapshot."""

    branch_id: str
    name: str
    snapshot_ids: tuple[str, ...]  # oldest first
    forked_from_id: str | None

    @property
    def tip_id(self) -> str:
        return self.snapshot_ids[-1]
