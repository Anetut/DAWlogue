import logging
import urllib.error
import urllib.request
from collections.abc import Iterator
from pathlib import Path

import pytest

from redawnance.desktop.preview_media_server import (
    PreviewMediaServer,
    _parse_range,
    _stream_file_range,
)
from redawnance.errors import PreviewError

PREVIEW_CONTENT = b"0123456789"


@pytest.mark.parametrize(
    ("range_header", "expected"),
    [
        pytest.param(None, (0, 99), id="no header means whole file"),
        pytest.param("bytes=10-", (10, 99), id="open-ended"),
        pytest.param("bytes=-20", (80, 99), id="last 20 bytes"),
        pytest.param("bytes=90-500", (90, 99), id="end clamped to file size"),
        pytest.param("bytes=200-", None, id="starts after the end"),
        pytest.param("lines=1-2", None, id="unknown unit"),
    ],
)
def test_parse_range(range_header: str | None, expected: tuple[int, int] | None) -> None:
    assert _parse_range(range_header, 100) == expected


@pytest.fixture
def server(tmp_path: Path) -> Iterator[PreviewMediaServer]:
    audio_path = tmp_path / "blob"
    audio_path.write_bytes(PREVIEW_CONTENT)

    def resolve(snapshot_id: str) -> tuple[Path, str]:
        if snapshot_id != "snap-1":
            raise PreviewError("no preview")
        return audio_path, "mix.wav"

    preview_server = PreviewMediaServer(resolve)
    preview_server.start()
    yield preview_server
    preview_server.stop()


def test_serves_whole_file_with_audio_type(server: PreviewMediaServer) -> None:
    with urllib.request.urlopen(server.url_for("snap-1", "v")) as response:
        assert response.read() == PREVIEW_CONTENT
        assert "audio" in response.headers["Content-Type"]


def test_serves_requested_byte_range(server: PreviewMediaServer) -> None:
    request = urllib.request.Request(server.url_for("snap-1", "v"), headers={"Range": "bytes=2-4"})
    with urllib.request.urlopen(request) as response:
        assert response.status == 206
        assert response.read() == b"234"
        assert response.headers["Content-Range"] == "bytes 2-4/10"


def test_unknown_snapshot_is_not_found(server: PreviewMediaServer) -> None:
    with pytest.raises(urllib.error.HTTPError) as error:
        urllib.request.urlopen(server.url_for("other", "v"))
    error.value.close()
    assert error.value.code == 404


def test_wrong_token_is_not_found(server: PreviewMediaServer) -> None:
    port = server.url_for("snap-1", "v").split("127.0.0.1:")[1].split("/")[0]
    with pytest.raises(urllib.error.HTTPError) as error:
        urllib.request.urlopen(f"http://127.0.0.1:{port}/wrong-token/snap-1")
    error.value.close()
    assert error.value.code == 404


@pytest.mark.parametrize(
    "hang_up",
    [
        pytest.param(ConnectionAbortedError, id="Windows"),
        pytest.param(ConnectionResetError, id="reset"),
        pytest.param(BrokenPipeError, id="broken pipe"),
    ],
)
def test_a_player_hanging_up_mid_stream_is_not_an_error(
    tmp_path: Path, hang_up: type[ConnectionError]
) -> None:
    audio_path = tmp_path / "blob"
    audio_path.write_bytes(PREVIEW_CONTENT)
    written: list[bytes] = []

    def write(chunk: bytes) -> None:
        written.append(chunk)
        raise hang_up

    _stream_file_range(audio_path, 0, len(PREVIEW_CONTENT) - 1, write)
    assert written == [PREVIEW_CONTENT]  # it stopped after the first chunk


def test_an_unexpected_request_failure_goes_to_the_app_log(
    tmp_path: Path, caplog: pytest.LogCaptureFixture
) -> None:
    def resolve(snapshot_id: str) -> tuple[Path, str]:
        raise RuntimeError("bug while finding the preview")

    preview_server = PreviewMediaServer(resolve)
    preview_server.start()
    try:
        # The server hangs up without an answer: Windows reports that as RemoteDisconnected,
        # Linux and macOS may report a reset instead. Both are ConnectionErrors.
        with caplog.at_level(logging.ERROR), pytest.raises(ConnectionError):
            urllib.request.urlopen(preview_server.url_for("snap-1", "v"))
    finally:
        preview_server.stop()
    [record] = caplog.records
    assert record.getMessage().startswith("Preview request from")
    assert isinstance(record.exc_info, tuple)  # the traceback was logged with it
    assert "bug while finding the preview" in str(record.exc_info[1])
