"""Find the audio files a Live Set uses.

Only `<SampleRef><FileRef>` points at audio; other `<FileRef>`s in a set point at presets or at the
original of a consolidated clip, so they are ignored.

Samples inside the project are returned as project-relative paths ("Samples/Recorded/take.wav"),
so a project that is moved or copied keeps the same sample paths. Samples elsewhere are returned as
absolute paths. Ableton marks the difference with `RelativePathType`.

Samples from Ableton's own library (Core Library, built-in content) are installed with Live, so they
count as used samples but never as "external" ones that a project could lose.

Samples in a "Samples/Processed/Consolidate" folder are ones Live rendered with Consolidate.
"""

import re
import xml.etree.ElementTree as ElementTree

# Ableton's RelativePathType values, as seen in real Live 10 and Live 12 sets.
_RELATIVE_TO_PROJECT = "3"
_ABLETON_LIBRARY = frozenset({"5", "7"})  # 5: Core Library, 7: built-in content (Resources/Builtin)
_WINDOWS_ABSOLUTE_PATH = re.compile(r"^[A-Za-z]:\\")
# Where Consolidate (Ctrl+J) writes its renders: in this project, or (absolute) in another one.
_CONSOLIDATE_FOLDER = "samples/processed/consolidate/"


def find_sample_paths(ableton_root: ElementTree.Element) -> list[str]:
    """Return the sorted, de-duplicated paths of all samples the set uses."""
    return _collect_paths(ableton_root, include_project_and_library=True)


def find_external_sample_paths(ableton_root: ElementTree.Element) -> list[str]:
    """Samples stored outside both the project folder and Ableton's own library."""
    return _collect_paths(ableton_root, include_project_and_library=False)


def _collect_paths(
    ableton_root: ElementTree.Element, include_project_and_library: bool
) -> list[str]:
    paths = {
        path
        for file_reference in ableton_root.iterfind(".//SampleRef/FileRef")
        if (include_project_and_library or _is_external(file_reference))
        and (path := _read_sample_path(file_reference))
    }
    return sorted(paths)


def find_rendered_sample_paths(sample_paths: list[str]) -> list[str]:
    """The samples among `sample_paths` that Live rendered with Consolidate."""
    return [path for path in sample_paths if _is_in_consolidate_folder(path)]


def read_clip_sample_path(clip: ElementTree.Element) -> str | None:
    """The sample an audio clip plays, written as in find_sample_paths."""
    file_reference = clip.find("SampleRef/FileRef")
    return _read_sample_path(file_reference) if file_reference is not None else None


def _is_in_consolidate_folder(sample_path: str) -> bool:
    return _CONSOLIDATE_FOLDER in sample_path.replace("\\", "/").lower()


def _is_external(file_reference: ElementTree.Element) -> bool:
    path_type = _read_value(file_reference, "RelativePathType")
    if path_type == _RELATIVE_TO_PROJECT or path_type in _ABLETON_LIBRARY:
        return False
    return _read_absolute_path(file_reference) is not None


def _read_sample_path(file_reference: ElementTree.Element) -> str | None:
    if _read_value(file_reference, "RelativePathType") == _RELATIVE_TO_PROJECT:
        return _read_project_relative_path(file_reference)
    return _read_absolute_path(file_reference) or _read_project_relative_path(file_reference)


def _read_project_relative_path(file_reference: ElementTree.Element) -> str | None:
    return (
        _read_value(file_reference, "RelativePath")  # Live 11+: one attribute
        or _read_relative_path_elements(file_reference)  # Live 10: one element per folder
    )


def _read_absolute_path(file_reference: ElementTree.Element) -> str | None:
    return (
        _read_value(file_reference, "Path")  # Live 11+
        or _decode_windows_path_data(file_reference)  # Live 10 on Windows
    )


def _read_relative_path_elements(file_reference: ElementTree.Element) -> str | None:
    file_name = _read_value(file_reference, "Name")
    if file_name is None:
        return None
    folders = [
        element.get("Dir", "")
        for element in file_reference.iterfind("RelativePath/RelativePathElement")
    ]
    return "/".join([*folders, file_name])


def _decode_windows_path_data(file_reference: ElementTree.Element) -> str | None:
    """Live 10 stores the absolute path as hex-encoded UTF-16 text in <Data> (on Windows)."""
    data_element = file_reference.find("Data")
    if data_element is None or not data_element.text:
        return None
    try:
        decoded = bytes.fromhex("".join(data_element.text.split())).decode("utf-16-le")
    except (ValueError, UnicodeDecodeError):
        return None  # e.g. a macOS alias record, which is binary, not text
    path = decoded.rstrip("\x00")
    return path.replace("\\", "/") if _WINDOWS_ABSOLUTE_PATH.match(path) else None


def _read_value(file_reference: ElementTree.Element, tag: str) -> str | None:
    element = file_reference.find(tag)
    return (element.get("Value") or None) if element is not None else None
