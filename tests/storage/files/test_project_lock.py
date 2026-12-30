import subprocess
import sys
from pathlib import Path

import pytest

from redawnance.errors import ProjectInUseError
from redawnance.storage.files.project_lock import ProjectLock

REPOSITORY_ROOT = Path(__file__).resolve().parents[3]


def test_a_held_project_cannot_be_locked_again(tmp_path: Path) -> None:
    lock = ProjectLock.acquire(tmp_path)
    with pytest.raises(ProjectInUseError, match="already open in another ReDAWnance window"):
        ProjectLock.acquire(tmp_path)
    lock.release()


def test_after_release_the_project_can_be_locked_again(tmp_path: Path) -> None:
    ProjectLock.acquire(tmp_path).release()
    lock = ProjectLock.acquire(tmp_path)
    lock.release()
    lock.release()  # releasing twice does no harm


def test_another_running_app_keeps_the_project_until_it_quits(tmp_path: Path) -> None:
    """A real second process, like a second ReDAWnance window, holds the lock."""
    holder = subprocess.Popen(
        [
            sys.executable,
            "-c",
            "import sys; from pathlib import Path;"
            "from redawnance.storage.files.project_lock import ProjectLock;"
            f"lock = ProjectLock.acquire(Path(r'{tmp_path}'));"
            "print('locked', flush=True); sys.stdin.read()",
        ],
        cwd=REPOSITORY_ROOT,
        stdin=subprocess.PIPE,
        stdout=subprocess.PIPE,
        text=True,
    )
    try:
        assert holder.stdout is not None
        assert holder.stdout.readline().strip() == "locked"
        with pytest.raises(ProjectInUseError):
            ProjectLock.acquire(tmp_path)
    finally:
        holder.communicate("")  # the other app quits
    ProjectLock.acquire(tmp_path).release()
