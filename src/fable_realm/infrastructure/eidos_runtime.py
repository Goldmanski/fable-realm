"""Distinguish the trusted EIDOS installation from an explicitly selected project."""
from pathlib import Path
import stat

STANDALONE = __package__ == "eidos_engine.infrastructure"


def installation_root():
    # The source tree has an extra src/fable_realm level; the exported
    # installation contains eidos_engine directly beside tools.
    return Path(__file__).resolve().parents[2 if STANDALONE else 3]


def legacy_project(root):
    """Recognize the legacy strict-package layout without importing project code."""
    from tools.eidos.repository import inspect, workspace_root

    try:
        root = workspace_root(root)
        for relative in ("eidos.py", "docs/eidos/EIDOS_PACKAGE_FORMAT.md"):
            info = inspect(root / relative)
            if info is None or not stat.S_ISREG(info.st_mode):
                return False
        return True
    except (OSError, ValueError):
        return False
