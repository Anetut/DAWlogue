"""Convert snapshots to and from the JSON stored in `.redawnance/snapshots/<id>.json`.

The change summary is a list of groups: {"kind": "track", "title": "Bass", "lines": [...]}.
Records made before groups existed have plain lines there; they are read as one untitled group,
so those versions still show what changed.

Paths, blob hashes and ids are checked as they are read (core/history_record_rules.py): a record
that names a file outside the project, or something other than a blob, counts as damaged.
"""

from redawnance.constants import HISTORY_SCHEMA_VERSION
from redawnance.core.history_record_rules import (
    is_blob_hash,
    is_plain_file_name,
    is_project_file_path,
)
from redawnance.core.models.change_summary import ChangeGroup, ChangeGroupKind, ChangeSummary
from redawnance.core.models.file_manifest import FileEntry, FileManifest
from redawnance.core.models.snapshot import PreviewAttachment, Snapshot, SnapshotContent
from redawnance.core.models.snapshot_kind import SnapshotKind
from redawnance.errors import HistoryStoreError
from redawnance.storage.records.project_summary_serialization import (
    project_summary_from_json,
    project_summary_to_json,
)
from redawnance.storage.records.record_values import (
    moment,
    optional_text,
    size,
    text,
    text_list,
)
from redawnance.storage.records.record_versions import (
    SNAPSHOT_RECORD_UPGRADES,
    JsonObject,
    upgrade_to_current,
)
from redawnance.texts import texts


def snapshot_to_json(snapshot: Snapshot) -> JsonObject:
    return {
        "schema_version": HISTORY_SCHEMA_VERSION,
        "id": snapshot.snapshot_id,
        "label": snapshot.label,
        "note": snapshot.note,
        "created_at": snapshot.created_at.isoformat(),
        "parent_id": snapshot.parent_id,
        "kind": snapshot.kind.value,
        "preview": _preview_to_json(snapshot.preview),
        "updated_at": snapshot.updated_at.isoformat() if snapshot.updated_at else None,
        "previous_content": (
            _content_to_json(snapshot.previous_content) if snapshot.previous_content else None
        ),
        "imported_from": snapshot.imported_from,
        **_content_to_json(_content_of(snapshot)),
    }


def snapshot_from_json(record: JsonObject) -> Snapshot:
    """Raises HistoryFromNewerAppError for a newer format, HistoryStoreError if damaged.

    "updated_at", "previous_content", "pending_files" and "imported_from" came later than the
    other keys, so they are optional.
    """
    if not isinstance(record, dict):
        raise HistoryStoreError(texts().history_format.snapshot_record_not_an_object)
    data = upgrade_to_current(record, SNAPSHOT_RECORD_UPGRADES)
    try:
        content = _content_from_json(data)
        updated_at = data.get("updated_at")
        previous = data.get("previous_content")
        return Snapshot(
            snapshot_id=_checked_name(data["id"]),
            label=text(data["label"]),
            note=text(data["note"]),
            created_at=moment(data["created_at"]),
            parent_id=_checked_name(data["parent_id"]) if data["parent_id"] is not None else None,
            kind=SnapshotKind(data["kind"]),
            main_set_path=content.main_set_path,
            change_summary=content.change_summary,
            preview=_preview_from_json(data["preview"]),
            project_summary=content.project_summary,
            manifest=content.manifest,
            updated_at=moment(updated_at) if updated_at else None,
            previous_content=_content_from_json(previous) if previous else None,
            imported_from=optional_text(data.get("imported_from")),
        )
    # What a value of the wrong kind raises on the way (a list where an object belongs: .items()).
    except (KeyError, TypeError, ValueError, AttributeError) as error:
        raise HistoryStoreError(texts().history_format.snapshot_record_damaged(error)) from error


def _content_of(snapshot: Snapshot) -> SnapshotContent:
    return SnapshotContent(
        snapshot.manifest, snapshot.main_set_path, snapshot.project_summary, snapshot.change_summary
    )


def _content_to_json(content: SnapshotContent) -> JsonObject:
    return {
        "main_set_path": content.main_set_path,
        "change_summary": _change_summary_to_json(content.change_summary),
        "project_summary": (
            project_summary_to_json(content.project_summary)
            if content.project_summary is not None
            else None
        ),
        "manifest": {
            path: {"hash": entry.blob_hash, "size": entry.size_bytes}
            for path, entry in content.manifest.entries.items()
        },
        "pending_files": dict(content.manifest.pending),
    }


def _content_from_json(data: JsonObject) -> SnapshotContent:
    return SnapshotContent(
        manifest=FileManifest(
            {
                _checked_path(path): FileEntry(_checked_hash(entry["hash"]), size(entry["size"]))
                for path, entry in data["manifest"].items()
            },
            pending={
                _checked_path(path): size(pending_size)
                for path, pending_size in data.get("pending_files", {}).items()
            },
        ),
        main_set_path=(
            _checked_path(data["main_set_path"]) if data["main_set_path"] is not None else None
        ),
        project_summary=(
            project_summary_from_json(data["project_summary"])
            if data["project_summary"] is not None
            else None
        ),
        change_summary=_change_summary_from_json(data["change_summary"]),
    )


def _change_summary_to_json(summary: ChangeSummary) -> list[JsonObject]:
    return [
        {"kind": group.kind.value, "title": group.title, "lines": list(group.lines)}
        for group in summary.groups
    ]


def _change_summary_from_json(data: list[JsonObject | str]) -> ChangeSummary:
    plain_lines = tuple(item for item in data if isinstance(item, str))
    groups = [
        ChangeGroup(ChangeGroupKind(item["kind"]), text(item["title"]), text_list(item["lines"]))
        for item in data
        if not isinstance(item, str)
    ]
    if plain_lines:
        groups.insert(0, ChangeGroup(ChangeGroupKind.GENERAL, "", plain_lines))
    return ChangeSummary(groups=tuple(groups))


def _preview_to_json(preview: PreviewAttachment | None) -> JsonObject | None:
    if preview is None:
        return None
    return {"blob_hash": preview.blob_hash, "file_name": preview.file_name}


def _preview_from_json(data: JsonObject | None) -> PreviewAttachment | None:
    if data is None:
        return None
    return PreviewAttachment(
        blob_hash=_checked_hash(data["blob_hash"]), file_name=_checked_name(data["file_name"])
    )


def _checked_path(path: object) -> str:
    if not isinstance(path, str) or not is_project_file_path(path):
        raise ValueError(f"not a path inside the project: {path!r}")
    return path


def _checked_hash(blob_hash: object) -> str:
    if not isinstance(blob_hash, str) or not is_blob_hash(blob_hash):
        raise ValueError(f"not a blob hash: {blob_hash!r}")
    return blob_hash


def _checked_name(name: object) -> str:
    if not isinstance(name, str) or not is_plain_file_name(name):
        raise ValueError(f"not a plain file name: {name!r}")
    return name
