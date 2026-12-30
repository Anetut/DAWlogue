"""Install the Windows installer the build made, start the app once, then uninstall it: the check
that what people download installs, opens its window and goes away cleanly.

    python -m tools.check_installer [dist/ReDAWnance-<version>-Setup.exe]

Everything happens in a temporary folder: the app is installed there and APPDATA points there,
so the app's settings and logs land there too. Because the installer registers itself by its
AppId, a run where ReDAWnance is already installed is refused: uninstalling at the end would take
the real installation's uninstaller entry with it. GitHub runs this after every build of main
(.github/workflows/installer.yml).

The app counts as started once its log says a call from the page finished
(`get_preferences() done in …`): the window opened, the page loaded and reached Python.
"""

import os
import re
import subprocess
import sys
import tempfile
import time
from collections.abc import Callable
from pathlib import Path

from tools.build_app import DIST_FOLDER, app_version

APP_ID = "{19D8C73C-D946-44B9-8D9B-B4A14DFEB889}"  # packaging/redawnance.iss; never changes
UNINSTALL_KEY = rf"Software\Microsoft\Windows\CurrentVersion\Uninstall\{APP_ID}_is1"
SILENT = ["/VERYSILENT", "/SUPPRESSMSGBOXES", "/NORESTART"]
INSTALL_TIMEOUT_SECONDS = 300  # WebView2 may be downloaded while installing
START_TIMEOUT_SECONDS = 120
STAYS_UP_SECONDS = 5  # still running this long after its page loaded: it didn't crash on start
UNINSTALL_TIMEOUT_SECONDS = 120
PAGE_REACHED_PYTHON = re.compile(r"\w+\(.*\) done in ")  # "get_preferences() done in 0.00 s"
LOGGED_FAILURE = re.compile(r" (ERROR|CRITICAL) ")


def main(platform: str = sys.platform) -> None:
    # A parameter, not sys.platform itself, so mypy checking for another system reads on.
    if platform != "win32":
        sys.exit("The installer is for Windows; run this there.")
    if is_installed():
        sys.exit(
            "ReDAWnance is installed on this computer: uninstall it first (see the docstring)."
        )
    installer = Path(sys.argv[1]) if len(sys.argv) > 1 else default_installer()
    with tempfile.TemporaryDirectory(prefix="redawnance-installer-check-") as temporary:
        folder = Path(temporary)
        app = folder / "app"
        try:
            install(installer, app)
            start_once(app / "ReDAWnance.exe", folder / "appdata")
        except BaseException:
            # Before the temporary folder goes: else Windows keeps an entry for an app that is
            # gone, and the next run refuses, finding ReDAWnance "installed".
            _uninstall_after_failure(app)
            raise
        uninstall(app)
    print(f"{installer.name}: installs, starts and uninstalls")


def default_installer() -> Path:
    return DIST_FOLDER / f"ReDAWnance-{app_version()}-Setup.exe"


def install(installer: Path, app_folder: Path) -> Path:
    if not installer.is_file():
        sys.exit(f"No installer at {installer}: build it with `python -m tools.build_app`.")
    _step(f"Installing {installer.name} into {app_folder}")
    command = [str(installer), *SILENT, "/CURRENTUSER", f"/DIR={app_folder}"]
    subprocess.run(command, check=True, timeout=INSTALL_TIMEOUT_SECONDS)
    if not (app_folder / "ReDAWnance.exe").is_file():
        sys.exit("The installer finished, but ReDAWnance.exe is not where it installed to.")
    return app_folder


def start_once(exe: Path, app_data: Path) -> None:
    """Start the app with its own APPDATA, wait until its page reached Python, then stop it."""
    _step("Starting ReDAWnance")
    log_file = app_data / "ReDAWnance" / "logs" / "redawnance.log"
    app = subprocess.Popen([str(exe)], env={**os.environ, "APPDATA": str(app_data)})
    try:
        _wait_until(
            lambda: PAGE_REACHED_PYTHON.search(_read(log_file)) is not None,
            START_TIMEOUT_SECONDS,
            "the page to load and call Python",
            stopped=lambda: app.poll() is not None,
        )
        time.sleep(STAYS_UP_SECONDS)
        if app.poll() is not None:
            _fail(f"ReDAWnance quit by itself (exit code {app.returncode})", log_file)
        if failures := [
            line for line in _read(log_file).splitlines() if LOGGED_FAILURE.search(line)
        ]:
            _fail("ReDAWnance logged errors while starting:\n" + "\n".join(failures), log_file)
    finally:
        # /T: the window's WebView2 processes too.
        subprocess.run(["taskkill", "/PID", str(app.pid), "/T", "/F"], capture_output=True)
        app.wait(timeout=30)


def uninstall(app_folder: Path) -> None:
    _step("Uninstalling")
    uninstallers = sorted(app_folder.glob("unins*.exe"))
    if not uninstallers:
        sys.exit("No uninstaller next to the app.")
    subprocess.run([str(uninstallers[0]), *SILENT], check=True, timeout=UNINSTALL_TIMEOUT_SECONDS)
    # The uninstaller hands over to a copy of itself and returns at once: wait for the files.
    _wait_until(
        lambda: not (app_folder / "ReDAWnance.exe").exists(),
        UNINSTALL_TIMEOUT_SECONDS,
        "the uninstaller to remove ReDAWnance.exe",
    )
    _wait_until(
        lambda: not is_installed(),
        UNINSTALL_TIMEOUT_SECONDS,
        "the uninstaller to remove its entry from Windows' list of apps",
    )


def _uninstall_after_failure(app_folder: Path) -> None:
    """Whatever got installed goes again; the failure that got here stays the one reported."""
    if not is_installed() and not any(app_folder.glob("unins*.exe")):
        return  # the installer never got as far as installing
    try:
        uninstall(app_folder)
    except (SystemExit, subprocess.SubprocessError, OSError) as error:
        print(f"Also could not uninstall after the failure: {error}", file=sys.stderr)


def _wait_until(
    condition: Callable[[], bool],
    seconds: float,
    what: str,
    stopped: Callable[[], bool] = lambda: False,
) -> None:
    deadline = time.monotonic() + seconds
    while time.monotonic() < deadline:
        if condition():
            return
        if stopped():
            sys.exit(f"ReDAWnance quit while waiting for {what}.")
        time.sleep(0.5)
    sys.exit(f"Gave up after {seconds:.0f} s waiting for {what}.")


def _read(log_file: Path) -> str:
    try:
        return log_file.read_text(encoding="utf-8", errors="replace")
    except FileNotFoundError:
        return ""


def _fail(reason: str, log_file: Path) -> None:
    sys.exit(f"{reason}\n--- {log_file.name} ---\n{_read(log_file)}")


def _step(message: str) -> None:
    print(f"> {message}", flush=True)


# Defined per system, so mypy checking on another system skips winreg, which exists only here.
if sys.platform == "win32":
    import winreg

    def is_installed() -> bool:
        """An uninstaller entry for this AppId, for this user or for all users."""
        for root in (winreg.HKEY_CURRENT_USER, winreg.HKEY_LOCAL_MACHINE):
            try:
                winreg.OpenKey(root, UNINSTALL_KEY).Close()
            except FileNotFoundError:
                continue
            return True
        return False

else:

    def is_installed() -> bool:
        return False


if __name__ == "__main__":
    main()
