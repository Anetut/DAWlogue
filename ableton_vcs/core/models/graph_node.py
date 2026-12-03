"""Where one snapshot is drawn in the history tree."""

from dataclasses import dataclass


@dataclass(frozen=True, slots=True)
class GraphNode:
    """`row` 0 is the newest snapshot; `lane` is the column of the snapshot's branch."""

    snapshot_id: str
    branch_id: str
    row: int
    lane: int
