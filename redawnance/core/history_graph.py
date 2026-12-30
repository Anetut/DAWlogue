"""The snapshot tree: parent/child links, automatic branches and the lane layout for drawing.

Branching rule: a snapshot continues its parent's branch if it is the child chosen to continue it
(RepositoryState.continues_at, set by "Make main branch"), or else the parent's first child. Any
other child of the same parent starts a new branch (that's what restoring an old version and
snapshotting again produces). A branch's id is the id of its first snapshot. The branch holding the
very first snapshot is the main one and takes the leftmost lane.

Saves (SnapshotKind.SAVE) are snapshots like any other here: they branch and continue the same way.
They have no label, so naming and comparing look past them to the nearest version.
"""

from collections.abc import Iterable, Mapping

from redawnance.core.models.branch import Branch
from redawnance.core.models.graph_node import GraphNode
from redawnance.core.models.snapshot import Snapshot
from redawnance.core.models.snapshot_kind import SnapshotKind
from redawnance.errors import SnapshotNotFoundError
from redawnance.texts import texts


class HistoryGraph:
    """Read-only view over all snapshots of a project."""

    def __init__(
        self,
        snapshots: Iterable[Snapshot],
        branch_names: Mapping[str, str],
        continues_at: Mapping[str, str] | None = None,
    ) -> None:
        self._snapshots_oldest_first = sorted(
            snapshots, key=lambda snapshot: (snapshot.created_at, snapshot.snapshot_id)
        )
        self._snapshots_by_id = {s.snapshot_id: s for s in self._snapshots_oldest_first}
        self._continuing_child_by_parent = self._choose_continuing_children(continues_at or {})
        self._branch_id_by_snapshot_id = self._assign_branches()
        self._branches = self._build_branches(branch_names)

    @property
    def snapshots_newest_first(self) -> list[Snapshot]:
        return list(reversed(self._snapshots_oldest_first))

    @property
    def branches(self) -> list[Branch]:
        return list(self._branches.values())

    @property
    def is_empty(self) -> bool:
        return not self._snapshots_oldest_first

    def get_snapshot(self, snapshot_id: str) -> Snapshot:
        try:
            return self._snapshots_by_id[snapshot_id]
        except KeyError:
            raise SnapshotNotFoundError(texts().history.snapshot_not_found(snapshot_id)) from None

    def branch_of(self, snapshot_id: str) -> Branch:
        self.get_snapshot(snapshot_id)
        return self._branches[self._branch_id_by_snapshot_id[snapshot_id]]

    def is_tip(self, snapshot_id: str) -> bool:
        return self.branch_of(snapshot_id).tip_id == snapshot_id

    def all_labels(self) -> list[str]:
        """The versions' labels; saves have none."""
        return [snapshot.label for snapshot in self._snapshots_oldest_first if not snapshot.is_save]

    def nearest_version(self, snapshot_id: str | None) -> Snapshot | None:
        """The snapshot itself if it is a version, else the version its line came from (None
        when only saves come before it)."""
        snapshot = self._snapshots_by_id.get(snapshot_id) if snapshot_id else None
        while snapshot is not None and snapshot.is_save:
            parent_id = snapshot.parent_id
            snapshot = self._snapshots_by_id.get(parent_id) if parent_id else None
        return snapshot

    def compared_to(self, kind: SnapshotKind, parent_id: str | None) -> Snapshot | None:
        """What a snapshot of `kind` on top of `parent_id` describes its changes against: a save
        against its parent, any other against the version before it, so saves in between don't
        split what changed in it."""
        if kind is SnapshotKind.SAVE:
            return self._snapshots_by_id.get(parent_id) if parent_id else None
        return self.nearest_version(parent_id)

    def layout(self) -> list[GraphNode]:
        """Place every snapshot on a row (newest first) and a lane (branch column)."""
        row_by_id = {s.snapshot_id: row for row, s in enumerate(self.snapshots_newest_first)}
        lane_by_branch_id = self._assign_lanes(row_by_id)
        return [
            GraphNode(
                snapshot_id=snapshot.snapshot_id,
                branch_id=self._branch_id_by_snapshot_id[snapshot.snapshot_id],
                row=row_by_id[snapshot.snapshot_id],
                lane=lane_by_branch_id[self._branch_id_by_snapshot_id[snapshot.snapshot_id]],
            )
            for snapshot in self.snapshots_newest_first
        ]

    def children_of(self, snapshot_id: str) -> list[Snapshot]:
        """Oldest first."""
        return [s for s in self._snapshots_oldest_first if s.parent_id == snapshot_id]

    def _choose_continuing_children(self, continues_at: Mapping[str, str]) -> dict[str, str]:
        """Parent id → the child that continues its line: the chosen one if it is still a child
        (a deleted version leaves its choice behind), else the oldest."""
        continuing: dict[str, str] = {}
        for snapshot in self._snapshots_oldest_first:
            parent_id = snapshot.parent_id
            if parent_id is None or parent_id not in self._snapshots_by_id:
                continue
            if continues_at.get(parent_id) == snapshot.snapshot_id:
                continuing[parent_id] = snapshot.snapshot_id
            else:
                continuing.setdefault(parent_id, snapshot.snapshot_id)
        return continuing

    def _assign_branches(self) -> dict[str, str]:
        branch_id_by_snapshot_id: dict[str, str] = {}
        for snapshot in self._snapshots_oldest_first:
            parent_id = snapshot.parent_id
            continues_parent_branch = (
                parent_id in branch_id_by_snapshot_id
                and self._continuing_child_by_parent.get(parent_id) == snapshot.snapshot_id
            )
            if continues_parent_branch and parent_id is not None:
                branch_id_by_snapshot_id[snapshot.snapshot_id] = branch_id_by_snapshot_id[parent_id]
            else:
                branch_id_by_snapshot_id[snapshot.snapshot_id] = snapshot.snapshot_id
        return branch_id_by_snapshot_id

    def _build_branches(self, branch_names: Mapping[str, str]) -> dict[str, Branch]:
        snapshot_ids_by_branch: dict[str, list[str]] = {}
        for snapshot in self._snapshots_oldest_first:
            branch_id = self._branch_id_by_snapshot_id[snapshot.snapshot_id]
            snapshot_ids_by_branch.setdefault(branch_id, []).append(snapshot.snapshot_id)
        return {
            branch_id: Branch(
                branch_id=branch_id,
                name=branch_names.get(branch_id) or self._default_branch_name(branch_id),
                snapshot_ids=tuple(snapshot_ids),
                forked_from_id=self._snapshots_by_id[branch_id].parent_id,
            )
            for branch_id, snapshot_ids in snapshot_ids_by_branch.items()
        }

    def _default_branch_name(self, branch_id: str) -> str:
        parent_id = self._snapshots_by_id[branch_id].parent_id
        if parent_id is None or parent_id not in self._snapshots_by_id:
            return texts().history.main_branch_name
        version = self.nearest_version(parent_id)
        history = texts().history
        return history.branch_from(version.name_in_text) if version else history.branch_from_a_save

    def _assign_lanes(self, row_by_id: Mapping[str, int]) -> dict[str, int]:
        """Greedy interval packing: a branch occupies its lane from its fork point to its tip.

        A branch always goes right of the branch it forks from, so the tree only fans out rightward.
        """
        occupied_rows_by_lane: list[list[tuple[int, int]]] = []
        lane_by_branch_id: dict[str, int] = {}
        for branch in self._branches.values():  # creation order: main gets lane 0
            start_id = branch.forked_from_id or branch.branch_id
            if start_id not in row_by_id:
                start_id = branch.branch_id
            span = (row_by_id[branch.tip_id], row_by_id[start_id])
            parent_branch_id = self._branch_id_by_snapshot_id.get(branch.forked_from_id or "")
            first_allowed_lane = (
                lane_by_branch_id[parent_branch_id] + 1 if parent_branch_id is not None else 0
            )
            lane = _first_lane_without_overlap(occupied_rows_by_lane, span, first_allowed_lane)
            if lane == len(occupied_rows_by_lane):
                occupied_rows_by_lane.append([])
            occupied_rows_by_lane[lane].append(span)
            lane_by_branch_id[branch.branch_id] = lane
        return lane_by_branch_id


def _first_lane_without_overlap(
    occupied_rows_by_lane: list[list[tuple[int, int]]], span: tuple[int, int], first_lane: int
) -> int:
    """New lanes are added as needed, so the result may be past the last existing lane."""
    top, bottom = span
    while len(occupied_rows_by_lane) < first_lane:
        occupied_rows_by_lane.append([])
    for lane in range(first_lane, len(occupied_rows_by_lane)):
        occupied_spans = occupied_rows_by_lane[lane]
        if all(bottom < used_top or top > used_bottom for used_top, used_bottom in occupied_spans):
            return lane
    return len(occupied_rows_by_lane)
