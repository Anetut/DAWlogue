"""Make another line of versions the main one, without touching any version.

At every fork between the first version and the chosen branch, the child leading to that branch
is chosen to carry the line on (RepositoryState.continues_at). The line then runs straight from the
first version to the branch's newest version, in the leftmost lane; whatever continued there
before becomes a branch of its own, starting at the fork.

Branch names follow their lines: the main line keeps the main branch's name, the former main line
takes the name the chosen branch had (or "previous main" when it had none), and a branch that only
partly joined the main line keeps its name on the part that did not.
"""

from collections.abc import Mapping
from dataclasses import dataclass

from redawnance.core.history_graph import HistoryGraph
from redawnance.core.models.repository_state import RepositoryState
from redawnance.errors import SnapshotNotFoundError

PREVIOUS_MAIN_NAME = "previous main"


@dataclass(frozen=True, slots=True)
class MainBranchLayout:
    continues_at: Mapping[str, str]
    branch_names: Mapping[str, str]


def plan_main_branch(
    graph: HistoryGraph, state: RepositoryState, snapshot_id: str
) -> MainBranchLayout:
    """The forks' choices and branch names that make `snapshot_id`'s branch the main one.

    For the main branch itself nothing changes.
    """
    chosen = graph.branch_of(snapshot_id)
    if _is_main(graph, chosen.branch_id):
        return MainBranchLayout(state.continues_at, state.branch_names)
    continues_at = dict(state.continues_at)
    names = dict(state.branch_names)
    chosen_name = names.pop(chosen.branch_id, None)
    for fork_id, child_id in _forks_on_the_way(graph, chosen.tip_id):
        fork_branch = graph.branch_of(fork_id)
        continuing_id = _child_after(fork_branch.snapshot_ids, fork_id)
        if continuing_id is None or continuing_id == child_id:
            continue
        continues_at[fork_id] = child_id
        # The part that continued here until now becomes a branch, starting at that child.
        names.pop(child_id, None)  # the child now continues a line: it starts no branch
        names.update(_name_for_former_line(graph, state, fork_id, continuing_id, chosen_name))
    return MainBranchLayout(continues_at=continues_at, branch_names=names)


def _forks_on_the_way(graph: HistoryGraph, tip_id: str) -> list[tuple[str, str]]:
    """(parent, child) along the way from the first version to `tip_id`, oldest first."""
    steps: list[tuple[str, str]] = []
    snapshot = graph.get_snapshot(tip_id)
    while snapshot.parent_id is not None and _exists(graph, snapshot.parent_id):
        steps.append((snapshot.parent_id, snapshot.snapshot_id))
        snapshot = graph.get_snapshot(snapshot.parent_id)
    return list(reversed(steps))


def _child_after(branch_snapshot_ids: tuple[str, ...], fork_id: str) -> str | None:
    """The version that followed the fork on its branch, if the branch goes on after it."""
    position = branch_snapshot_ids.index(fork_id)
    return branch_snapshot_ids[position + 1] if position + 1 < len(branch_snapshot_ids) else None


def _name_for_former_line(
    graph: HistoryGraph,
    state: RepositoryState,
    fork_id: str,
    starts_at: str,
    chosen_name: str | None,
) -> dict[str, str]:
    """The name the line that leaves the main line at `fork_id` takes, keyed by where it starts."""
    former_branch = graph.branch_of(fork_id)
    if _is_main(graph, former_branch.branch_id):
        return {starts_at: chosen_name or PREVIOUS_MAIN_NAME}
    own_name = state.branch_names.get(former_branch.branch_id)
    return {starts_at: own_name} if own_name else {}


def _is_main(graph: HistoryGraph, branch_id: str) -> bool:
    """The main branch starts at a first version: one with no parent in the history."""
    parent_id = graph.get_snapshot(branch_id).parent_id
    return parent_id is None or not _exists(graph, parent_id)


def _exists(graph: HistoryGraph, snapshot_id: str) -> bool:
    try:
        graph.get_snapshot(snapshot_id)
    except SnapshotNotFoundError:
        return False
    return True
