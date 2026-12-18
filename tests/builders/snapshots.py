"""Build Snapshot objects with sensible defaults, for tests of the history rules."""

from datetime import UTC, datetime, timedelta

from dawlogue.core.models.change_summary import ChangeSummary
from dawlogue.core.models.file_manifest import FileManifest
from dawlogue.core.models.snapshot import Snapshot

BASE_TIME = datetime(2026, 1, 1, 12, 0, tzinfo=UTC)


def make_snapshot(
    snapshot_id: str,
    parent_id: str | None = None,
    label: str | None = None,
    minutes_after_start: int = 0,
) -> Snapshot:
    return Snapshot(
        snapshot_id=snapshot_id,
        label=label or snapshot_id,
        note="",
        created_at=BASE_TIME + timedelta(minutes=minutes_after_start),
        parent_id=parent_id,
        manifest=FileManifest(),
        main_set_path=None,
        project_summary=None,
        change_summary=ChangeSummary(groups=()),
    )
