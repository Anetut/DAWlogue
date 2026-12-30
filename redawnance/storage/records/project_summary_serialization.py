"""Convert a ProjectSummary to and from the JSON stored inside each snapshot record.

Keys are required when reading: a missing key means a damaged record, and the caller turns the
KeyError into a HistoryStoreError. The exception: keys added after a record format was in use
("sample", "notes" and "played" on clips, since 0.10.0; "rendered_sample_paths", added with the
DAW interface) are optional, so older records still load.
"""

from typing import Any

from redawnance.core.models.project_summary import (
    AutomationSummary,
    ClipSummary,
    DeviceSummary,
    LocatorSummary,
    MixerSummary,
    ProjectSummary,
    TrackKind,
    TrackSummary,
)

JsonObject = dict[str, Any]


def project_summary_to_json(summary: ProjectSummary) -> JsonObject:
    return {
        "live_version": summary.saved_with,  # the key from before other DAWs: kept as it is
        "tempo_bpm": summary.tempo_bpm,
        "time_signature": summary.time_signature,
        "sample_paths": list(summary.sample_paths),
        "external_sample_paths": list(summary.external_sample_paths),
        "rendered_sample_paths": list(summary.rendered_sample_paths),
        "locators": [
            {"id": locator.locator_id, "name": locator.name, "time": locator.time_beats}
            for locator in summary.locators
        ],
        "tracks": [_track_to_json(track) for track in summary.tracks],
    }


def project_summary_from_json(data: JsonObject) -> ProjectSummary:
    return ProjectSummary(
        saved_with=data["live_version"],
        tempo_bpm=data["tempo_bpm"],
        time_signature=data["time_signature"],
        sample_paths=tuple(data["sample_paths"]),
        external_sample_paths=tuple(data["external_sample_paths"]),
        rendered_sample_paths=tuple(data.get("rendered_sample_paths", ())),
        locators=tuple(
            LocatorSummary(
                locator_id=locator["id"], name=locator["name"], time_beats=locator["time"]
            )
            for locator in data["locators"]
        ),
        tracks=tuple(_track_from_json(track) for track in data["tracks"]),
    )


def _track_to_json(track: TrackSummary) -> JsonObject:
    return {
        "id": track.track_id,
        "name": track.name,
        "kind": track.kind.value,
        "color": track.color,
        "is_active": track.is_active,
        "clip_count": track.clip_count,
        "deactivated_clip_count": track.deactivated_clip_count,
        "devices": [
            {"name": device.name, "is_on": device.is_on, "settings": device.settings_fingerprint}
            for device in track.devices
        ],
        "mixer": {
            "volume": track.mixer.volume,
            "pan": track.mixer.pan,
            "sends": list(track.mixer.sends),
        },
        "arrangement_clips": [_clip_to_json(clip) for clip in track.arrangement_clips],
        "notes": list(track.notes),
        "automations": [
            {"parameter": lane.parameter_name, "breakpoints": lane.breakpoints_fingerprint}
            for lane in track.automations
        ],
    }


def _track_from_json(data: JsonObject) -> TrackSummary:
    mixer = data["mixer"]
    return TrackSummary(
        track_id=data["id"],
        name=data["name"],
        kind=TrackKind(data["kind"]),
        color=data["color"],
        is_active=data["is_active"],
        clip_count=data["clip_count"],
        deactivated_clip_count=data["deactivated_clip_count"],
        devices=tuple(
            DeviceSummary(
                name=device["name"],
                is_on=device["is_on"],
                settings_fingerprint=device["settings"],
            )
            for device in data["devices"]
        ),
        mixer=MixerSummary(volume=mixer["volume"], pan=mixer["pan"], sends=tuple(mixer["sends"])),
        arrangement_clips=tuple(_clip_from_json(clip) for clip in data["arrangement_clips"]),
        notes=tuple(data["notes"]),
        automations=tuple(
            AutomationSummary(
                parameter_name=lane["parameter"], breakpoints_fingerprint=lane["breakpoints"]
            )
            for lane in data["automations"]
        ),
    )


def _clip_to_json(clip: ClipSummary) -> JsonObject:
    return {
        "start": clip.start_beat,
        "end": clip.end_beat,
        "gain": clip.gain,
        "transpose": clip.transpose,
        "warp": clip.warp_fingerprint,
        "sample": clip.sample_path,
        "notes": list(clip.notes),
        "played": clip.played_notes_fingerprint,
    }


def _clip_from_json(data: JsonObject) -> ClipSummary:
    return ClipSummary(
        start_beat=data["start"],
        end_beat=data["end"],
        gain=data["gain"],
        transpose=data["transpose"],
        warp_fingerprint=data["warp"],
        sample_path=data.get("sample"),
        notes=tuple(data.get("notes", ())),
        played_notes_fingerprint=data.get("played"),
    )
