# PyInstaller recipe for the app people install; tools/build_app.py runs it.
# It packages packaging/launcher.py with everything it imports into dist/DAWlogue/, plus the files
# the app reads at runtime that PyInstaller cannot find by following imports.

import sys
from pathlib import Path

REPOSITORY_ROOT = Path(SPECPATH).parent  # noqa: F821 (SPECPATH is set by PyInstaller)

# (source, folder inside the app): the built window (dawlogue/web) and the window icons.
APP_DATA = [
    (str(REPOSITORY_ROOT / "dawlogue" / "web"), "dawlogue/web"),
    (str(REPOSITORY_ROOT / "dawlogue" / "desktop" / "icons"), "dawlogue/desktop/icons"),
]
APP_ICON = str(REPOSITORY_ROOT / "dawlogue" / "desktop" / "icons" / "dawlogue.ico")

analysis = Analysis(  # noqa: F821
    [str(REPOSITORY_ROOT / "packaging" / "launcher.py")],
    pathex=[str(REPOSITORY_ROOT)],
    datas=APP_DATA,
)
python_archive = PYZ(analysis.pure)  # noqa: F821

app_executable = EXE(  # noqa: F821
    python_archive,
    analysis.scripts,
    exclude_binaries=True,  # one folder (dist/DAWlogue/), which starts faster than a single file
    name="DAWlogue",
    console=False,  # no console window behind the app
    icon=APP_ICON if sys.platform == "win32" else None,
)

COLLECT(  # noqa: F821
    app_executable,
    analysis.binaries,
    analysis.datas,
    name="DAWlogue",
)
