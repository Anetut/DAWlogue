"""Smoke tests: every layer imports cleanly and respects the dependency direction."""

import ast
import unittest
from pathlib import Path

PACKAGE_ROOT = Path(__file__).resolve().parent.parent / "ableton_vcs"

# Each layer may import only from the layers listed here (plus shared constants/errors).
ALLOWED_LAYER_IMPORTS = {
    "domain": set(),
    "als": {"domain"},
    "storage": {"domain"},
    "services": {"domain", "als", "storage"},
    "api": {"domain", "services"},
    "desktop": {"api"},
}


def _imported_layers(module_path: Path) -> set[str]:
    tree = ast.parse(module_path.read_text(encoding="utf-8"))
    imported_modules = [
        node.module for node in ast.walk(tree) if isinstance(node, ast.ImportFrom) and node.module
    ] + [alias.name for node in ast.walk(tree) if isinstance(node, ast.Import) for alias in node.names]
    return {
        name.split(".")[1]
        for name in imported_modules
        if name.startswith("ableton_vcs.") and name.split(".")[1] in ALLOWED_LAYER_IMPORTS
    }


class LayerDependencyTests(unittest.TestCase):
    def test_layers_only_import_from_lower_layers(self) -> None:
        for layer, allowed_layers in ALLOWED_LAYER_IMPORTS.items():
            for module_path in (PACKAGE_ROOT / layer).rglob("*.py"):
                forbidden = _imported_layers(module_path) - allowed_layers - {layer}
                with self.subTest(module=str(module_path.relative_to(PACKAGE_ROOT))):
                    self.assertFalse(forbidden, f"imports forbidden layers: {sorted(forbidden)}")

    def test_entry_point_imports(self) -> None:
        import ableton_vcs.__main__  # noqa: F401


if __name__ == "__main__":
    unittest.main()
