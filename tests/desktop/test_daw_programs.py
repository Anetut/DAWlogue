import subprocess
from typing import Any

import pytest

from redawnance.daws.ableton.ableton_live import AbletonLive
from redawnance.desktop.daw_programs import SystemDawPrograms


def test_when_the_process_list_fails_the_daw_counts_as_not_running(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    def fail(*_args: Any, **_kwargs: Any) -> subprocess.CompletedProcess[str]:
        raise OSError("the process list program is missing")

    monkeypatch.setattr(subprocess, "run", fail)
    assert not SystemDawPrograms().is_running(AbletonLive())


def test_reads_the_real_process_list_of_this_system() -> None:
    assert SystemDawPrograms().is_running(AbletonLive()) in {True, False}
