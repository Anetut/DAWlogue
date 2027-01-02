import sys

import pytest

from tools.third_party_notices import PackageNotice, notice_for, render, runtime_packages


def test_the_app_window_package_and_what_it_needs_are_found() -> None:
    packages = [name.lower() for name in runtime_packages(["pywebview"])]
    assert "pywebview" in packages
    assert "bottle" in packages


def test_each_package_is_listed_with_its_license_text() -> None:
    text = render(
        [
            PackageNotice("bottle", "0.13.5", "MIT", ("Copyright (c) Marcel Hellkamp",)),
            PackageNotice("proxy_tools", "0.1.0", "MIT", ()),
        ],
        "win32",
        "ISC License\n\nCopyright (c) Lucide Icons and Contributors",
    )
    assert "## bottle 0.13.5" in text
    assert "Copyright (c) Marcel Hellkamp" in text
    assert "ships no license text" in text
    assert "Python Software Foundation License" in text
    assert "on win32" in text
    assert "## Lucide icons" in text
    assert "Copyright (c) Lucide Icons and Contributors" in text


@pytest.mark.skipif(sys.platform != "win32", reason="clr_loader is only installed on Windows")
def test_a_license_only_named_in_its_text_is_read_from_there() -> None:
    assert notice_for("clr_loader").license_name == "MIT License"
