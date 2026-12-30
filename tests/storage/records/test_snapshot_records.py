import json
from dataclasses import replace
from datetime import UTC, datetime
from pathlib import Path

import pytest

from redawnance.core.models.change_summary import ChangeGroup, ChangeGroupKind, ChangeSummary
from redawnance.core.models.file_manifest import FileEntry, FileManifest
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
from redawnance.core.models.snapshot import PreviewAttachment, Snapshot, SnapshotContent
from redawnance.core.models.snapshot_kind import SnapshotKind
from redawnance.errors import HistoryFromNewerAppError
from redawnance.storage.records.project_summary_serialization import (
    project_summary_from_json,
    project_summary_to_json,
)
from redawnance.storage.records.snapshot_records import SnapshotRecords
from redawnance.storage.records.snapshot_serialization import snapshot_from_json, snapshot_to_json
from tests.builders.files import fake_blob_hash, write_file


def make_full_snapshot() -> Snapshot:
    """Every field set to a non-default value, so a field the round trip drops fails the test."""
    return Snapshot(
        snapshot_id="20260101T120000-abc",
        label="v1.0",
        note="first ideas",
        created_at=datetime(2026, 1, 1, 12, 0, tzinfo=UTC),
        parent_id=None,
        manifest=FileManifest({"Song.als": FileEntry(fake_blob_hash("abc"), 12)}),
        main_set_path="Song.als",
        project_summary=ProjectSummary(
            saved_with="Ableton Live 12.1",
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
                        ClipSummary(
                            8.0,
                            16.0,
                            gain=0.7,
                            transpose=-1.5,
                            warp_fingerprint="w1",
                            sample_path="Samples/a.wav",
                            notes=("n1",),
                            played_notes_fingerprint="p1",
                        ),
                    ),
                    notes=("a1b2c3d4", "a1b2c3d4"),
                ),
            ),
            sample_paths=("Samples/kick.wav", "D:/Downloads/snare.wav"),
            external_sample_paths=("D:/Downloads/snare.wav",),
            locators=(LocatorSummary("2", "Drop", 64.0),),
            rendered_sample_paths=("Samples/Processed/Consolidate/Lead [2026-01-01].wav",),
        ),
        change_summary=ChangeSummary(
            groups=(
                ChangeGroup(ChangeGroupKind.SONG, "Song", ("Tempo 120 → 124 BPM",)),
                ChangeGroup(
                    ChangeGroupKind.TRACK, "Bass", ("Added EQ Eight", "Volume 0.0 → -3.0 dB")
                ),
            )
        ),
        preview=PreviewAttachment(blob_hash=fake_blob_hash("def"), file_name="mix.wav"),
        kind=SnapshotKind.VERSION,
    )


def test_snapshot_survives_save_and_load(tmp_path: Path) -> None:
    records = SnapshotRecords(tmp_path / "snapshots")
    snapshot = make_full_snapshot()
    records.save(snapshot)
    assert records.load_all().snapshots == [snapshot]


def test_each_snapshot_is_one_json_file_named_by_its_id(tmp_path: Path) -> None:
    records = SnapshotRecords(tmp_path / "snapshots")
    records.save(make_full_snapshot())
    assert [path.name for path in (tmp_path / "snapshots").iterdir()] == [
        "20260101T120000-abc.json"
    ]


def test_missing_folder_means_no_snapshots(tmp_path: Path) -> None:
    assert SnapshotRecords(tmp_path / "snapshots").load_all().snapshots == []


def test_what_saved_the_set_keeps_its_key_from_before_other_daws() -> None:
    summary = make_full_snapshot().project_summary
    assert summary is not None
    data = project_summary_to_json(summary)
    assert data["live_version"] == "Ableton Live 12.1"  # histories written by 0.31.1 and older
    assert project_summary_from_json(data).saved_with == "Ableton Live 12.1"


def test_clips_recorded_before_0_10_0_load_without_sample_and_notes() -> None:
    summary = make_full_snapshot().project_summary
    assert summary is not None
    data = project_summary_to_json(summary)
    for clip in data["tracks"][0]["arrangement_clips"]:
        del clip["sample"], clip["notes"], clip["played"]
    [clip] = project_summary_from_json(data).tracks[0].arrangement_clips
    assert (clip.sample_path, clip.notes, clip.played_notes_fingerprint) == (None, (), None)


def test_a_damaged_record_is_skipped_and_reported(tmp_path: Path) -> None:
    records = SnapshotRecords(tmp_path / "snapshots")
    snapshot = make_full_snapshot()
    records.save(snapshot)
    damaged = write_file(tmp_path / "snapshots" / "20260102T000000-bad.json", '{"id": "x"')
    loaded = records.load_all()
    assert loaded.snapshots == [snapshot]
    assert loaded.unreadable_file_names == ["20260102T000000-bad.json"]
    assert damaged.read_text(encoding="utf-8") == '{"id": "x"'  # left untouched


@pytest.mark.parametrize(
    ("key", "value"),
    [
        pytest.param("manifest", {"../outside.txt": {"hash": fake_blob_hash("x"), "size": 1}}),
        pytest.param("manifest", {"Song.als": {"hash": "../../secret", "size": 1}}, id="hash"),
        pytest.param("pending_files", {"/Windows/evil.dll": 1}, id="pending"),
        pytest.param("main_set_path", "../Other/Song.als", id="main set"),
        pytest.param("id", "../state", id="id"),
        pytest.param("parent_id", "../../x", id="parent"),
        pytest.param("preview", {"blob_hash": "..", "file_name": "mix.wav"}, id="preview"),
    ],
)
def test_a_record_naming_something_outside_the_project_is_skipped_as_damaged(
    tmp_path: Path, key: str, value: object
) -> None:
    assert_skipped_as_damaged(tmp_path, {**snapshot_to_json(make_full_snapshot()), key: value})


def assert_skipped_as_damaged(tmp_path: Path, record: object) -> None:
    """Written where a record of make_full_snapshot belongs, so only what's in it can be wrong."""
    file_name = f"{make_full_snapshot().snapshot_id}.json"
    write_file(tmp_path / "snapshots" / file_name, json.dumps(record))
    loaded = SnapshotRecords(tmp_path / "snapshots").load_all()  # never raises: the rest opens
    assert loaded.snapshots == []
    assert loaded.unreadable_file_names == [file_name]


def full_record_with(**changes: object) -> dict[str, object]:
    return {**snapshot_to_json(make_full_snapshot()), **changes}


@pytest.mark.parametrize(
    "record",
    [
        pytest.param(full_record_with(manifest=[]), id="a list for the files"),
        pytest.param(full_record_with(manifest={"Song.als": []}), id="a list for a file"),
        pytest.param(full_record_with(pending_files=["Song.als"]), id="a list for pending files"),
        pytest.param(full_record_with(label=5), id="a number for the name"),
        pytest.param(full_record_with(note=None), id="no note"),
        pytest.param(full_record_with(created_at="2026-01-01T12:00:00"), id="no time zone"),
        pytest.param(
            full_record_with(change_summary=[{"kind": "track", "title": "Bass", "lines": "x"}]),
            id="lines not a list",
        ),
        pytest.param(full_record_with(preview=["mix.wav"]), id="a list for the preview"),
        pytest.param(full_record_with(imported_from=7), id="a number for the backup's name"),
        pytest.param([1, 2, 3], id="not an object"),
    ],
)
def test_a_record_of_the_wrong_shape_is_skipped_as_damaged(tmp_path: Path, record: object) -> None:
    assert_skipped_as_damaged(tmp_path, record)


@pytest.mark.parametrize(
    ("key", "size"),
    [
        pytest.param("manifest", "12", id="text"),
        pytest.param("manifest", True, id="true"),
        pytest.param("manifest", -1, id="negative"),
        pytest.param("pending_files", 2.5, id="pending, a fraction"),
    ],
)
def test_a_size_that_is_no_number_of_bytes_is_skipped_as_damaged(
    tmp_path: Path, key: str, size: object
) -> None:
    files = (
        {"Song.als": {"hash": fake_blob_hash("abc"), "size": size}}
        if key == "manifest"
        else {"Samples/take.wav": size}
    )
    assert_skipped_as_damaged(tmp_path, full_record_with(**{key: files}))


def test_a_record_under_another_versions_name_is_skipped_and_its_own_still_loads(
    tmp_path: Path,
) -> None:
    records = SnapshotRecords(tmp_path / "snapshots")
    snapshot = make_full_snapshot()
    records.save(snapshot)
    record = (tmp_path / "snapshots" / f"{snapshot.snapshot_id}.json").read_text(encoding="utf-8")
    write_file(tmp_path / "snapshots" / "20260105T090000-copy.json", record)  # a copy: same id
    loaded = records.load_all()
    assert loaded.snapshots == [snapshot]
    assert loaded.unreadable_file_names == ["20260105T090000-copy.json"]


def test_a_record_from_a_newer_app_stops_loading(tmp_path: Path) -> None:
    records = SnapshotRecords(tmp_path / "snapshots")
    records.save(make_full_snapshot())
    record_path = tmp_path / "snapshots" / "20260101T120000-abc.json"
    record = json.loads(record_path.read_text(encoding="utf-8"))
    write_file(record_path, json.dumps({**record, "schema_version": 99}))
    with pytest.raises(HistoryFromNewerAppError):
        records.load_all()


def test_a_record_made_before_groups_keeps_its_lines_in_one_untitled_group() -> None:
    record = snapshot_to_json(make_full_snapshot())
    record["change_summary"] = ["Tempo 120 → 124 BPM", "Files: 1 modified"]
    summary = snapshot_from_json(record).change_summary
    assert summary.groups == (
        ChangeGroup(ChangeGroupKind.GENERAL, "", ("Tempo 120 → 124 BPM", "Files: 1 modified")),
    )


def test_an_updated_version_keeps_when_and_what_it_held_before(tmp_path: Path) -> None:
    records = SnapshotRecords(tmp_path / "snapshots")
    before = make_full_snapshot()
    updated = replace(
        before,
        manifest=FileManifest(
            {"Song.als": FileEntry(blob_hash=fake_blob_hash("new"), size_bytes=9)}
        ),
        updated_at=datetime(2026, 1, 2, 9, 30, tzinfo=UTC),
        previous_content=SnapshotContent(
            before.manifest, before.main_set_path, before.project_summary, before.change_summary
        ),
    )
    records.save(updated)
    assert records.load_all().snapshots == [updated]


def test_a_record_from_before_updates_existed_loads_as_never_updated() -> None:
    record = snapshot_to_json(make_full_snapshot())
    del record["updated_at"], record["previous_content"]
    loaded = snapshot_from_json(record)
    assert (loaded.updated_at, loaded.previous_content) == (None, None)


def test_pending_files_survive_save_and_load(tmp_path: Path) -> None:
    records = SnapshotRecords(tmp_path / "snapshots")
    snapshot = replace(
        make_full_snapshot(),
        manifest=FileManifest(
            {"Song.als": FileEntry(blob_hash=fake_blob_hash("abc"), size_bytes=3)},
            pending={"Samples/Recorded/take.wav": 4063232},
        ),
    )
    records.save(snapshot)
    assert records.load_all().snapshots == [snapshot]


def test_a_save_survives_save_and_load(tmp_path: Path) -> None:
    records = SnapshotRecords(tmp_path / "snapshots")
    save = replace(make_full_snapshot(), label="", kind=SnapshotKind.SAVE)
    records.save(save)
    assert records.load_all().snapshots == [save]


@pytest.mark.parametrize(
    ("is_automatic", "kind"), [(False, SnapshotKind.VERSION), (True, SnapshotKind.AUTOMATIC)]
)
def test_records_from_before_kinds_load_with_their_kind(
    is_automatic: bool, kind: SnapshotKind
) -> None:
    record = snapshot_to_json(make_full_snapshot())
    del record["kind"]
    record |= {"schema_version": 1, "is_automatic": is_automatic}
    assert snapshot_from_json(record).kind is kind
