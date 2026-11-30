"""Decide which URL the app window loads: the built frontend, or the Vite dev server."""

from pathlib import Path

from ableton_vcs.errors import FrontendNotBuiltError

BUILT_FRONTEND_INDEX = Path(__file__).resolve().parent.parent / "web" / "index.html"
VITE_DEV_SERVER_URL = "http://localhost:5173"


def resolve_frontend_url(use_dev_server: bool) -> str:
    """Return the dev server URL in dev mode, otherwise the path to the built index.html."""
    if use_dev_server:
        return VITE_DEV_SERVER_URL
    if not BUILT_FRONTEND_INDEX.is_file():
        raise FrontendNotBuiltError(
            "The frontend has not been built yet. Run `npm run build` inside `frontend/`, "
            "or start with `--dev` while `npm run dev` is running."
        )
    return str(BUILT_FRONTEND_INDEX)
