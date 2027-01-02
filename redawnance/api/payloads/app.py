"""The app itself: its name and version, the window layout, the user's preferences.

Mirrored in frontend/src/app/backend/<area>/models/. Keys are camelCase: the
JavaScript wire format.
"""

from typing import TypedDict


class AppInfo(TypedDict):
    name: str
    version: str
    fileManagerName: str  # "Explorer", "Finder" or "file manager", for "Show in Explorer"


class LayoutPayload(TypedDict):
    isDetailsPanelCollapsed: bool
    isTourOffered: bool  # the start screen offers the tour, until it is taken or turned down


class PreferencesPayload(TypedDict):
    """The user's preferences, the same for every project, as the Settings window shows them."""

    keepsEverySave: bool  # a save is kept each time the set is saved in the DAW
    followsDaw: bool  # the window follows the project open in the DAW
    startsAtLogin: bool | None  # ReDAWnance starts when the user logs in; None: not offered here
    keepsRunningWhenClosed: bool | None  # closing leaves it in the tray; None: no tray here
    attachesExports: bool  # a mix exported into the project is attached to its version
    defaultExportFolder: str  # where mixes go in projects without a choice of their own
    defaultExportFolderIsInProject: bool  # True: a folder inside each project ("Exports")
    # When the DAW's set has had unsaved changes for a while; None: not offered on this system.
    remindsOfUnsavedChanges: bool | None  # a notification, again after each such time
    savesUnsavedChanges: bool | None  # save for the user when they pause (experimental)
    unsavedChangesMinutes: int  # after how long, from unsavedChangesMinutesLeast to ...Most
    unsavedChangesMinutesLeast: int
    unsavedChangesMinutesMost: int


class PreferencesChanges(TypedDict, total=False):
    """Only the preferences to change; the others stay as they are."""

    keepsEverySave: bool
    followsDaw: bool
    startsAtLogin: bool
    keepsRunningWhenClosed: bool
    attachesExports: bool
    remindsOfUnsavedChanges: bool
    savesUnsavedChanges: bool
    unsavedChangesMinutes: int
