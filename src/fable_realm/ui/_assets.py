"""Read the static UI assets bundled with this package."""

from functools import lru_cache
from pathlib import Path


ASSET_FOLDER = Path(__file__).with_name("assets") / "interface"


# ============================================================
# READ UI ASSET
# ============================================================

def read_ui_asset(filename):
    """Keep whitespace intact and reload assets edited during a running session."""
    path = ASSET_FOLDER / filename
    return _read_ui_asset_version(path, path.stat().st_mtime_ns)


@lru_cache(maxsize=256)
def _read_ui_asset_version(path, modified_ns):
    return path.read_bytes().decode("utf-8")


# ============================================================
# MANUAL TESTS
# ============================================================
# 1. Open the application with the project root as the working directory.
# 2. Verify the interface loads from package assets without missing-file errors.
