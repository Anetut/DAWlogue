"""Tidy up saves: thin out old saves, keeping fewer the older they get.

Every save from the last day stays. Older ones are kept one per period, the newest of it: one per
hour for a week, one per day for a month, then one per week. Periods are counted per run of saves
(the saves on one branch after the same version), so each run keeps its own.
Always kept: the save the project is on, a save that ends a branch (nothing came after it, so it
is that branch's latest state), and saves with a note or an audio preview. Versions, automatic
versions and the starting point are never touched; only saves are thinned.

Nothing here deletes: the plan lists the saves, and deleting them is an ordinary delete of several
snapshots (delete_service.delete_selection), confirmed by the user.
"""

from dataclasses import dataclass
from datetime import UTC, datetime, timedelta

from redawnance.core.history_graph import HistoryGraph
from redawnance.core.models.snapshot import Snapshot
from redawnance.services.delete_service import plan_deleting_selection
from redawnance.services.project.project_repository import ProjectRepository

ALL_KEPT_FOR = timedelta(days=1)
ONE_PER_HOUR_FOR = timedelta(days=7)
ONE_PER_DAY_FOR = timedelta(days=30)


@dataclass(frozen=True, slots=True)
class ThinningPlan:
    to_delete: tuple[Snapshot, ...]  # newest first
    save_count: int  # every save in the history, these included
    freed_bytes: int


def plan_thinning(repository: ProjectRepository) -> ThinningPlan:
    graph = repository.history_graph()
    head_id = repository.state.head_snapshot_id
    now = repository.now()
    saves = [snapshot for snapshot in graph.snapshots_newest_first if snapshot.is_save]
    kept_periods: set[tuple[str, str, str]] = set()
    to_delete: list[Snapshot] = []
    for save in saves:  # newest first: the first save seen in a period is the one it keeps
        if save.snapshot_id == head_id or _is_marked(save) or graph.is_tip(save.snapshot_id):
            continue
        period = _period_of(save.created_at, now)
        if period is None:
            continue
        key = (*_run_of(graph, save), period)
        if key in kept_periods:
            to_delete.append(save)
        else:
            kept_periods.add(key)
    ids = [save.snapshot_id for save in to_delete]
    freed_bytes = plan_deleting_selection(repository, ids).freed_bytes if ids else 0
    return ThinningPlan(tuple(to_delete), len(saves), freed_bytes)


def _is_marked(save: Snapshot) -> bool:
    """The user gave it a note or a mix: it mattered to them."""
    return bool(save.note.strip()) or save.preview is not None


def _period_of(created_at: datetime, now: datetime) -> str | None:
    """Which period a save is kept per; None while every save of its age is kept. In UTC, so a
    period does not move with the computer's time zone."""
    age = now - created_at
    created_at = created_at.astimezone(UTC)
    if age <= ALL_KEPT_FOR:
        return None
    if age <= ONE_PER_HOUR_FOR:
        return created_at.strftime("hour %Y-%m-%d %H")
    if age <= ONE_PER_DAY_FOR:
        return created_at.strftime("day %Y-%m-%d")
    year, week, _ = created_at.isocalendar()
    return f"week {year}-{week:02d}"


def _run_of(graph: HistoryGraph, save: Snapshot) -> tuple[str, str]:
    """The branch it is on and the version it came after."""
    after = graph.nearest_version(save.parent_id)
    return graph.branch_of(save.snapshot_id).branch_id, after.snapshot_id if after else ""
