import pytest

from ableton_vcs.core.models.file_manifest import FileEntry, FileManifest


def test_compare_detects_added_removed_and_modified_files() -> None:
    older = FileManifest({"a.wav": FileEntry("1", 10), "b.wav": FileEntry("2", 10)})
    newer = FileManifest({"a.wav": FileEntry("9", 10), "c.wav": FileEntry("3", 10)})
    changes = newer.compare_to(older)
    assert changes.added == ("c.wav",)
    assert changes.removed == ("b.wav",)
    assert changes.modified == ("a.wav",)


def test_manifest_cannot_be_mutated() -> None:
    manifest = FileManifest({"a.wav": FileEntry("1", 10)})
    with pytest.raises(TypeError):
        manifest.entries["b.wav"] = FileEntry("2", 1)  # type: ignore[index]
