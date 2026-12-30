from datetime import datetime
from pathlib import Path

from redawnance.daws.ableton.live_backups import find_backup_sets
from tests.builders.files import write_file


def test_live_backups_are_found_oldest_first_with_their_set_and_time(tmp_path: Path) -> None:
    backup = tmp_path / "Backup"
    write_file(backup / "Song [2026-02-12 154322].als", b"later")
    write_file(backup / "SKETCH 3 [2026-01-09 134331].als", b"earlier, under its old name")
    backups = find_backup_sets(tmp_path)
    assert [(b.set_name, b.saved_at.replace(tzinfo=None)) for b in backups] == [
        ("SKETCH 3.als", datetime(2026, 1, 9, 13, 43, 31)),
        ("Song.als", datetime(2026, 2, 12, 15, 43, 22)),
    ]
    assert backups[0].saved_at.tzinfo is not None  # Live's local time, made comparable


def test_files_not_named_the_way_live_names_backups_are_left_out(tmp_path: Path) -> None:
    write_file(tmp_path / "Backup" / "Song [2026-01-01].als", b"no time")
    write_file(tmp_path / "Backup" / "Song [2026-13-40 999999].als", b"no such date")
    write_file(tmp_path / "Backup" / "notes.txt", b"not a set")
    write_file(tmp_path / "Inner Project" / "Backup" / "Inner [2026-01-01 101010].als", b"x")
    assert find_backup_sets(tmp_path) == []
    assert find_backup_sets(tmp_path / "missing") == []
