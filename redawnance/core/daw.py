"""What the app needs to know about a music program (DAW) and its project format.

Everything that differs between DAWs sits behind this interface: which files are its sets, which
folders and files are its own caches, how to read a set's musical facts and how to recognise the
program among the running ones. The rest of the app (history, snapshots, change summaries) works
with any DAW that implements it; the implementations live in redawnance/daws/, one per DAW.
"""

from collections.abc import Hashable, Mapping
from pathlib import Path
from typing import Protocol

from redawnance.core.models.backup_set import BackupSet
from redawnance.core.models.daw_window import DawWindow
from redawnance.core.models.project_summary import ProjectSummary


class DawFormat(Hashable, Protocol):
    """One DAW: Ableton Live today (redawnance/daws/ableton/). Hashable, so results can be cached
    per DAW (services/daw/set_summaries.py)."""

    @property
    def daw_id(self) -> str:
        """Stable id stored in a project's history ("ableton-live"); never change it."""
        ...

    @property
    def name(self) -> str:
        """The program's full name, for messages: "Ableton Live"."""
        ...

    @property
    def short_name(self) -> str:
        """For buttons and short labels: "Ableton" (as in "Open in Ableton")."""
        ...

    @property
    def set_file_extension(self) -> str:
        """The extension of its set files, lower case with the dot: ".als"."""
        ...

    @property
    def excluded_folder_names(self) -> frozenset[str]:
        """Folders directly in the project folder that the DAW writes for itself (backups) and
        that snapshots therefore leave out."""
        ...

    @property
    def own_audio_folder_names(self) -> frozenset[str]:
        """Folders directly in the project folder where the DAW writes audio itself (recordings,
        consolidated clips): a new audio file there is never an export of the song."""
        ...

    @property
    def excluded_file_suffixes(self) -> frozenset[str]:
        """Lower-case suffixes of cache files the DAW regenerates when missing."""
        ...

    def read_set_summary(self, set_path: Path) -> ProjectSummary:
        """The musical facts of a set on disk. Raises InvalidSetError when it can't be read."""
        ...

    def find_backup_sets(self, project_folder: Path) -> list[BackupSet]:
        """Older copies of the project's sets the program kept by itself, oldest first; empty
        when it keeps none. A history's first open turns them into saves (backup_import.py)."""
        ...

    def is_running_in(self, process_list: str, platform: str) -> bool:
        """Whether the program appears in a process list, as the desktop layer lists processes
        on `platform` (sys.platform): see desktop/daw_programs.py for the format per system."""
        ...

    def opened_set_logs(
        self, platform: str, home: Path, environment: Mapping[str, str]
    ) -> list[Path]:
        """Log files where the program notes each set it opens, the most recently written
        first; empty when it keeps none ReDAWnance can read (then it can't follow the program)."""
        ...

    def sets_opened_in_log(self, log_text: str) -> list[str]:
        """The user's sets the program opened, in order, as noted in (a part of) such a log;
        sets it opens for itself (templates, demo songs) are left out."""
        ...

    def read_window_title(self, title: str) -> DawWindow | None:
        """What the program's main window title says about the open set: its name, and whether
        it has unsaved changes. None for any other window (its dialogs, other programs)."""
        ...
