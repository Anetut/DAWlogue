"""Tiny localhost HTTP server that streams snapshot audio previews to the web view's <audio>.

Passing audio through the JavaScript bridge would mean base64-encoding whole WAV files; serving
them over HTTP lets the browser stream and seek (via Range requests) instead. The server only
listens on 127.0.0.1 and every URL contains a random token, so other local programs and web
pages can't enumerate previews.
"""

import logging
import mimetypes
import re
import secrets
import sys
import threading
from collections.abc import Callable
from http import HTTPStatus
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from socket import socket
from urllib.parse import quote, unquote, urlparse

from redawnance.errors import RedawnanceError

PreviewFileResolver = Callable[[str], tuple[Path, str]]  # snapshot id → (stored file, file name)

_LOCALHOST = "127.0.0.1"
_STREAM_CHUNK_SIZE_BYTES = 256 * 1024
_RANGE_HEADER_PATTERN = re.compile(r"bytes=(\d*)-(\d*)")
_FALLBACK_CONTENT_TYPE = "application/octet-stream"

_logger = logging.getLogger(__name__)


class PreviewMediaServer:
    def __init__(self, resolve_preview_file: PreviewFileResolver) -> None:
        self._token = secrets.token_urlsafe(16)
        self._server = _LoggingHttpServer(
            (_LOCALHOST, 0), _build_handler(self._token, resolve_preview_file)
        )
        self._server.daemon_threads = True

    def start(self) -> None:
        threading.Thread(target=self._server.serve_forever, daemon=True).start()

    def stop(self) -> None:
        self._server.shutdown()  # stop the request loop
        self._server.server_close()  # release the listening socket

    def url_for(self, snapshot_id: str, version: str) -> str:
        """`version` changes with each newly attached preview, defeating stale browser caches."""
        port = self._server.server_address[1]
        return f"http://{_LOCALHOST}:{port}/{self._token}/{quote(snapshot_id)}?v={quote(version)}"


class _LoggingHttpServer(ThreadingHTTPServer):
    """Writes a failed request to the app log. The standard server prints it to the console,
    which the packaged app does not have, so the error would be lost (and missing from reports)."""

    def handle_error(self, request: socket | tuple[bytes, socket], client_address: object) -> None:
        if isinstance(sys.exc_info()[1], ConnectionError):
            return  # the player hung up: a normal part of seeking, not a failure
        _logger.exception("Preview request from %s failed", client_address)


def _build_handler(
    token: str, resolve_preview_file: PreviewFileResolver
) -> type[BaseHTTPRequestHandler]:
    class PreviewRequestHandler(BaseHTTPRequestHandler):
        def do_GET(self) -> None:
            self._serve(include_body=True)

        def do_HEAD(self) -> None:
            self._serve(include_body=False)

        def log_message(self, format: str, *args: object) -> None:  # noqa: A002 - stdlib signature
            pass  # keep the console quiet

        def _serve(self, include_body: bool) -> None:
            preview = self._resolve_requested_preview()
            if preview is None:
                self.send_error(HTTPStatus.NOT_FOUND)
                return
            stored_path, file_name = preview
            file_size = stored_path.stat().st_size
            byte_range = _parse_range(self.headers.get("Range"), file_size)
            if byte_range is None:
                self.send_error(HTTPStatus.REQUESTED_RANGE_NOT_SATISFIABLE)
                return
            first_byte, last_byte = byte_range
            is_partial = self.headers.get("Range") is not None
            self._send_headers(file_name, file_size, first_byte, last_byte, is_partial)
            if include_body:
                _stream_file_range(stored_path, first_byte, last_byte, self.wfile.write)

        def _resolve_requested_preview(self) -> tuple[Path, str] | None:
            path_parts = urlparse(self.path).path.strip("/").split("/")
            if len(path_parts) != 2 or not secrets.compare_digest(path_parts[0], token):
                return None
            try:
                return resolve_preview_file(unquote(path_parts[1]))
            except (RedawnanceError, OSError):
                return None  # unknown snapshot, no preview, or no open project → 404

        def _send_headers(
            self, file_name: str, file_size: int, first_byte: int, last_byte: int, is_partial: bool
        ) -> None:
            self.send_response(HTTPStatus.PARTIAL_CONTENT if is_partial else HTTPStatus.OK)
            content_type = mimetypes.guess_type(file_name)[0] or _FALLBACK_CONTENT_TYPE
            self.send_header("Content-Type", content_type)
            self.send_header("Accept-Ranges", "bytes")
            self.send_header("Content-Length", str(last_byte - first_byte + 1))
            if is_partial:
                self.send_header("Content-Range", f"bytes {first_byte}-{last_byte}/{file_size}")
            self.end_headers()

    return PreviewRequestHandler


def _parse_range(range_header: str | None, file_size: int) -> tuple[int, int] | None:
    """Return the inclusive byte range to send, or None if the requested range is invalid."""
    if range_header is None:
        return 0, file_size - 1
    match = _RANGE_HEADER_PATTERN.fullmatch(range_header.strip())
    if match is None:
        return None
    start_text, end_text = match.groups()
    if not start_text:  # "bytes=-500" means the last 500 bytes
        suffix_length = int(end_text or 0)
        return (max(file_size - suffix_length, 0), file_size - 1) if suffix_length else None
    first_byte = int(start_text)
    last_byte = min(int(end_text), file_size - 1) if end_text else file_size - 1
    return (first_byte, last_byte) if first_byte <= last_byte else None


def _stream_file_range(
    path: Path, first_byte: int, last_byte: int, write: Callable[[bytes], object]
) -> None:
    remaining_bytes = last_byte - first_byte + 1
    with path.open("rb") as source:
        source.seek(first_byte)
        while remaining_bytes > 0:
            chunk = source.read(min(_STREAM_CHUNK_SIZE_BYTES, remaining_bytes))
            if not chunk:
                break
            try:
                write(chunk)
            except ConnectionError:
                # The player seeked, paused or switched preview and dropped this request. Windows
                # reports that as ConnectionAbortedError, the others as a reset or broken pipe.
                return
            remaining_bytes -= len(chunk)
