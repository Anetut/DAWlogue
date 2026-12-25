"""Ableton Live: its set files (.als), the folders and caches it writes, and its program."""

import csv
from collections.abc import Mapping
from pathlib import Path

from dawlogue.core.models.project_summary import ProjectSummary
from dawlogue.daws.ableton.als.als_reader import read_als_file
from dawlogue.daws.ableton.als.summary_extractor import extract_project_summary
from dawlogue.daws.ableton.live_log import live_log_paths, sets_opened_in_log

# On Windows (and under Wine on Linux) Live's program is named after its edition: "Ableton Live
# 12 Suite.exe", "Ableton Live 10 Standard.exe". Other Ableton programs ("Ableton Index.exe") do
# not count.
_LIVE_PROGRAM_NAME_PREFIX = "ableton live"
# On macOS every edition's program is ".../Ableton Live 12 Suite.app/Contents/MacOS/Live".
_MACOS_LIVE_PROGRAM_SUFFIX = ".app/contents/macos/live"


class AbletonLive:
    """Implements core.daw.DawFormat for Ableton Live 10 and newer."""

    daw_id = "ableton-live"
    name = "Ableton Live"
    short_name = "Ableton"
    set_file_extension = ".als"
    # Live's own auto-backups of the set: it keeps several per save, so they are never versioned.
    excluded_folder_names = frozenset({"Backup"})
    # .asd files are Live's waveform/warp analysis cache; Live regenerates them when missing.
    excluded_file_suffixes = frozenset({".asd"})

    def read_set_summary(self, set_path: Path) -> ProjectSummary:
        return extract_project_summary(read_als_file(set_path))

    def is_running_in(self, process_list: str, platform: str) -> bool:
        if platform == "win32":
            return any(
                row and _is_live_program_name(row[0])
                for row in csv.reader(process_list.splitlines())
            )
        if platform == "darwin":
            return any(
                line.strip().lower().endswith(_MACOS_LIVE_PROGRAM_SUFFIX)
                for line in process_list.splitlines()
            )
        return any(_is_live_under_wine(line) for line in process_list.splitlines())

    def opened_set_logs(
        self, platform: str, home: Path, environment: Mapping[str, str]
    ) -> list[Path]:
        return live_log_paths(platform, home, environment)

    def sets_opened_in_log(self, log_text: str) -> list[str]:
        return sets_opened_in_log(log_text)


def _is_live_program_name(name: str) -> bool:
    return name.strip().lower().startswith(_LIVE_PROGRAM_NAME_PREFIX)


def _is_live_under_wine(command_line: str) -> bool:
    """'C:\\Program Files\\Ableton\\Live 12 Suite\\Program\\Ableton Live 12 Suite.exe' → True."""
    end_of_program = command_line.lower().find(".exe")
    if end_of_program < 0:
        return False
    program_name = command_line[:end_of_program].replace("\\", "/").rsplit("/", 1)[-1]
    return _is_live_program_name(program_name)
