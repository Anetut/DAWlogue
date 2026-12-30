from collections.abc import Mapping

from redawnance.core.history_graph import HistoryGraph
from redawnance.core.main_branch import PREVIOUS_MAIN_NAME, plan_main_branch
from redawnance.core.models.repository_state import RepositoryState
from redawnance.core.models.snapshot import Snapshot
from tests.builders.snapshots import make_snapshot

# a ← b ← c on main; d ← e branch from b; f branch from d (a branch of the branch).
SNAPSHOTS = [
    make_snapshot("a", label="v1.0", minutes_after_start=0),
    make_snapshot("b", parent_id="a", label="v1.1", minutes_after_start=1),
    make_snapshot("c", parent_id="b", label="v1.2", minutes_after_start=2),
    make_snapshot("d", parent_id="b", label="v1.1.1", minutes_after_start=3),
    make_snapshot("e", parent_id="d", label="v1.1.2", minutes_after_start=4),
    make_snapshot("f", parent_id="d", label="v1.1.1.1", minutes_after_start=5),
]


def graph_after(
    state: RepositoryState, snapshot_id: str, snapshots: list[Snapshot] = SNAPSHOTS
) -> tuple[HistoryGraph, Mapping[str, str]]:
    """The graph once `snapshot_id`'s branch is made main, and the names it stores."""
    before = HistoryGraph(snapshots, state.branch_names, state.continues_at)
    layout = plan_main_branch(before, state, snapshot_id)
    return HistoryGraph(snapshots, layout.branch_names, layout.continues_at), layout.branch_names


def lines(graph: HistoryGraph) -> dict[str, tuple[str, ...]]:
    return {branch.name: branch.snapshot_ids for branch in graph.branches}


def test_without_choices_the_oldest_child_continues_as_before() -> None:
    graph = HistoryGraph(SNAPSHOTS, branch_names={})
    assert graph.branch_of("c").name == "main"
    assert graph.branch_of("e").snapshot_ids == ("d", "e")


def test_the_chosen_branch_runs_from_the_first_version_in_the_leftmost_lane() -> None:
    graph, _ = graph_after(RepositoryState(branch_names={"d": "chorus idea"}), "e")
    main = graph.branch_of("a")
    assert main.name == "main"
    assert main.snapshot_ids == ("a", "b", "d", "e")
    lane_by_snapshot = {node.snapshot_id: node.lane for node in graph.layout()}
    assert lane_by_snapshot["e"] == 0
    assert lane_by_snapshot["c"] > 0


def test_the_former_main_line_takes_the_chosen_branchs_name() -> None:
    graph, names = graph_after(RepositoryState(branch_names={"d": "chorus idea"}), "e")
    former_main = graph.branch_of("c")
    assert (former_main.name, former_main.snapshot_ids) == ("chorus idea", ("c",))
    assert "d" not in names  # d continues the main line now: it starts no branch


def test_an_unnamed_chosen_branch_leaves_the_former_main_line_called_previous_main() -> None:
    graph, _ = graph_after(RepositoryState(), "e")
    assert graph.branch_of("c").name == PREVIOUS_MAIN_NAME


def test_a_branch_of_a_branch_joins_the_main_line_through_every_fork() -> None:
    state = RepositoryState(branch_names={"d": "chorus idea", "f": "bridge"})
    graph, _ = graph_after(state, "f")
    assert graph.branch_of("a").snapshot_ids == ("a", "b", "d", "f")
    # What continued after each fork becomes a branch: main's rest, and the middle branch's rest.
    assert lines(graph)["bridge"] == ("c",)
    assert lines(graph)["chorus idea"] == ("e",)


def test_making_the_former_main_line_main_again_undoes_it() -> None:
    state = RepositoryState(branch_names={"d": "chorus idea"})
    swapped, swapped_names = graph_after(state, "e")
    layout = plan_main_branch(
        swapped, RepositoryState(branch_names=swapped_names, continues_at={"b": "d"}), "c"
    )
    graph = HistoryGraph(SNAPSHOTS, layout.branch_names, layout.continues_at)
    assert graph.branch_of("a").snapshot_ids == ("a", "b", "c")
    assert graph.branch_of("e").name == "chorus idea"


def test_choosing_the_main_branch_changes_nothing() -> None:
    state = RepositoryState(branch_names={"a": "album version"}, continues_at={})
    layout = plan_main_branch(HistoryGraph(SNAPSHOTS, state.branch_names), state, "c")
    assert dict(layout.branch_names) == {"a": "album version"}
    assert dict(layout.continues_at) == {}


def test_a_choice_whose_child_is_gone_falls_back_to_the_oldest_child() -> None:
    graph = HistoryGraph(SNAPSHOTS, branch_names={}, continues_at={"b": "deleted"})
    assert graph.branch_of("a").snapshot_ids == ("a", "b", "c")


def test_a_new_version_saved_from_a_fork_does_not_take_over_the_main_line() -> None:
    later = make_snapshot("g", parent_id="b", label="v1.1.0", minutes_after_start=6)
    graph, _ = graph_after(RepositoryState(), "e", [*SNAPSHOTS, later])
    assert graph.branch_of("a").snapshot_ids == ("a", "b", "d", "e")
    assert graph.branch_of("g").snapshot_ids == ("g",)
