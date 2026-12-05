"""Record format versions: refuse history written by a newer app, upgrade older records.

Every JSON file in `.ableton-vcs/` carries a "schema_version". When the format changes, the new
app gets one upgrade step per version (n → n + 1) here; reading applies the steps in order, so a
record of any older version reaches the current format. The file itself is only rewritten when
that record is saved again (e.g. a note edit), so reading never changes the history on disk.
"""

from collections.abc import Callable, Mapping
from typing import Any

from ableton_vcs.constants import HISTORY_SCHEMA_VERSION
from ableton_vcs.errors import HistoryFromNewerAppError, HistoryStoreError

JsonObject = dict[str, Any]
Upgrade = Callable[[JsonObject], JsonObject]

# Format 1 is the first one, so there is nothing to upgrade yet. When format 2 arrives, add a
# function that turns a version 1 record into version 2 under the key 1, and so on.
SNAPSHOT_RECORD_UPGRADES: Mapping[int, Upgrade] = {}
STATE_FILE_UPGRADES: Mapping[int, Upgrade] = {}

_FIRST_VERSION = 1  # records written before "schema_version" existed count as version 1


def upgrade_to_current(
    data: JsonObject,
    upgrades: Mapping[int, Upgrade],
    current_version: int = HISTORY_SCHEMA_VERSION,
) -> JsonObject:
    """`data` in the current format. Raises HistoryFromNewerAppError for a newer format."""
    version = data.get("schema_version", _FIRST_VERSION)
    if not isinstance(version, int) or isinstance(version, bool) or version < _FIRST_VERSION:
        raise HistoryStoreError(f"Unknown history format version: {version!r}")
    if version > current_version:
        raise HistoryFromNewerAppError(
            "This project's history was saved by a newer version of Ableton VCS. Update the app "
            "to open it; nothing in the project was changed."
        )
    while version < current_version:
        data = {**upgrades[version](data), "schema_version": version + 1}
        version += 1
    return data
