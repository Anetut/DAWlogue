import json

from ableton_vcs import __version__
from ableton_vcs.api.frontend_api import FrontendApi


def test_app_info_has_name_and_version() -> None:
    app_info = FrontendApi().get_app_info()
    assert app_info["version"] == __version__
    assert app_info["name"]


def test_app_info_is_json_serializable() -> None:
    json.dumps(FrontendApi().get_app_info())
