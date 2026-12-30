import sys

import pytest

from redawnance.core.history_record_rules import (
    is_blob_hash,
    is_in_a_history_folder,
    is_plain_file_name,
    is_project_file_path,
)
from tests.builders.files import fake_blob_hash


@pytest.mark.parametrize(
    "path",
    [
        pytest.param("Song.als", id="a set"),
        pytest.param("Samples/Imported/kick.wav", id="a nested sample"),
        pytest.param("Samples/..kick.wav", id="dots inside a name"),
        pytest.param("Exports/Song mix.wav", id="spaces"),
    ],
)
def test_a_path_inside_the_project_is_accepted(path: str) -> None:
    assert is_project_file_path(path)


@pytest.mark.parametrize(
    "path",
    [
        pytest.param("", id="empty"),
        pytest.param("../outside.wav", id="parent folder"),
        pytest.param("Samples/../../outside.wav", id="parent folder further in"),
        pytest.param("/etc/passwd", id="absolute POSIX"),
        pytest.param("Samples//kick.wav", id="empty part"),
        pytest.param("./Song.als", id="current folder"),
        pytest.param(".redawnance/state.json", id="the history store"),
        pytest.param(".REDAWNANCE/state.json", id="the history store in another case"),
    ],
)
def test_a_path_leading_out_of_the_project_or_into_the_history_is_refused(path: str) -> None:
    assert not is_project_file_path(path)


@pytest.mark.parametrize(
    "path",
    [
        pytest.param(r"Samples\..\..\x.wav", id="backslashes"),
        pytest.param("C:/Windows/evil.dll", id="drive"),
        pytest.param("C:evil.dll", id="drive-relative"),
    ],
)
def test_backslashes_and_drives_that_lead_out_are_refused_on_windows(path: str) -> None:
    # Elsewhere a backslash or a colon is just a character of a file name.
    assert is_project_file_path(path) is (sys.platform != "win32")


def test_only_a_sha256_in_lowercase_hex_is_a_blob_hash() -> None:
    blob_hash = fake_blob_hash("kick")
    assert is_blob_hash(blob_hash)
    assert not is_blob_hash(blob_hash.upper())
    assert not is_blob_hash(blob_hash[:-1])
    assert not is_blob_hash("../../" + blob_hash[6:])


@pytest.mark.parametrize(
    ("name", "is_plain"),
    [
        pytest.param("20260101T120000-ab12cd", True, id="a snapshot id"),
        pytest.param("mix v2.wav", True, id="a file name"),
        pytest.param("..", False, id="parent folder"),
        pytest.param("", False, id="empty"),
        pytest.param("../state", False, id="with a slash"),
        pytest.param(r"..\state", False, id="with a backslash"),
    ],
)
def test_a_plain_file_name_has_no_folder_part(name: str, is_plain: bool) -> None:
    assert is_plain_file_name(name) is is_plain


@pytest.mark.parametrize(
    ("path", "is_in_one"),
    [
        pytest.param("Ideas/Song Project/.redawnance/state.json", True, id="a nested project's"),
        pytest.param("A/B/C/.REDAWNANCE/objects/ab/cd", True, id="deeper, another case"),
        pytest.param("Ideas/Song Project/Song.als", False, id="a nested project's set"),
        pytest.param("Samples/.redawnance notes.txt", False, id="only a name that starts the same"),
    ],
)
def test_a_path_in_a_history_folder_is_found_at_any_depth(path: str, is_in_one: bool) -> None:
    assert is_in_a_history_folder(path) is is_in_one


def test_a_backslash_separates_folders_only_where_the_system_says_so() -> None:
    # On Windows a history folder behind backslashes is found; on macOS and Linux a backslash is
    # a letter of the file name, and such a file is the song's like any other.
    is_windows = sys.platform == "win32"
    assert is_in_a_history_folder(r"Ideas\Song Project\.redawnance\state.json") is is_windows
    assert is_in_a_history_folder(r"Ideas/Song Project\.REDAWNANCE\objects/ab/cd") is is_windows
    assert is_in_a_history_folder(r"Ideas/Song Project/.redawnance/state.json")  # always


def test_on_windows_a_path_with_backslashes_is_refused_since_the_app_writes_slashes() -> None:
    # On Windows they separate folders that the path rules (which read "/") wouldn't see.
    inner_history = r"Ideas\Song Project\.redawnance\state.json"
    assert is_project_file_path(inner_history) is (sys.platform != "win32")
    assert is_project_file_path(r"Samples\kick.wav") is (sys.platform != "win32")
