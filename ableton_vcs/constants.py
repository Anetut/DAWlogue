"""Names and values shared across layers."""

APP_NAME = "Ableton VCS"

HISTORY_STORE_FOLDER_NAME = ".ableton-vcs"
SNAPSHOTS_FOLDER_NAME = "snapshots"
BLOBS_FOLDER_NAME = "objects"
REPOSITORY_STATE_FILE_NAME = "state.json"

HISTORY_SCHEMA_VERSION = 1

ABLETON_SET_EXTENSION = ".als"
ABLETON_BACKUP_FOLDER_NAME = "Backup"

# Never copied into snapshots: Ableton's own auto-backups and our history store.
FOLDERS_EXCLUDED_FROM_SNAPSHOTS = frozenset({ABLETON_BACKUP_FOLDER_NAME, HISTORY_STORE_FOLDER_NAME})
