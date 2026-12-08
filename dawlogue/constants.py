"""Names and values shared across layers."""

APP_NAME = "DAWlogue"
APP_SETTINGS_FOLDER_NAME = "DAWlogue"

HISTORY_STORE_FOLDER_NAME = ".dawlogue"
SNAPSHOTS_FOLDER_NAME = "snapshots"
BLOBS_FOLDER_NAME = "objects"
REPOSITORY_STATE_FILE_NAME = "state.json"
HASH_CACHE_FILE_NAME = "hash-cache.json"
PROJECT_LOCK_FILE_NAME = "open.lock"  # held while a DAWlogue window has the project open
APP_SETTINGS_FILE_NAME = "settings.json"
LOG_FOLDER_NAME = "logs"  # next to settings.json
LOG_FILE_NAME = "dawlogue.log"
MAXIMUM_RECENT_PROJECTS = 10  # in the project switcher

HISTORY_SCHEMA_VERSION = 1

ABLETON_SET_EXTENSION = ".als"
ABLETON_BACKUP_FOLDER_NAME = "Backup"

# Never copied into snapshots: Ableton's own auto-backups and our history store.
FOLDERS_EXCLUDED_FROM_SNAPSHOTS = frozenset({ABLETON_BACKUP_FOLDER_NAME, HISTORY_STORE_FOLDER_NAME})
# .asd files are Ableton's waveform/warp analysis cache; Live regenerates them when missing.
FILE_SUFFIXES_EXCLUDED_FROM_SNAPSHOTS = frozenset({".asd"})
FILE_NAMES_EXCLUDED_FROM_SNAPSHOTS = frozenset({"desktop.ini", "thumbs.db", ".ds_store"})

PREVIEW_AUDIO_SUFFIXES = frozenset({".wav", ".mp3", ".flac", ".ogg", ".aif", ".aiff", ".m4a"})

# "Report a problem": where reports go. A throwaway inbox for the test group; change it only here.
PROBLEM_REPORT_EMAIL = "test.testovicit@gmail.com"
PROBLEM_REPORT_IMAGE_SUFFIXES = frozenset({".png", ".jpg", ".jpeg", ".gif", ".webp", ".bmp"})
# Most email services refuse attachments over about 25 MB; warn a little before that.
PROBLEM_REPORT_EMAIL_SIZE_LIMIT_BYTES = 20 * 1024 * 1024
