"""Global list of explicitly selected local EIDOS projects."""

import json
import os
from pathlib import Path
from tempfile import NamedTemporaryFile

from tools.eidos.portable import project_root


def registry_path():
    local = os.environ.get("LOCALAPPDATA")
    if local:
        return Path(local) / "EIDOS" / "projects.json"
    return Path.home() / ".eidos" / "projects.json"


def path_key(path):
    return os.path.normcase(os.path.normpath(str(path)))


class ProjectRegistry:
    def __init__(self, path=None):
        self.path = Path(path) if path is not None else registry_path()

    def load(self):
        try:
            data = json.loads(self.path.read_text(encoding="utf-8"))
        except FileNotFoundError:
            return []
        if (not isinstance(data, dict) or set(data) != {"version", "projects"}
                or type(data["version"]) is not int or data["version"] != 1
                or not isinstance(data["projects"], list)):
            raise ValueError("Invalid EIDOS project registry.")
        paths = data["projects"]
        if any(not isinstance(path, str) or not Path(path).is_absolute() for path in paths):
            raise ValueError("Invalid project path in EIDOS registry.")
        if len({path_key(path) for path in paths}) != len(paths):
            raise ValueError("Duplicate project paths in EIDOS registry.")
        return [Path(path) for path in paths]

    def _save(self, projects):
        self.path.parent.mkdir(parents=True, exist_ok=True)
        data = {"version": 1, "projects": [str(path) for path in projects]}
        temporary = None
        try:
            with NamedTemporaryFile(mode="w", encoding="utf-8", newline="\n",
                                    dir=self.path.parent, delete=False) as handle:
                temporary = Path(handle.name)
                json.dump(data, handle, indent=2, ensure_ascii=False)
                handle.write("\n")
                handle.flush()
                os.fsync(handle.fileno())
            os.replace(temporary, self.path)
        finally:
            if temporary is not None:
                temporary.unlink(missing_ok=True)

    def seed(self, project):
        # Seed the original workspace only on first use, not after removal.
        if self.path.exists():
            return self.load()
        root = project_root(project)
        self._save([root])
        return [root]

    def add(self, project):
        root = project_root(project)
        paths = self.load()
        if path_key(root) not in {path_key(path) for path in paths}:
            self._save(paths + [root])
        return root

    def open(self, project):
        paths = self.load()
        root = project_root(project)
        if path_key(root) not in {path_key(path) for path in paths}:
            raise ValueError("Add this project before opening it.")
        self._save([root] + [path for path in paths if path_key(path) != path_key(root)])
        return root

    def remove(self, project):
        paths = self.load()
        remaining = [path for path in paths if path_key(path) != path_key(project)]
        if remaining != paths:
            self._save(remaining)
