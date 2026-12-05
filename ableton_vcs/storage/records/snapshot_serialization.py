"""Convert snapshots to and from the JSON stored in `.ableton-vcs/snapshots/<id>.json`."""

from datetime import datetime

from ableton_vcs.constants import HISTORY_SCHEMA_VERSION
from ableton_vcs.core.models.change_summary import ChangeSummary
from ableton_vcs.core.models.file_manifest import FileEntry, FileManifest
from ableton_vcs.core.models.snapshot import PreviewAttachment, Snapshot
from ableton_vcs.errors import HistoryStoreError
from ableton_vcs.storage.records.project_summary_serialization import (
    project_summary_from_json,
    project_summary_to_json,
)
from ableton_vcs.storage.records.record_versions import (
    SNAPSHOT_RECORD_UPGRADES,
    JsonObject,
    upgrade_to_current,
)


def snapshot_to_json(snapshot: Snapshot) -> JsonObject:
    return {
        "schema_version": HISTORY_SCHEMA_VERSION,
        "id": snapshot.snapshot_id,
        "label": snapshot.label,
        "note": snapshot.note,
        "created_at": snapshot.created_at.isoformat(),
        "parent_id": snapshot.parent_id,
        "is_automatic": snapshot.is_automatic,
        "main_set_path": snapshot.main_set_path,
        "change_summary": list(snapshot.change_summary.lines),
        "preview": _preview_to_json(snapshot.preview),
        "project_summary": (
            project_summary_to_json(snapshot.project_summary)
            if snapshot.project_summary is not None
            else None
        ),
        "manifest": {
            path: {"hash": entry.blob_hash, "size": entry.size_bytes}
            for path, entry in snapshot.manifest.entries.items()
        },
    }


def snapshot_from_json(record: JsonObject) -> Snapshot:
    """Raises HistoryFromNewerAppError for a newer format, HistoryStoreError if damaged."""
    if not isinstance(record, dict):
        raise HistoryStoreError("A snapshot record is damaged: not a JSON object")
    data = upgrade_to_current(record, SNAPSHOT_RECORD_UPGRADES)
    try:
        return Snapshot(
            snapshot_id=data["id"],
            label=data["label"],
            note=data["note"],
            created_at=datetime.fromisoformat(data["created_at"]),
            parent_id=data["parent_id"],
            is_automatic=data["is_automatic"],
            main_set_path=data["main_set_path"],
            change_summary=ChangeSummary(lines=tuple(data["change_summary"])),
            preview=_preview_from_json(data["preview"]),
            project_summary=(
                project_summary_from_json(data["project_summary"])
                if data["project_summary"] is not None
                else None
            ),
            manifest=FileManifest(
                {
                    path: FileEntry(blob_hash=entry["hash"], size_bytes=entry["size"])
                    for path, entry in data["manifest"].items()
                }
            ),
        )
    except (KeyError, TypeError, ValueError) as error:
        raise HistoryStoreError(f"A snapshot record is damaged: {error!r}") from error


def _preview_to_json(preview: PreviewAttachment | None) -> JsonObject | None:
    if preview is None:
        return None
    return {"blob_hash": preview.blob_hash, "file_name": preview.file_name}


def _preview_from_json(data: JsonObject | None) -> PreviewAttachment | None:
    if data is None:
        return None
    return PreviewAttachment(blob_hash=data["blob_hash"], file_name=data["file_name"])
