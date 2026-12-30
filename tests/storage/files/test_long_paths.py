import sys

from redawnance.storage.files.long_paths import long_paths_turned_off


def test_only_windows_has_a_long_paths_setting_to_point_to() -> None:
    assert isinstance(long_paths_turned_off(), bool)
    if sys.platform != "win32":
        assert not long_paths_turned_off()
