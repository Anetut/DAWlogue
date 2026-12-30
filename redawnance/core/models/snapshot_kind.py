"""What a snapshot is: a version the user named, or one the app kept by itself."""

from enum import StrEnum


class SnapshotKind(StrEnum):
    VERSION = "version"  # saved and named by the user ("Save snapshot")
    # Changes not in a snapshot yet, kept as a version before a restore (when saves are not kept).
    AUTOMATIC = "automatic"
    SAVE = "save"  # kept by itself when the set was saved in the DAW; no label until named
    STARTING_POINT = "starting_point"  # the project as it was when the app first opened it
