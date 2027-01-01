"""Names and values shared across layers."""

APP_NAME = "ReDAWnance"
APP_SETTINGS_FOLDER_NAME = "ReDAWnance"

HISTORY_STORE_FOLDER_NAME = ".redawnance"
SNAPSHOTS_FOLDER_NAME = "snapshots"
BLOBS_FOLDER_NAME = "objects"
INCOMING_FOLDER_NAME = "incoming"  # in objects/: a copy on its way in, until it has its hash
REPOSITORY_STATE_FILE_NAME = "state.json"
HASH_CACHE_FILE_NAME = "hash-cache.json"
PROJECT_LOCK_FILE_NAME = "open.lock"  # held while a ReDAWnance window has the project open
HISTORY_START_MARKER_FILE_NAME = "starting"  # there while a history starts (starting_point.py)
APP_SETTINGS_FILE_NAME = "settings.json"
LOG_FOLDER_NAME = "logs"  # next to settings.json
LOG_FILE_NAME = "redawnance.log"
MAXIMUM_RECENT_PROJECTS = 10  # in the project switcher
MAXIMUM_KNOWN_PROJECTS = 500  # every project ever opened, for Find projects

HISTORY_SCHEMA_VERSION = 2
# Never filled by a copy into the history (services/project/disk_space.py): the DAW must still
# be able to save the set, and the system and other programs to write.
SPACE_LEFT_FREE_BYTES = 1024**3  # 1 GB

# Never copied into snapshots, whatever the DAW (each DAW adds its own: core.daw.DawFormat).
FILE_NAMES_EXCLUDED_FROM_SNAPSHOTS = frozenset({"desktop.ini", "thumbs.db", ".ds_store"})
# The app's own files while it writes (storage/files/): hidden, named ".<file>.<random><suffix>".
PARTIAL_FILE_SUFFIX = ".partial"  # a new file not in its place yet
REPLACED_FILE_SUFFIX = ".replaced"  # an old file moved aside while a restore swaps files in

PREVIEW_AUDIO_SUFFIXES = frozenset({".wav", ".mp3", ".flac", ".ogg", ".aif", ".aiff", ".m4a"})
AUDIO_FILE_SUFFIXES = PREVIEW_AUDIO_SUFFIXES  # what "Unused audio" looks at in a project

# "Report a problem": where reports go. A throwaway inbox for the test group; change it only here.
PROBLEM_REPORT_EMAIL = "test.testovicit@gmail.com"
PROBLEM_REPORT_IMAGE_SUFFIXES = frozenset({".png", ".jpg", ".jpeg", ".gif", ".webp", ".bmp"})
# Most email services refuse attachments over about 25 MB; warn a little before that.
PROBLEM_REPORT_EMAIL_SIZE_LIMIT_BYTES = 20 * 1024 * 1024
