from pathlib import Path

import pytest

from dawlogue.app_data_folder import app_data_folder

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
