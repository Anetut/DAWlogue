"""Smoke tests: every layer imports cleanly and respects the dependency direction."""

import ast
import importlib
from pathlib import Path

import pytest

PACKAGE_ROOT = Path(__file__).resolve().parent.parent / "redawnance"

# Each layer may import only from the layers listed here (plus shared constants/errors/texts).
ALLOWED_LAYER_IMPORTS = {
    # The wording every layer shows (see SHARED_LAYERS): it depends on nothing.
    "texts": set(),
    "core": set(),
    "daws": {"core"},
    "storage": {"core"},
    "services": {"core", "daws", "storage"},
    "api": {"core", "services"},
    # desktop is the composition root: it wires services into the api and the window.
    "desktop": {"api", "services", "core"},
}

# Any layer may use these, like redawnance/constants.py and redawnance/errors.py.
SHARED_LAYERS = {"texts"}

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
        if name.startswith("redawnance.") and name.split(".")[1] in ALLOWED_LAYER_IMPORTS
    }


@pytest.mark.parametrize(("layer", "module_path"), LAYERED_MODULES)
def test_module_only_imports_from_lower_layers(layer: str, module_path: Path) -> None:
    allowed = ALLOWED_LAYER_IMPORTS[layer] | {layer} | (SHARED_LAYERS - {layer})
    forbidden = imported_layers(module_path) - allowed
    assert not forbidden, f"imports forbidden layers: {sorted(forbidden)}"


def test_entry_point_imports() -> None:
    importlib.import_module("redawnance.__main__")


TRAY_FOLDER = PACKAGE_ROOT / "desktop" / "tray"


@pytest.mark.parametrize(
    "module_path", sorted(TRAY_FOLDER.glob("*.py")), ids=lambda path: path.name
)
def test_the_tray_imports_nothing_else_of_redawnance(module_path: Path) -> None:
    """So it can become a package of its own (desktop/tray/__init__.py)."""
    tree = ast.parse(module_path.read_text(encoding="utf-8"))
    imported = [node.module or "" for node in ast.walk(tree) if isinstance(node, ast.ImportFrom)]
    imported += [
        alias.name
        for node in ast.walk(tree)
        if isinstance(node, ast.Import)
        for alias in node.names
    ]
    outside = [
        name
        for name in imported
        if name.startswith("redawnance") and not name.startswith("redawnance.desktop.tray")
    ]
    assert not outside, f"imports other ReDAWnance modules: {outside}"
