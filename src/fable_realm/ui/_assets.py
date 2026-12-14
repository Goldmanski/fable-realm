"""Read the static UI assets bundled with this package."""

from functools import lru_cache
from pathlib import Path


ASSET_FOLDER = Path(__file__).with_name("assets") / "interface"


# ============================================================
# READ UI ASSET
# ============================================================

@lru_cache(maxsize=None)
def read_ui_asset(filename):
    """Keep the original whitespace used when composing inline styles and scripts."""
    return (ASSET_FOLDER / filename).read_bytes().decode("utf-8")


# ============================================================
# MANUAL TESTS
# ============================================================
# 1. Open the application with the project root as the working directory.
# 2. Verify the interface loads from package assets without missing-file errors.
