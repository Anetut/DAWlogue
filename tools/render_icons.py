"""Render the app icon (frontend/public/icon.svg) into the files the desktop window uses.

    python -m tools.render_icons

Writes redawnance/desktop/icons/redawnance.png (macOS and Linux) and redawnance.ico (Windows,
several sizes). Run it on Windows after changing icon.svg: it draws the SVG with Microsoft
Edge, which every Windows machine has, so no image library is needed.
"""

import struct
import subprocess
import sys
import tempfile
from pathlib import Path

REPOSITORY_ROOT = Path(__file__).resolve().parent.parent
SOURCE_SVG = REPOSITORY_ROOT / "frontend" / "public" / "icon.svg"
ICONS_FOLDER = REPOSITORY_ROOT / "redawnance" / "desktop" / "icons"
PNG_SIZE = 256
ICO_SIZES = (16, 24, 32, 48, 64, 256)
EDGE_PATHS = (
    Path("C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe"),
    Path("C:/Program Files/Microsoft/Edge/Application/msedge.exe"),
)


def main() -> None:
    edge = next((path for path in EDGE_PATHS if path.is_file()), None)
    if edge is None:
        sys.exit("Microsoft Edge was not found; run this on Windows.")
    ICONS_FOLDER.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory() as temporary:
        pngs = {size: render_png(edge, size, Path(temporary)) for size in ICO_SIZES}
    (ICONS_FOLDER / "redawnance.png").write_bytes(pngs[PNG_SIZE])
    (ICONS_FOLDER / "redawnance.ico").write_bytes(pack_ico(pngs))
    print(f"Wrote redawnance.png and redawnance.ico to {ICONS_FOLDER}")


def render_png(edge: Path, size: int, folder: Path) -> bytes:
    """A transparent square screenshot of the SVG, `size` pixels wide."""
    page = folder / f"icon-{size}.html"
    page.write_text(
        f'<html><body style="margin:0"><img src="{SOURCE_SVG.as_uri()}" '
        f'width="{size}" height="{size}" style="display:block"></body></html>',
        encoding="utf-8",
    )
    screenshot = folder / f"icon-{size}.png"
    subprocess.run(
        [
            str(edge),
            "--headless",
            "--disable-gpu",
            "--hide-scrollbars",
            "--force-device-scale-factor=1",
            "--default-background-color=00000000",
            f"--window-size={size},{size}",
            f"--screenshot={screenshot}",
            page.as_uri(),
        ],
        check=True,
        capture_output=True,
    )
    return screenshot.read_bytes()


def pack_ico(pngs: dict[int, bytes]) -> bytes:
    """An .ico holding each PNG as is (Windows Vista and later read PNG entries)."""
    header = struct.pack("<HHH", 0, 1, len(pngs))
    offset = len(header) + 16 * len(pngs)
    entries, images = b"", b""
    for size, png in sorted(pngs.items()):
        side = 0 if size >= 256 else size  # 0 means 256 in the .ico format
        entries += struct.pack("<BBBBHHII", side, side, 0, 0, 1, 32, len(png), offset)
        images += png
        offset += len(png)
    return header + entries + images


if __name__ == "__main__":
    main()
