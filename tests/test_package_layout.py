"""Smoke tests: every layer imports cleanly and respects the dependency direction."""

import ast
import importlib
from pathlib import Path

import pytest

PACKAGE_ROOT = Path(__file__).resolve().parent.parent / "ableton_vcs"

# Each layer may import only from the layers listed here (plus shared constants/errors).
ALLOWED_LAYER_IMPORTS = {
    "core": set(),
    "als": {"core"},
    "storage": {"core"},
    "services": {"core", "als", "storage"},
    "api": {"core", "services"},
    # desktop is the composition root: it wires services into the api and the window.
    "desktop": {"api", "services", "core"},
}

LAYERED_MODULES = [
    pytest.param(layer, module_path, id=module_path.relative_to(PACKAGE_ROOT).as_posix())
    for layer in ALLOWED_LAYER_IMPORTS
    for module_path in sorted((PACKAGE_ROOT / layer).rglob("*.py"))
]


def imported_layers(module_path: Path) -> set[str]:
    tree = ast.parse(module_path.read_text(encoding="utf-8"))
    imported_modules = [
        node.module for node in ast.walk(tree) if isinstance(node, ast.ImportFrom) and node.module
    ] + [
        alias.name
        for node in ast.walk(tree)
        if isinstance(node, ast.Import)
        for alias in node.names
    ]
    return {
        name.split(".")[1]
        for name in imported_modules
        if name.startswith("ableton_vcs.") and name.split(".")[1] in ALLOWED_LAYER_IMPORTS
    }


@pytest.mark.parametrize(("layer", "module_path"), LAYERED_MODULES)
def test_module_only_imports_from_lower_layers(layer: str, module_path: Path) -> None:
    forbidden = imported_layers(module_path) - ALLOWED_LAYER_IMPORTS[layer] - {layer}
    assert not forbidden, f"imports forbidden layers: {sorted(forbidden)}"


def test_entry_point_imports() -> None:
    importlib.import_module("ableton_vcs.__main__")
