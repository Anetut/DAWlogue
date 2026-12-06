from pathlib import Path

import pytest

from dawlogue.app_data_folder import adopt_folder_from_before_rename, app_data_folder
from tests.builders.files import write_file

HOME = Path("/home/aneta")


@pytest.mark.parametrize(
    ("platform", "environment", "expected"),
    [
        pytest.param(
            "win32",
            {"APPDATA": "C:/Users/aneta/AppData/Roaming"},
            Path("C:/Users/aneta/AppData/Roaming/DAWlogue"),
            id="windows",
        ),
        pytest.param("win32", {}, HOME / "DAWlogue", id="windows-without-appdata"),
        pytest.param(
            "darwin", {}, HOME / "Library" / "Application Support" / "DAWlogue", id="macos"
        ),
        pytest.param("linux", {}, HOME / ".config" / "DAWlogue", id="linux"),
        pytest.param(
            "linux",
            {"XDG_CONFIG_HOME": "/data/config"},
            Path("/data/config/DAWlogue"),
            id="linux-with-xdg-config-home",
        ),
    ],
)
def test_app_files_go_where_each_system_keeps_them(
    platform: str, environment: dict[str, str], expected: Path
) -> None:
    assert app_data_folder(platform, environment, HOME) == expected


def test_the_folder_from_before_the_rename_is_moved_once(tmp_path: Path) -> None:
    old_settings = write_file(tmp_path / "AbletonVCS" / "settings.json", "{}")
    folder = tmp_path / "DAWlogue"
    assert adopt_folder_from_before_rename(folder) == old_settings.parent
    assert (folder / "settings.json").is_file()
    assert not old_settings.parent.exists()
    assert adopt_folder_from_before_rename(folder) is None


def test_an_existing_folder_is_never_replaced_by_the_old_one(tmp_path: Path) -> None:
    write_file(tmp_path / "AbletonVCS" / "settings.json", "old")
    new_settings = write_file(tmp_path / "DAWlogue" / "settings.json", "new")
    assert adopt_folder_from_before_rename(new_settings.parent) is None
    assert new_settings.read_text(encoding="utf-8") == "new"


def test_without_an_old_folder_nothing_happens(tmp_path: Path) -> None:
    assert adopt_folder_from_before_rename(tmp_path / "DAWlogue") is None
    assert not (tmp_path / "DAWlogue").exists()
