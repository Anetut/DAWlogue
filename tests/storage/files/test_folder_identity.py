from pathlib import Path

from redawnance.storage.files.folder_identity import folder_identity


def test_a_folder_keeps_its_identity_when_moved_and_another_one_has_its_own(
    tmp_path: Path,
) -> None:
    folder = tmp_path / "Song Project"
    folder.mkdir()
    identity = folder_identity(folder)
    moved = folder.rename(tmp_path / "Moved")
    assert folder_identity(moved) == identity
    folder.mkdir()  # another folder at the old path
    assert folder_identity(folder) != identity


def test_a_folder_that_is_not_there_has_no_identity(tmp_path: Path) -> None:
    assert folder_identity(tmp_path / "gone") is None
