"""One local, reviewed Windows operation. No browser or HTTP entry point."""
import json
from pathlib import Path
import sys

from tools.eidos.cli import report
from tools.eidos.package import parse_package, read_package_bytes
from tools.eidos.planner import digest, plan
from tools.eidos.recovery import plan_restore, rollback_run
from tools.eidos.repository import workspace_root
from tools.eidos.transaction import apply_package
from . import eidos_reader as reader
from .eidos_quality import quality_report
from .eidos_runtime import STANDALONE, legacy_project


def review(root, action, target):
    if action == "apply":
        path = Path(target)
        if not path.is_absolute() or not path.name.lower().endswith(".eidos.json"):
            raise ValueError("Select an EIDOS package.")
        reader.regular_package(path)
        raw, identity = read_package_bytes(path)
        package = parse_package(raw)
        status, rows = plan(root, package["files"])
        return status, rows, digest(raw), (path, raw, identity, package)
    if action != "rollback":
        raise ValueError("Unknown operation.")
    directory, manifest = reader.read_run(reader.local_storage(root), reader.repository_key(root), target)
    reader.check_run_workspace(root, manifest)
    if manifest["state"] != "APPLIED" or manifest.get("kind", "apply") != "apply":
        raise ValueError("Choose a completed installation.")
    rows = plan_restore(root, directory, manifest)
    signature = digest(json.dumps(manifest, sort_keys=True).encode("utf-8"))
    return "READY", rows, signature, None


def execute(root, action, target, expected):
    status, rows, signature, package_args = review(root, action, target)
    if signature != expected or status != "READY":
        raise ValueError("The reviewed change is no longer ready. Preview again.")
    if action == "apply":
        errors, lines = quality_report(root, rows)
        print("\n".join(lines))
        if errors:
            print("Installation blocked by static quality checks.")
            return 1
        return apply_package(root, *package_args, report)
    return rollback_run(root, target)


if __name__ == "__main__":
    try:
        args = sys.argv[1:]
        if len(args) == 5 and args[0] == "--workspace":
            root = workspace_root(Path(args[1]))
            if STANDALONE and not legacy_project(root):
                raise ValueError("Ordinary v1 packages require the legacy project layout.")
            args = args[2:]
        elif len(args) == 3 and not STANDALONE:
            root = workspace_root()
        else:
            raise ValueError("Expected workspace, operation, target and preview fingerprint.")
        raise SystemExit(execute(root, *args))
    except (OSError, ValueError, RecursionError, RuntimeError) as error:
        print(f"Stopped: {error}")
        raise SystemExit(1)
