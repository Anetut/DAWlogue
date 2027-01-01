from pathlib import Path

from redawnance.services.project.search_folders import label_search_folders, suggest_search_folders


def test_suggests_beside_the_known_projects_first_then_the_usual_places(tmp_path: Path) -> None:
    (tmp_path / "Music").mkdir()
    (tmp_path / "Documents").mkdir()
    (tmp_path / "Songs" / "Night Drive").mkdir(parents=True)
    (tmp_path / "Songs" / "Sketch").mkdir()
    known = [tmp_path / "Songs" / "Night Drive", tmp_path / "Songs" / "Sketch"]
    assert suggest_search_folders(tmp_path, known) == [
        tmp_path / "Songs",
        tmp_path / "Music",
        tmp_path / "Documents",
    ]


def test_folders_sharing_a_name_are_told_apart_by_their_parent() -> None:
    folders = [Path("C:/Users/Public/Music"), Path("C:/Users/ana/Music"), Path("C:/Songs")]
    assert label_search_folders(folders) == ["Music (Public)", "Music (ana)", "Songs"]


def test_suggests_only_folders_that_exist(tmp_path: Path) -> None:
    assert suggest_search_folders(tmp_path, [tmp_path / "gone" / "Song"]) == []
