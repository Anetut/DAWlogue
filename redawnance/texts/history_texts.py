"""Texts about versions: naming, branches, updating, deleting and cleaning up the history."""

from redawnance.constants import APP_NAME


class HistoryTexts:
    def snapshot_not_found(self, snapshot_id: str) -> str:
        return f"Version {snapshot_id} doesn't exist."

    # Branches without a name of their own.
    main_branch_name = "main"

    def branch_from(self, name: str) -> str:
        """`name`: a version's label, or `starting_point_in_text`."""
        return f"branch from {name}"

    branch_from_a_save = "branch from a save"  # only saves came before it

    # How messages name snapshots without a label of their own.
    save_in_text = "the save"
    starting_point_in_text = "the starting point"
    # The starting point as a name on its own, e.g. in a copy's folder name.
    starting_point_name = "Starting point"

    def save_name(self, kept_at: str) -> str:
        """A save in a folder name: `kept_at` is the local date and time, "2026-12-24 14.32"."""
        return f"save {kept_at}"

    # Version names.
    version_name_missing = "Give the version a name."

    def version_name_too_long(self, maximum_length: int) -> str:
        return f"A version name can have at most {maximum_length} characters."

    def version_name_taken(self, label: str) -> str:
        return f"There's already a version named '{label}'."

    # Update this version.
    no_version_to_update_yet = "There's no version to update yet. Save the first one."
    no_version_to_update = "There's no version to update yet."

    def versions_saved_after(self, name: str) -> str:
        return f"{name} can't change: versions were saved after it."

    def update_blocked_by_later_versions(self, label: str) -> str:
        return f"{label} can't change: versions were saved after it. Save a new version instead."

    def update_blocked_by_later_saves(self, label: str) -> str:
        return f"{label} can't change: saves were kept after it. Save a new version instead."

    only_a_save_can_be_named = "This is already a version: only a save can be named as one."
    update_blocked_on_save = "The project is on a save, not a version. Save it as a new version."
    update_blocked_on_starting_point = (
        f"The starting point can't change: it's the project as {APP_NAME} first found it. Save a "
        "new version."
    )

    def nothing_changed_since(self, name: str) -> str:
        return f"Nothing changed on disk since {name}."

    def not_updated(self, label: str) -> str:
        return f"{label} wasn't updated, so there's nothing to undo."

    # Deleting and cleaning up.
    current_version_cannot_be_deleted = (
        "Your project is on this version, so it can't be deleted. Restore another version first."
    )
    current_version_among_them = (
        "Your project is on one of these versions, so they can't be deleted. Restore another "
        "version first."
    )
    cleanup_blocked = (
        "Nothing was removed: some versions couldn't be read, and they may still need these files."
    )

    def kept_before_restoring_note(self, restored_name: str) -> str:
        """The note of the save (or automatic version) kept before restoring over changes not
        kept yet."""
        return f"Kept before restoring {restored_name}"
