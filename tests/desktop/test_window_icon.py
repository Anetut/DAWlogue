import struct

import pytest

from redawnance.desktop.window_icon import window_icon_path

PNG_SIGNATURE = b"\x89PNG\r\n\x1a\n"


@pytest.mark.parametrize(
    ("platform", "file_name"),
    [
        pytest.param("win32", "redawnance.ico", id="windows"),
        pytest.param("darwin", "redawnance.png", id="macos"),
        pytest.param("linux", "redawnance.png", id="linux"),
    ],
)
def test_each_system_gets_an_icon_file_it_can_read(platform: str, file_name: str) -> None:
    path = window_icon_path(platform)
    assert path.name == file_name
    assert path.is_file()


def test_the_png_icon_is_a_png() -> None:
    assert window_icon_path("linux").read_bytes().startswith(PNG_SIGNATURE)


def test_the_ico_icon_holds_small_and_large_sizes() -> None:
    data = window_icon_path("win32").read_bytes()
    reserved, kind, count = struct.unpack_from("<HHH", data)
    widths = {data[6 + 16 * index] or 256 for index in range(count)}
    assert (reserved, kind) == (0, 1)
    assert {16, 32, 256} <= widths
