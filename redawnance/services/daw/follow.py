"""Follow the project open in the DAW: when it opens a set, say which project folder that is.

The DAW notes each set it opens in its own log (core.daw.DawFormat.opened_set_logs), so this reads
only what was added since the last check. Only sets opened while ReDAWnance runs count: the first
look at a log just remembers how far it goes. Each opening is reported once; the window decides
what to do with it (switch, or offer to).
"""

import os
import sys
from collections.abc import Mapping, Sequence
from dataclasses import dataclass
from pathlib import Path

from redawnance.constants import HISTORY_STORE_FOLDER_NAME
from redawnance.core.daw import DawFormat
from redawnance.daws.registry import SUPPORTED_DAWS


@dataclass(frozen=True, slots=True)
class OpenedProject:
    folder: Path  # the folder holding the set
    has_history: bool  # ReDAWnance keeps versions of it already
    daw: DawFormat  # the program that opened it

    def is_in(self, project_folder: Path) -> bool:
        r"""On Windows, paths ignore case and slash direction: C:/Music/Song is c:\music\song."""
        return _normalized(self.folder) == _normalized(project_folder)


class DawFollower:
    def __init__(
        self,
        daws: Sequence[DawFormat],
        platform: str = sys.platform,
        home: Path | None = None,
        environment: Mapping[str, str] | None = None,
    ) -> None:
        self._daws = daws
        self._platform = platform
        self._home = home or Path.home()
        self._environment = os.environ if environment is None else environment
        self._read_up_to: dict[Path, int] = {}  # each log: the bytes already looked at

    @classmethod
    def for_supported_daws(cls) -> "DawFollower":
        return cls(SUPPORTED_DAWS)

    def find_opened_project(self) -> OpenedProject | None:
        """The project of the set the DAW opened last since the previous check, if any."""
        opened: tuple[str, DawFormat] | None = None
        for daw in self._daws:
            for log in daw.opened_set_logs(self._platform, self._home, self._environment):
                sets = daw.sets_opened_in_log(self._new_lines(log))
                if sets and opened is None:  # logs come newest first: that DAW counts
                    opened = (sets[-1], daw)
        if opened is None:
            return None
        set_path, daw = opened
        folder = Path(set_path).parent
        return OpenedProject(folder, (folder / HISTORY_STORE_FOLDER_NAME).is_dir(), daw)

    def _new_lines(self, log: Path) -> str:
        """The whole lines added to the log since the last look; nothing the first time."""
        try:
            size = log.stat().st_size
        except OSError:
            return ""
        start = self._read_up_to.get(log)
        if start is None or size == start:
            self._read_up_to[log] = size
            return ""
        if size < start:
            start = 0  # the DAW started a new log
        try:
            with log.open("rb") as file:
                file.seek(start)
                added = file.read(size - start)
        except OSError:
            return ""
        whole = added[: added.rfind(b"\n") + 1]  # a line still being written waits
        self._read_up_to[log] = start + len(whole)
        return whole.decode("utf-8", errors="replace")


def _normalized(folder: Path) -> str:
    return os.path.normcase(os.path.normpath(folder))
