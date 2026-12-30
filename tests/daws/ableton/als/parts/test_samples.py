"""Sample references in the shapes real sets use (checked against Live 10.1.25 and 12.4.16)."""

import xml.etree.ElementTree as ElementTree

from redawnance.daws.ableton.als.parts.samples import (
    find_external_sample_paths,
    find_rendered_sample_paths,
    find_sample_paths,
)


def as_data_hex(path: str) -> str:
    """Encode a path the way Live 10 stores it in <Data>: UTF-16 text, hex, NUL-terminated."""
    return (path + "\x00").encode("utf-16-le").hex().upper()


def live_10_file_reference(path_type: str, folders: list[str], name: str, absolute: str) -> str:
    elements = "".join(f'<RelativePathElement Dir="{folder}" />' for folder in folders)
    return f"""<FileRef>
        <RelativePathType Value="{path_type}" />
        <RelativePath>{elements}</RelativePath>
        <Name Value="{name}" />
        <Data>{as_data_hex(absolute)}</Data>
    </FileRef>"""


def parse_set(*file_references_in_sample_refs: str, other_xml: str = "") -> ElementTree.Element:
    sample_refs = "".join(f"<SampleRef>{ref}</SampleRef>" for ref in file_references_in_sample_refs)
    return ElementTree.fromstring(f"<Ableton>{sample_refs}{other_xml}</Ableton>")


def sample_paths(*file_references_in_sample_refs: str, other_xml: str = "") -> list[str]:
    return find_sample_paths(parse_set(*file_references_in_sample_refs, other_xml=other_xml))


def live_12_file_reference(path_type: str, relative_path: str, absolute_path: str) -> str:
    return f"""<FileRef>
        <RelativePathType Value="{path_type}" />
        <RelativePath Value="{relative_path}" />
        <Path Value="{absolute_path}" />
    </FileRef>"""


def test_live_10_project_sample_is_project_relative_even_after_the_project_moved() -> None:
    reference = live_10_file_reference(
        "3", ["Samples", "Recorded"], "take 1.wav", r"D:\Old place\Song Project\Samples\take 1.wav"
    )
    assert sample_paths(reference) == ["Samples/Recorded/take 1.wav"]


def test_live_10_external_sample_uses_the_absolute_path_from_data() -> None:
    reference = live_10_file_reference("1", ["..", "Library"], "snare.wav", r"D:\Library\snare.wav")
    assert sample_paths(reference) == ["D:/Library/snare.wav"]


def test_live_11_project_sample_is_project_relative() -> None:
    reference = """<FileRef>
        <RelativePathType Value="3" />
        <RelativePath Value="Samples/Imported/kick.wav" />
        <Path Value="C:/Music/Song Project/Samples/Imported/kick.wav" />
    </FileRef>"""
    assert sample_paths(reference) == ["Samples/Imported/kick.wav"]


def test_live_11_external_sample_uses_the_absolute_path() -> None:
    reference = """<FileRef>
        <RelativePathType Value="1" />
        <RelativePath Value="../../Library/snare.wav" />
        <Path Value="D:/Library/snare.wav" />
    </FileRef>"""
    assert sample_paths(reference) == ["D:/Library/snare.wav"]


def test_preset_and_original_file_references_are_not_samples() -> None:
    preset = live_10_file_reference("5", ["Sounds", "Bass"], "Boom.adg", r"C:\Core\Boom.adg")
    preset_reference = f"<FilePresetRef>{preset}</FilePresetRef>"
    original_reference = f"<OriginalFileRef>{preset}</OriginalFileRef>"
    assert sample_paths(other_xml=preset_reference + original_reference) == []


def test_duplicate_references_are_listed_once() -> None:
    reference = '<FileRef><Path Value="C:/Samples/kick.wav" /></FileRef>'
    assert sample_paths(reference, reference) == ["C:/Samples/kick.wav"]


def test_only_samples_outside_project_and_ableton_library_are_external() -> None:
    root = parse_set(
        live_12_file_reference(
            "3", "Samples/Recorded/take.wav", "C:/Song/Samples/Recorded/take.wav"
        ),
        live_12_file_reference(
            "5", "../Core Library/Piano A0.aif", "C:/ProgramData/Ableton/Core Library/Piano A0.aif"
        ),
        live_12_file_reference(
            "7", "../Builtin/Spring.wav", "C:/ProgramData/Ableton/Builtin/Spring.wav"
        ),
        live_12_file_reference("1", "../../Downloads/snare.wav", "D:/Downloads/snare.wav"),
    )
    assert len(find_sample_paths(root)) == 4  # all are used by the set
    assert find_external_sample_paths(root) == ["D:/Downloads/snare.wav"]


def test_samples_in_the_consolidate_folder_are_rendered_by_live() -> None:
    paths = [
        "Samples/Recorded/take.wav",
        "Samples/Processed/Consolidate/Vox [2026-12-05 101500].wav",
        "C:\\Music\\Other Project\\Samples\\Processed\\Consolidate\\Bass.wav",
    ]
    assert find_rendered_sample_paths(paths) == paths[1:]
