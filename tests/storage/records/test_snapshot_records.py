from datetime import UTC, datetime
from pathlib import Path

from ableton_vcs.core.models.change_summary import ChangeSummary
from ableton_vcs.core.models.file_manifest import FileEntry, FileManifest
from ableton_vcs.core.models.project_summary import (
    AutomationSummary,
    ClipSummary,
    DeviceSummary,
    LocatorSummary,
    MixerSummary,
    ProjectSummary,
    TrackKind,
    TrackSummary,
)
from ableton_vcs.core.models.snapshot import PreviewAttachment, Snapshot
from ableton_vcs.storage.records.snapshot_records import SnapshotRecords


def make_full_snapshot() -> Snapshot:
    """Every field set to a non-default value, so a field the round trip drops fails the test."""
    return Snapshot(
        snapshot_id="20260101T120000-abc",
        label="v1.0",
        note="first ideas",
        created_at=datetime(2026, 1, 1, 12, 0, tzinfo=UTC),
        parent_id=None,
        manifest=FileManifest({"Song.als": FileEntry("abc", 12)}),
        main_set_path="Song.als",
        project_summary=ProjectSummary(
            live_version="Ableton Live 12.1",
            tempo_bpm=120.0,
            time_signature="4/4",
            tracks=(
                TrackSummary(
                    track_id="1",
                    name="Lead",
                    kind=TrackKind.MIDI,
                    devices=(DeviceSummary("Serum", "f00", is_on=False),),
                    clip_count=2,
                    is_active=False,
                    deactivated_clip_count=1,
                    automations=(AutomationSummary("Serum: Cutoff", "0ff"),),
                    color="15",
                    mixer=MixerSummary(volume=0.5, pan=-0.25, sends=(1.0, None)),
                    arrangement_clips=(
                        ClipSummary(8.0, 16.0, gain=0.7, transpose=-1.5, warp_fingerprint="w1"),
                    ),
                    notes=("a1b2c3d4", "a1b2c3d4"),
                ),
            ),
            sample_paths=("Samples/kick.wav", "D:/Downloads/snare.wav"),
            external_sample_paths=("D:/Downloads/snare.wav",),
            locators=(LocatorSummary("2", "Drop", 64.0),),
        ),
        change_summary=ChangeSummary(lines=("First snapshot: 1 track",)),
        preview=PreviewAttachment(blob_hash="def", file_name="mix.wav"),
        is_automatic=False,
    )


def test_snapshot_survives_save_and_load(tmp_path: Path) -> None:
    records = SnapshotRecords(tmp_path / "snapshots")
    snapshot = make_full_snapshot()
    records.save(snapshot)
    assert records.load_all() == [snapshot]


def test_each_snapshot_is_one_json_file_named_by_its_id(tmp_path: Path) -> None:
    records = SnapshotRecords(tmp_path / "snapshots")
    records.save(make_full_snapshot())
    assert [path.name for path in (tmp_path / "snapshots").iterdir()] == [
        "20260101T120000-abc.json"
    ]


def test_missing_folder_means_no_snapshots(tmp_path: Path) -> None:
    assert SnapshotRecords(tmp_path / "snapshots").load_all() == []
