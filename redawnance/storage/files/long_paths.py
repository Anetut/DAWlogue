"""Whether Windows could read paths past 260 characters here once its "long paths" setting is on.

The app already says it can (PyInstaller's manifest declares it long-path aware), so on Windows
only this setting, for the whole computer and changed by an administrator, stands in the way.
Elsewhere a path's limit is no setting to point to.
"""

import sys

_FILE_SYSTEM_KEY = r"SYSTEM\CurrentControlSet\Control\FileSystem"

# Defined per system, so mypy checking on another system skips winreg, which exists only here.
if sys.platform == "win32":
    import winreg

    def long_paths_turned_off() -> bool:
        """True also when the setting can't be read: pointing to it then does no harm."""
        try:
            with winreg.OpenKey(winreg.HKEY_LOCAL_MACHINE, _FILE_SYSTEM_KEY) as key:
                value, _ = winreg.QueryValueEx(key, "LongPathsEnabled")
        except OSError:
            return True
        return bool(value != 1)

else:

    def long_paths_turned_off() -> bool:
        return False
