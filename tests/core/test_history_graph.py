import pytest

from ableton_vcs.core.history_graph import HistoryGraph
from ableton_vcs.errors import SnapshotNotFoundError
from tests.builders.snapshots import make_snapshot


@pytest.fixture
def linear_history() -> HistoryGraph:
    """v1.0 ← v1.1 ← v1.2"""
    return HistoryGraph(
        [
            make_snapshot("a", label="v1.0", minutes_after_start=0),
            make_snapshot("b", parent_id="a", label="v1.1", minutes_after_start=1),
            make_snapshot("c", parent_id="b", label="v1.2", minutes_after_start=2),
        ],
        branch_names={},
    )


@pytest.fixture
def branched_history() -> HistoryGraph:
    """a ← b ← c on main, then b restored and d, e snapshotted on top of it."""
    return HistoryGraph(
        [
            make_snapshot("a", label="v1.0", minutes_after_start=0),
            make_snapshot("b", parent_id="a", label="v1.1", minutes_after_start=1),
            make_snapshot("c", parent_id="b", label="v1.2", minutes_after_start=2),
            make_snapshot("d", parent_id="b", label="v1.1.1", minutes_after_start=3),
            make_snapshot("e", parent_id="d", label="v1.1.2", minutes_after_start=4),
        ],
        branch_names={},
    )


class TestBranches:
    def test_linear_history_is_one_main_branch(self, linear_history: HistoryGraph) -> None:
        [branch] = linear_history.branches
        assert branch.name == "main"
        assert branch.snapshot_ids == ("a", "b", "c")

    def test_second_child_of_a_snapshot_starts_a_new_branch(
        self, branched_history: HistoryGraph
    ) -> None:
        side_branch = branched_history.branch_of("e")
        assert side_branch.branch_id == "d"
        assert side_branch.snapshot_ids == ("d", "e")
        assert side_branch.forked_from_id == "b"
        assert side_branch.name == "branch from v1.1"

    def test_custom_branch_name_overrides_default(self) -> None:
        graph = HistoryGraph(
            [make_snapshot("a"), make_snapshot("b", parent_id="a", minutes_after_start=1)],
            branch_names={"a": "album version"},
        )
        assert graph.branch_of("b").name == "album version"

    def test_tips_are_the_newest_snapshot_of_each_branch(
        self, branched_history: HistoryGraph
    ) -> None:
        assert branched_history.is_tip("c")
        assert branched_history.is_tip("e")
        assert not branched_history.is_tip("b")

    def test_unknown_snapshot_raises(self, linear_history: HistoryGraph) -> None:
        with pytest.raises(SnapshotNotFoundError):
            linear_history.get_snapshot("missing")


class TestLayout:
    def test_rows_are_newest_first(self, linear_history: HistoryGraph) -> None:
        nodes = linear_history.layout()
        assert [node.snapshot_id for node in nodes] == ["c", "b", "a"]
        assert [node.row for node in nodes] == [0, 1, 2]

    def test_linear_history_uses_one_lane(self, linear_history: HistoryGraph) -> None:
        assert {node.lane for node in linear_history.layout()} == {0}

    def test_overlapping_branch_gets_its_own_lane(self, branched_history: HistoryGraph) -> None:
        lanes = {node.snapshot_id: node.lane for node in branched_history.layout()}
        assert lanes == {"a": 0, "b": 0, "c": 0, "d": 1, "e": 1}

    def test_lane_is_reused_once_a_branch_no_longer_overlaps(self) -> None:
        graph = HistoryGraph(
            [
                make_snapshot("a", minutes_after_start=0),
                make_snapshot("b", parent_id="a", minutes_after_start=1),
                make_snapshot("x", parent_id="a", minutes_after_start=2),  # branch 1, ends here
                make_snapshot("c", parent_id="b", minutes_after_start=3),
                make_snapshot("y", parent_id="c", minutes_after_start=4),
                make_snapshot("z", parent_id="c", minutes_after_start=5),  # branch 2
            ],
            branch_names={},
        )
        lanes = {node.snapshot_id: node.lane for node in graph.layout()}
        assert lanes["x"] == 1
        assert lanes["z"] == 1

    def test_a_branch_never_goes_left_of_the_branch_it_forks_from(self) -> None:
        graph = HistoryGraph(
            [
                make_snapshot("a", minutes_after_start=0),
                make_snapshot("b", parent_id="a", minutes_after_start=1),
                make_snapshot("x", parent_id="a", minutes_after_start=2),  # lane 1
                make_snapshot("y", parent_id="x", minutes_after_start=3),
                make_snapshot("p", parent_id="x", minutes_after_start=4),  # from lane 1
                make_snapshot("q", parent_id="x", minutes_after_start=5),  # from lane 1 again
                make_snapshot("c", parent_id="b", minutes_after_start=6),
            ],
            branch_names={},
        )
        lanes = {node.snapshot_id: node.lane for node in graph.layout()}
        assert (lanes["a"], lanes["x"]) == (0, 1)
        assert lanes["p"] > lanes["x"]
        assert lanes["q"] > lanes["x"]
        assert lanes["p"] != lanes["q"]
