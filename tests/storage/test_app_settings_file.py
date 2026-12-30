import json
import sys
from pathlib import Path

import pytest

from redawnance.constants import MAXIMUM_RECENT_PROJECTS
from redawnance.core.models.user_preferences import UserPreferences
from redawnance.storage.app_settings_file import AppSettingsFile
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


def test_remembers_every_project_ever_opened_even_beyond_the_recent_ones(tmp_path: Path) -> None:
    settings = AppSettingsFile(tmp_path / "settings.json")
    for number in range(MAXIMUM_RECENT_PROJECTS + 2):
        settings.remember_project_folder(Path(f"C:/Music/Song {number}"))
    settings.forget_project_folder(Path("C:/Music/Song 3"))  # off the recent list only
    known = settings.load_known_project_folders()
    assert len(known) == MAXIMUM_RECENT_PROJECTS + 2
    assert known[0] == Path(f"C:/Music/Song {MAXIMUM_RECENT_PROJECTS + 1}")
    assert Path("C:/Music/Song 3") in known


def test_before_the_full_list_the_recent_projects_are_the_known_ones(tmp_path: Path) -> None:
    path = write_file(
        tmp_path / "settings.json", json.dumps({"recent_project_folders": ["C:/Song"]})
    )
    assert AppSettingsFile(path).load_known_project_folders() == [Path("C:/Song")]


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


def test_a_moved_project_folder_is_forgotten_in_both_lists(tmp_path: Path) -> None:
    settings = AppSettingsFile(tmp_path / "settings.json")
    settings.remember_project_folder(Path("C:/Music/Song"))
    settings.remember_project_folder(Path("C:/Music/Beat"))
    settings.forget_moved_project_folder(Path("C:/Music/Song"))
    assert settings.load_recent_project_folders() == [Path("C:/Music/Beat")]
    assert settings.load_known_project_folders() == [Path("C:/Music/Beat")]


def test_remembers_the_history_id_of_each_known_project(tmp_path: Path) -> None:
    settings = AppSettingsFile(tmp_path / "settings.json")
    assert settings.load_history_id(Path("C:/Music/Song")) is None
    settings.remember_project_folder(Path("C:/Music/Song"))
    settings.remember_history_id(Path("C:/Music/Song"), "song-id")
    settings.remember_project_folder(Path("C:/Music/Beat"))
    settings.remember_history_id(Path("C:/Music/Beat"), "beat-id")
    assert settings.load_history_id(Path("C:/Music/Song")) == "song-id"
    assert settings.load_history_id(Path("C:/Music/Beat")) == "beat-id"
    # A project no longer known keeps no history id.
    settings.forget_moved_project_folder(Path("C:/Music/Song"))
    settings.remember_history_id(Path("C:/Music/Beat"), "beat-id")
    assert settings.load_history_id(Path("C:/Music/Song")) is None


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
        "attaches_exports": True,
        "default_export_folder": "Exports",
        "reminds_of_unsaved_changes": True,
        "saves_unsaved_changes": False,
        "unsaved_changes_minutes": 15,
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


def test_attaching_exports_turned_off_is_kept(tmp_path: Path) -> None:
    settings = AppSettingsFile(tmp_path / "settings.json")
    settings.remember_preferences(UserPreferences(attaches_exports=False))
    assert not AppSettingsFile(tmp_path / "settings.json").load_preferences().attaches_exports


def test_what_to_do_about_unsaved_changes_is_kept(tmp_path: Path) -> None:
    settings = AppSettingsFile(tmp_path / "settings.json")
    chosen = UserPreferences(
        reminds_of_unsaved_changes=False, saves_unsaved_changes=True, unsaved_changes_minutes=30
    )
    settings.remember_preferences(chosen)
    assert AppSettingsFile(tmp_path / "settings.json").load_preferences() == chosen


@pytest.mark.parametrize(
    ("stored", "expected"),
    [
        pytest.param({"saves_unsaved_changes": "yes"}, UserPreferences(), id="saving as text"),
        pytest.param({"unsaved_changes_minutes": 0}, UserPreferences(), id="no minutes"),
        pytest.param({"unsaved_changes_minutes": 61}, UserPreferences(), id="over an hour"),
        pytest.param({"unsaved_changes_minutes": 7.5}, UserPreferences(), id="part of a minute"),
        pytest.param({"unsaved_changes_minutes": True}, UserPreferences(), id="minutes as yes"),
        pytest.param({"unsaved_changes_minutes": "15"}, UserPreferences(), id="minutes as text"),
        pytest.param(
            {"reminds_of_unsaved_changes": False, "unsaved_changes_minutes": 7},
            UserPreferences(reminds_of_unsaved_changes=False, unsaved_changes_minutes=7),
            id="both readable",
        ),
    ],
)
def test_unsaved_changes_preferences_that_do_not_fit_keep_their_default(
    tmp_path: Path, stored: dict[str, object], expected: UserPreferences
) -> None:
    (tmp_path / "settings.json").write_text(json.dumps({"preferences": stored}), encoding="utf-8")
    assert AppSettingsFile(tmp_path / "settings.json").load_preferences() == expected
