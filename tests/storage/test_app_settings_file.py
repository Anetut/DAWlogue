import json
import sys
from pathlib import Path

import pytest

from dawlogue.constants import MAXIMUM_RECENT_PROJECTS
from dawlogue.core.models.user_preferences import UserPreferences
from dawlogue.storage.app_settings_file import AppSettingsFile
from tests.builders.files import write_file


def test_remembers_recent_project_folders_newest_first(tmp_path: Path) -> None:
    settings = AppSettingsFile(tmp_path / "settings.json")
    assert settings.load_recent_project_folders() == []
    settings.remember_project_folder(Path("C:/Music/Song"))
    settings.remember_project_folder(Path("C:/Music/Beat"))
    assert settings.load_recent_project_folders() == [Path("C:/Music/Beat"), Path("C:/Music/Song")]


@pytest.mark.skipif(sys.platform != "win32", reason="only Windows paths ignore case")
def test_reopening_a_project_moves_it_to_the_top_without_duplicates(tmp_path: Path) -> None:
    settings = AppSettingsFile(tmp_path / "settings.json")
    settings.remember_project_folder(Path("C:/Music/Song"))
    settings.remember_project_folder(Path("C:/Music/Beat"))
    settings.remember_project_folder(Path("c:/music/song"))  # Windows ignores case
    assert settings.load_recent_project_folders() == [Path("c:/music/song"), Path("C:/Music/Beat")]


def test_keeps_only_the_most_recent_projects(tmp_path: Path) -> None:
    settings = AppSettingsFile(tmp_path / "settings.json")
    for number in range(MAXIMUM_RECENT_PROJECTS + 2):
        settings.remember_project_folder(Path(f"C:/Music/Song {number}"))
    folders = settings.load_recent_project_folders()
    assert len(folders) == MAXIMUM_RECENT_PROJECTS
    assert folders[0] == Path(f"C:/Music/Song {MAXIMUM_RECENT_PROJECTS + 1}")


def test_settings_from_older_versions_give_the_last_project(tmp_path: Path) -> None:
    path = write_file(tmp_path / "settings.json", json.dumps({"last_project_folder": "C:/Song"}))
    assert AppSettingsFile(path).load_recent_project_folders() == [Path("C:/Song")]


def test_damaged_settings_are_ignored(tmp_path: Path) -> None:
    path = write_file(tmp_path / "settings.json", "{not json")
    settings = AppSettingsFile(path)
    assert settings.load_recent_project_folders() == []
    settings.remember_project_folder(Path("C:/Song"))
    assert settings.load_recent_project_folders() == [Path("C:/Song")]


def test_forgets_a_project_folder(tmp_path: Path) -> None:
    settings = AppSettingsFile(tmp_path / "settings.json")
    settings.remember_project_folder(Path("C:/Music/Song"))
    settings.remember_project_folder(Path("C:/Music/Beat"))
    settings.forget_project_folder(Path("C:/Music/Song"))
    assert settings.load_recent_project_folders() == [Path("C:/Music/Beat")]


def test_closing_a_project_is_remembered_until_one_is_opened(tmp_path: Path) -> None:
    settings = AppSettingsFile(tmp_path / "settings.json")
    assert settings.should_reopen_last_project()
    settings.remember_project_folder(Path("C:/Music/Song"))
    settings.remember_project_closed()
    assert not settings.should_reopen_last_project()
    assert settings.load_recent_project_folders() == [Path("C:/Music/Song")]
    settings.remember_project_folder(Path("C:/Music/Beat"))
    assert settings.should_reopen_last_project()


def test_changing_the_recent_list_keeps_the_other_settings(tmp_path: Path) -> None:
    settings = AppSettingsFile(tmp_path / "settings.json")
    settings.remember_project_folder(Path("C:/Music/Song"))
    settings.remember_project_closed()
    settings.forget_project_folder(Path("C:/Music/Song"))
    assert not settings.should_reopen_last_project()


def test_preferences_are_kept_as_one_group_with_defaults(tmp_path: Path) -> None:
    settings = AppSettingsFile(tmp_path / "settings.json")
    assert settings.load_preferences() == UserPreferences(keeps_every_save=True, follows_daw=True)
    settings.remember_preferences(UserPreferences(keeps_every_save=False))
    stored = json.loads((tmp_path / "settings.json").read_text(encoding="utf-8"))
    assert stored["preferences"] == {
        "keeps_every_save": False,
        "follows_daw": True,
        "keeps_running_when_closed": True,
    }
    assert not AppSettingsFile(tmp_path / "settings.json").load_preferences().keeps_every_save


def test_a_preference_that_is_not_a_yes_or_no_keeps_its_default(tmp_path: Path) -> None:
    (tmp_path / "settings.json").write_text(
        json.dumps({"preferences": {"keeps_every_save": "no", "follows_daw": False}}),
        encoding="utf-8",
    )
    preferences = AppSettingsFile(tmp_path / "settings.json").load_preferences()
    assert preferences == UserPreferences(follows_daw=False)


def test_the_still_running_notice_is_remembered_once_shown(tmp_path: Path) -> None:
    settings = AppSettingsFile(tmp_path / "settings.json")
    assert not settings.has_shown_background_notice()
    settings.remember_background_notice_shown()
    assert AppSettingsFile(tmp_path / "settings.json").has_shown_background_notice()
