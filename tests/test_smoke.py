"""Foundation smoke test for the importable core package."""

import insp_core


def test_package_version_is_available() -> None:
    assert insp_core.__version__ == "0.0.0"
