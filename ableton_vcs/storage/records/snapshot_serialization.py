"""Convert snapshots to and from the JSON stored in `.ableton-vcs/snapshots/<id>.json`."""

from datetime import datetime
from typing import Any

from ableton_vcs.constants import HISTORY_SCHEMA_VERSION
from ableton_vcs.core.models.change_summary import ChangeSummary
from ableton_vcs.core.models.file_manifest import FileEntry, FileManifest
from ableton_vcs.core.models.project_summary import (
    AutomationSummary,
    DeviceSummary,
    ProjectSummary,
    TrackKind,
    TrackSummary,
)
from ableton_vcs.core.models.snapshot import PreviewAttachment, Snapshot
from ableton_vcs.errors import HistoryStoreError

JsonObject = dict[str, Any]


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
        "project_summary": _project_summary_to_json(snapshot.project_summary),
        "manifest": {
            path: {"hash": entry.blob_hash, "size": entry.size_bytes}
            for path, entry in snapshot.manifest.entries.items()
        },
    }


def snapshot_from_json(data: JsonObject) -> Snapshot:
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
            project_summary=_project_summary_from_json(data["project_summary"]),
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


def _project_summary_to_json(summary: ProjectSummary | None) -> JsonObject | None:
    if summary is None:
        return None
    return {
        "live_version": summary.live_version,
        "tempo_bpm": summary.tempo_bpm,
        "time_signature": summary.time_signature,
        "sample_paths": list(summary.sample_paths),
        "external_sample_paths": list(summary.external_sample_paths),
        "tracks": [
            {
                "id": track.track_id,
                "name": track.name,
                "kind": track.kind.value,
                "is_active": track.is_active,
                "clip_count": track.clip_count,
                "deactivated_clip_count": track.deactivated_clip_count,
                "devices": [
                    {
                        "name": device.name,
                        "is_on": device.is_on,
                        "plugin_state": device.plugin_state_fingerprint,
                    }
                    for device in track.devices
                ],
                "automations": [
                    {"parameter": lane.parameter_name, "breakpoints": lane.breakpoints_fingerprint}
                    for lane in track.automations
                ],
            }
            for track in summary.tracks
        ],
    }


def _project_summary_from_json(data: JsonObject | None) -> ProjectSummary | None:
    if data is None:
        return None
    return ProjectSummary(
        live_version=data["live_version"],
        tempo_bpm=data["tempo_bpm"],
        time_signature=data["time_signature"],
        sample_paths=tuple(data["sample_paths"]),
        external_sample_paths=tuple(data["external_sample_paths"]),
        tracks=tuple(
            TrackSummary(
                track_id=track["id"],
                name=track["name"],
                kind=TrackKind(track["kind"]),
                is_active=track["is_active"],
                clip_count=track["clip_count"],
                deactivated_clip_count=track["deactivated_clip_count"],
                devices=tuple(
                    DeviceSummary(
                        name=device["name"],
                        is_on=device["is_on"],
                        plugin_state_fingerprint=device["plugin_state"],
                    )
                    for device in track["devices"]
                ),
                automations=tuple(
                    AutomationSummary(
                        parameter_name=lane["parameter"],
                        breakpoints_fingerprint=lane["breakpoints"],
                    )
                    for lane in track["automations"]
                ),
            )
            for track in data["tracks"]
        ),
    )
