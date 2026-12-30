import os
from pathlib import Path

from redawnance.daws.ableton.live_log import live_log_paths, sets_opened_in_log

# As Live 12.4 writes them on Windows (from a real Log.txt).
LOG = "\n".join(
    [
        r'2026-12-24T18:24:33.617406: info: Default App: Open document: "C:\Music\Song Project\Song.als"',  # noqa: E501
        r'2026-12-24T18:24:33.617959: info: Loading document "C:\Music\Song Project\Song.als"',
        r'2026-12-10T23:25:09.355044: info: Loading document "C:\ProgramData\Ableton\Live 12 Standard\Resources\Builtin\Templates\DefaultLiveSet.als"',  # noqa: E501
        r'2026-10-10T00:50:12.244018: info: Loading document "C:\Users\me\AppData\Roaming\Ableton\Live 12.2.5\Preferences\BaseFiles\DefaultLiveSet.als"',  # noqa: E501
        r'2026-12-24T18:30:00.000001: info: Loading document "C:\ProgramData\Ableton\Live 12 Standard\Resources\Core Library\Lessons\Demo Songs\Patience.als"',  # noqa: E501
        "    file:///D:/Music/Beat%20Project/Beat.als",
        r'2026-12-24T18:31:00.000001: info: Loading document "D:\Music\Beat Project\Beat.als"',
        "",
    ]
)


def test_the_sets_the_user_opened_in_order_without_live_own_sets() -> None:
    assert sets_opened_in_log(LOG) == [
        r"C:\Music\Song Project\Song.als",
        r"D:\Music\Beat Project\Beat.als",
    ]


def test_mac_paths_and_its_app_resources_are_read_too() -> None:
    log = (
        'info: Loading document "/Users/me/Music/Song Project/Song.als"\n'
        'info: Loading document "/Applications/Ableton Live 12 Suite.app/Contents/App-Resources/'
        'Core Library/Lessons/Demo.als"\n'
    )
    assert sets_opened_in_log(log) == ["/Users/me/Music/Song Project/Song.als"]


def test_finds_every_live_versions_log_the_newest_first(tmp_path: Path) -> None:
    older = tmp_path / "Ableton" / "Live 12.3.2" / "Preferences" / "Log.txt"
    newer = tmp_path / "Ableton" / "Live 12.4.17" / "Preferences" / "Log.txt"
    for number, log in enumerate((older, newer)):
        log.parent.mkdir(parents=True)
        log.write_text("", encoding="utf-8")
        os.utime(log, (1000 + number, 1000 + number))
    assert live_log_paths("win32", tmp_path, {"APPDATA": str(tmp_path)}) == [newer, older]


def test_on_a_mac_the_logs_are_in_the_library(tmp_path: Path) -> None:
    log = tmp_path / "Library" / "Preferences" / "Ableton" / "Live 12.4.17" / "Log.txt"
    log.parent.mkdir(parents=True)
    log.write_text("", encoding="utf-8")
    assert live_log_paths("darwin", tmp_path, {}) == [log]


def test_no_logs_without_a_known_place() -> None:
    assert live_log_paths("win32", Path("/nowhere"), {}) == []
    assert live_log_paths("linux", Path("/nowhere"), {}) == []
