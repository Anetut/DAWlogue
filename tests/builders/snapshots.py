"""Build Snapshot objects with sensible defaults, for tests of the history rules."""

from datetime import UTC, datetime, timedelta

from redawnance.core.models.change_summary import ChangeSummary
from redawnance.core.models.file_manifest import FileManifest
from redawnance.core.models.snapshot import Snapshot
from redawnance.core.models.snapshot_kind import SnapshotKind

BASE_TIME = datetime(2026, 1, 1, 12, 0, tzinfo=UTC)


def make_snapshot(
    snapshot_id: str,
    parent_id: str | None = None,
    label: str | None = None,
    minutes_after_start: int = 0,
    kind: SnapshotKind = SnapshotKind.VERSION,
) -> Snapshot:
    """A save gets no label, as in a real history."""
    return Snapshot(
        snapshot_id=snapshot_id,
        label="" if kind is SnapshotKind.SAVE else label or snapshot_id,
        note="",
        created_at=BASE_TIME + timedelta(minutes=minutes_after_start),
        parent_id=parent_id,
        manifest=FileManifest(),
        main_set_path=None,
        project_summary=None,
        change_summary=ChangeSummary(groups=()),
        kind=kind,
    )
