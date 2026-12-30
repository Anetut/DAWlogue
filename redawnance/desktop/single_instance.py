"""One ReDAWnance at a time: starting it again brings back the window of the one already running.

The running one holds a lock on a file in the app data folder (the system lets go of it when the
process ends, even after a crash, so a leftover file never blocks a start) and listens on a
local port, written next to it, for "show". Only this computer can connect: 127.0.0.1.
"""

import contextlib
import logging
import socket
import sys
import threading
from collections.abc import Callable
from pathlib import Path
from typing import BinaryIO

_logger = logging.getLogger(__name__)
_LOCK_FILE_NAME = "instance.lock"
_PORT_FILE_NAME = "instance.port"
_LOCAL_HOST = "127.0.0.1"
_SHOW_REQUEST = b"show\n"
_SHOWN_ANSWER = b"ok\n"
_CONNECT_TIMEOUT_SECONDS = 2.0
_ANSWER_TIMEOUT_SECONDS = 5.0  # the running one may be busy starting
_LISTEN_BACKLOG = 4


class SingleInstance:
    def __init__(self, folder: Path) -> None:
        self._folder = folder
        self._lock_file: BinaryIO | None = None
        self._server: socket.socket | None = None

    def claim(self) -> bool:
        """True when no other ReDAWnance runs: this one is it from now on, until release()."""
        self._folder.mkdir(parents=True, exist_ok=True)
        lock_file = (self._folder / _LOCK_FILE_NAME).open("a+b")
        try:
            _lock(lock_file)
        except OSError:
            lock_file.close()
            return False
        self._lock_file = lock_file
        return True

    def ask_running_one_to_show(self) -> bool:
        """Ask the ReDAWnance already running to bring its window back. False when it can't be
        reached: it may still be starting, or be stuck."""
        try:
            port = int((self._folder / _PORT_FILE_NAME).read_text(encoding="ascii"))
            with socket.create_connection((_LOCAL_HOST, port), _CONNECT_TIMEOUT_SECONDS) as client:
                client.settimeout(_ANSWER_TIMEOUT_SECONDS)
                client.sendall(_SHOW_REQUEST)
                return client.recv(len(_SHOWN_ANSWER)) == _SHOWN_ANSWER
        except (OSError, ValueError):
            return False

    def listen(self, on_show: Callable[[], None]) -> None:
        """Answer "show" from ReDAWnances started later, calling on_show, until release()."""
        server = socket.create_server((_LOCAL_HOST, 0), backlog=_LISTEN_BACKLOG)
        self._server = server
        port = server.getsockname()[1]
        (self._folder / _PORT_FILE_NAME).write_text(str(port), encoding="ascii")
        threading.Thread(
            target=self._answer, args=(server, on_show), name="single-instance", daemon=True
        ).start()

    def release(self) -> None:
        if self._server is not None:
            self._server.close()
            self._server = None
        if self._lock_file is not None:
            with contextlib.suppress(OSError):
                (self._folder / _PORT_FILE_NAME).unlink(missing_ok=True)
            self._lock_file.close()  # closing lets go of the lock
            self._lock_file = None

    def _answer(self, server: socket.socket, on_show: Callable[[], None]) -> None:
        while True:
            try:
                client, _ = server.accept()
            except OSError:
                return  # released
            with client:
                try:
                    client.settimeout(_CONNECT_TIMEOUT_SECONDS)
                    if client.recv(len(_SHOW_REQUEST)) != _SHOW_REQUEST:
                        continue
                    on_show()
                    client.sendall(_SHOWN_ANSWER)
                except OSError:
                    _logger.warning("A second ReDAWnance's request to show went unanswered")


def _lock(file: BinaryIO) -> None:
    """Lock the file's first byte without waiting; OSError when someone else holds it."""
    file.seek(0)
    if sys.platform == "win32":
        import msvcrt

        msvcrt.locking(file.fileno(), msvcrt.LK_NBLCK, 1)
    else:
        import fcntl

        fcntl.flock(file.fileno(), fcntl.LOCK_EX | fcntl.LOCK_NB)
