import subprocess
from typing import Any

import pytest

from ableton_vcs.desktop.ableton_app import AbletonLiveApp, is_live_in_process_list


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
    assert is_live_in_process_list(process_list, platform) == is_live_running


def test_when_the_process_list_fails_live_counts_as_not_running(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    def fail(*_args: Any, **_kwargs: Any) -> subprocess.CompletedProcess[str]:
        raise OSError("the process list program is missing")

    monkeypatch.setattr(subprocess, "run", fail)
    assert not AbletonLiveApp().is_running()


def test_reads_the_real_process_list_of_this_system() -> None:
    assert AbletonLiveApp().is_running() in {True, False}
