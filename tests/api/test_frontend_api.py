import json
import unittest

from ableton_vcs import __version__
from ableton_vcs.api.frontend_api import FrontendApi


class GetAppInfoTests(unittest.TestCase):
    def test_returns_name_and_version(self) -> None:
        app_info = FrontendApi().get_app_info()
        self.assertEqual(app_info["version"], __version__)
        self.assertTrue(app_info["name"])

    def test_result_is_json_serializable(self) -> None:
        json.dumps(FrontendApi().get_app_info())


if __name__ == "__main__":
    unittest.main()
