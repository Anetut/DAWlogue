from pathlib import Path

import pytest

from ableton_vcs.app_data_folder import app_data_folder

HOME = Path("/home/aneta")


@pytest.mark.parametrize(
    ("platform", "environment", "expected"),
    [
        pytest.param(
            "win32",
            {"APPDATA": "C:/Users/aneta/AppData/Roaming"},
            Path("C:/Users/aneta/AppData/Roaming/AbletonVCS"),
            id="windows",
        ),
        pytest.param("win32", {}, HOME / "AbletonVCS", id="windows-without-appdata"),
        pytest.param(
            "darwin", {}, HOME / "Library" / "Application Support" / "AbletonVCS", id="macos"
        ),
        pytest.param("linux", {}, HOME / ".config" / "AbletonVCS", id="linux"),
        pytest.param(
            "linux",
            {"XDG_CONFIG_HOME": "/data/config"},
            Path("/data/config/AbletonVCS"),
            id="linux-with-xdg-config-home",
        ),
    ],
)
def test_app_files_go_where_each_system_keeps_them(
    platform: str, environment: dict[str, str], expected: Path
) -> None:
    assert app_data_folder(platform, environment, HOME) == expected
