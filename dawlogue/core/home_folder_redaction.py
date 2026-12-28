"""The user's home folder shown as "~" in text that may leave the computer: the log, which goes
into problem reports. Its path usually holds the account name (C:\\Users\\<name>)."""

import re
from pathlib import PurePosixPath, PureWindowsPath

HOME_PLACEHOLDER = "~"
# What may follow the home folder in a path as text: a separator, a quote (repr), a space, the
# end... so /home/ann never touches /home/anna.
_PATH_CONTINUES_AFTER = r"(?=$|[\\/'\"\s,:;)\]}])"


class HomeFolderRedaction:
    def __init__(self, home_folder: str, ignores_case: bool) -> None:
        """`ignores_case`: True where paths do (Windows), so "c:\\users\\Ann" is found too."""
        self._pattern: re.Pattern[str] | None = None
        if _is_a_root(home_folder):
            return  # it holds no account name, and as "C:" it would hit every path on the drive
        home = home_folder.rstrip("\\/")
        # As written, with forward slashes (as_posix), and with the doubled backslashes of repr().
        spellings = {home, home.replace("\\", "/"), home.replace("\\", "\\\\")}
        longest_first = sorted(spellings, key=len, reverse=True)
        self._pattern = re.compile(
            "(?:" + "|".join(map(re.escape, longest_first)) + ")" + _PATH_CONTINUES_AFTER,
            re.IGNORECASE if ignores_case else 0,
        )

    def redact(self, text: str) -> str:
        if self._pattern is None:
            return text
        return self._pattern.sub(HOME_PLACEHOLDER, text)


def _is_a_root(folder: str) -> bool:
    """A folder with no name of its own, read either way: "", "/", a drive (C: or C:\\) or a
    network share's root (\\\\server\\share)."""
    return not PureWindowsPath(folder).name or not PurePosixPath(folder).name
