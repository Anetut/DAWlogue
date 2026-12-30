from pathlib import Path

import pytest

from redawnance.core.daw import DawFormat
from redawnance.core.models.daw_window import DawWindow
from redawnance.daws.ableton.ableton_live import AbletonLive
from tests.builders.als_files import make_als_xml, write_als


@pytest.mark.parametrize(
    ("platform", "process_list", "is_live_running"),
    [
        pytest.param(
            "win32",
            '"explorer.exe","1","Console"\n"Ableton Live 12 Suite.exe","2","Console"\n',
            True,
            id="windows-live",
        ),
        pytest.param(
            "win32",
            '"explorer.exe","1","Console"\n"Ableton Index.exe","2","Console"\n',
            False,
            id="windows-other-ableton-program",
        ),
        pytest.param(
            "darwin",
            "/sbin/launchd\n/Applications/Ableton Live 12 Suite.app/Contents/MacOS/Live\n",
            True,
            id="macos-live",
        ),
        pytest.param(
            "darwin",
            "/Applications/Ableton Live 11 Lite.app/Contents/MacOS/Ableton Index\n",
            False,
            id="macos-other-program-inside-live",
        ),
        pytest.param(
            "linux",
            "/sbin/init\n"
            "C:\\Program Files\\Ableton\\Live 12 Suite\\Program\\Ableton Live 12 Suite.exe\n",
            True,
            id="linux-live-under-wine",
        ),
        pytest.param(
            "linux",
            "/usr/bin/bash\ngrep ableton live\nC:\\windows\\system32\\explorer.exe /desktop\n",
            False,
            id="linux-without-live",
        ),
    ],
)
def test_finds_live_in_each_systems_process_list(
    platform: str, process_list: str, is_live_running: bool
) -> None:
    assert AbletonLive().is_running_in(process_list, platform) == is_live_running


def test_reads_the_summary_of_a_set_on_disk(tmp_path: Path) -> None:
    set_path = write_als(tmp_path / "Song.als", make_als_xml(tempo=128))
    assert AbletonLive().read_set_summary(set_path).tempo_bpm == 128


def test_is_a_daw_format() -> None:
    daw: DawFormat = AbletonLive()  # mypy checks AbletonLive against the protocol here
    assert (daw.daw_id, daw.set_file_extension) == ("ableton-live", ".als")


def test_live_reads_its_main_window_title() -> None:
    assert AbletonLive().read_window_title("Song* - Ableton Live 12 Suite") == DawWindow(
        "Song", True
    )
