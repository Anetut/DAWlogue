from pathlib import Path

from ableton_vcs.storage.app_settings_file import AppSettingsFile


def test_remembers_last_project_folder(tmp_path: Path) -> None:
    settings = AppSettingsFile(tmp_path / "settings.json")
    assert settings.load_last_project_folder() is None
    settings.save_last_project_folder(Path("C:/Music/Song Project"))
    assert settings.load_last_project_folder() == Path("C:/Music/Song Project")
