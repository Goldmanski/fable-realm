"""Run EIDOS preflight and explicitly requested local imports."""
import argparse
from pathlib import Path

from . import __version__
from .builder import build_package, snapshot_sources, write_new
from .package import parse_package, read_package, read_package_bytes
from .planner import plan
from .preview import display_diff
from .recovery import list_history, rollback_run, show_run
from .repository import filesystem_path, workspace_root
from .transaction import apply_package


def import_codex(args):
    import sqlite3
    from .analytics.session_reader import import_session

    try:
        path, lines, pending, summary, turns = import_session(workspace_root(), args.session, args.workflow)
    except ValueError as error:
        print(f"Import refused: {error}")
        return 2
    except (OSError, sqlite3.Error) as error:
        print(f"Import failed ({type(error).__name__}).")
        return 1
    samples, total, available = summary
    print(f"Database: {path}")
    print(f"Workflow: {args.workflow} | New complete lines: {lines} | Deferred partial line: {'yes' if pending else 'no'}")
    value = total if total is not None else "unavailable"
    print(f"Session: {turns} completed turns | {samples} token samples | {value} recorded tokens ({available} samples with totals)")
    return 0


def analytics_report(args):
    import sqlite3
    from .analytics.reports import show_report

    try:
        return show_report(workspace_root(), args.group_by, args.start, args.end)
    except ValueError as error:
        print(f"Report refused: {error}")
        return 2
    except (OSError, sqlite3.Error) as error:
        print(f"Report failed ({type(error).__name__}).")
        return 1


def codex_status(args):
    from .analytics.codex_status import show_status

    try:
        return show_status(workspace_root(), args)
    except ValueError as error:
        print(f"Codex observation refused: {error}")
        return 2
    except OSError as error:
        print(f"Codex observation failed ({type(error).__name__}).")
        return 1


def main():
    parser = argparse.ArgumentParser(description="EIDOS preflight and local analytics")
    commands = parser.add_subparsers(dest="command", required=True)
    commands.add_parser("version", help="print the engine version")
    snapshot = commands.add_parser("snapshot", help="record the current bytes of selected sources")
    snapshot.add_argument("output", type=Path)
    snapshot.add_argument("paths", nargs="*")
    build = commands.add_parser("build", help="build a strict package from a draft and local snapshot")
    build.add_argument("draft", type=Path)
    build.add_argument("snapshot", type=Path)
    build.add_argument("output", type=Path)
    check = commands.add_parser("check", help="validate a package without writing files")
    check.add_argument("package", type=Path)
    importer = commands.add_parser("import-codex", help="import metadata from a selected Codex session")
    importer.add_argument("session", type=Path)
    importer.add_argument("--workflow", choices=("legacy", "eidos"), default="legacy")
    preview = commands.add_parser("preview", help="show the validated unified diff without writing files")
    preview.add_argument("package", type=Path)
    apply = commands.add_parser("apply", help="apply a validated package with backups")
    apply.add_argument("package", type=Path)
    commands.add_parser("history", help="list executions for this workspace")
    show = commands.add_parser("show", help="inspect a journal and compare current target states")
    show.add_argument("run_id")
    rollback = commands.add_parser("rollback", help="restore backups from a completed execution")
    rollback.add_argument("run_id")
    report_args = commands.add_parser("report", help="read aggregated local analytics")
    report_args.add_argument("--from", dest="start", metavar="YYYY-MM-DD", help="first day in UTC")
    report_args.add_argument("--to", dest="end", metavar="YYYY-MM-DD", help="exclusive end day in UTC")
    report_args.add_argument("--group-by", choices=("total", "day", "week", "month", "category", "model"),
                             default="total")
    codex = commands.add_parser("codex-status", help="read Codex thread and account status")
    codex.add_argument("--thread", help="local thread ID, defaults to CODEX_THREAD_ID")
    codex.add_argument("--session", type=Path, help="selected local session JSONL for fallback")
    codex.add_argument("--transport", choices=("stdio", "proxy"), default="stdio")
    codex.add_argument("--timeout", type=int, default=10, metavar="SECONDS")
    codex.add_argument("--watch", type=int, metavar="SECONDS", help="poll until interrupted or disconnected")
    args = parser.parse_args()
    print(f"EIDOS ENGINE {__version__}")
    if args.command == "version":
        return 0
    if args.command == "codex-status":
        return codex_status(args)
    if args.command == "report":
        return analytics_report(args)
    if args.command == "import-codex":
        return import_codex(args)
    print(f"Mode: {args.command.upper()}")
    try:
        root = workspace_root()
        if args.command == "snapshot":
            write_new(args.output, snapshot_sources(root, args.paths))
            print(f"Snapshot written: {args.output}")
            return 0
        if args.command == "build":
            if not args.output.name.endswith(".eidos.json"):
                raise ValueError("Select an output name ending in .eidos.json.")
            draft, _ = read_package_bytes(args.draft)
            snapshot, _ = read_package_bytes(args.snapshot)
            write_new(args.output, build_package(root, draft, snapshot))
            print(f"Package written: {args.output}")
            print("RESULT: READY")
            return 0
        if args.command == "history":
            return list_history(root)
        if args.command == "show":
            return show_run(root, args.run_id)
        if args.command == "rollback":
            return rollback_run(root, args.run_id)
        if args.command == "apply":
            source = args.package.absolute()
            if filesystem_path(source).is_symlink():
                raise ValueError("Select a regular package file.")
            raw, identity = read_package_bytes(source)
            package = parse_package(raw)
        else:
            package = read_package(args.package)
        print(f"Update: {package['name']!r} ({package['id']!r}) | Format: {package['format']}")
        if args.command == "apply":
            return apply_package(root, source, raw, identity, package, report)
        status, rows = plan(root, package["files"])
    except (ValueError, OSError, RecursionError) as error:
        print(f"ERROR: {error}")
        print("Files written: 0\nRESULT: ERROR")
        return 1 if isinstance(error, OSError) else 2
    report(package, rows)
    if args.command == "preview":
        display_diff(rows, status)
    print(f"Files written: 0\nRESULT: {status}")
    if status.startswith("CONFLICT"):
        return 3
    if status == "ERROR":
        return 2
    return 0


def report(package, rows):
    print("Validation")
    for row in rows:
        print(f"[{row.status}] {row.path}: {row.details}")
    modified = 0
    created = 0
    replacements = 0
    for target, row in zip(package["files"], rows):
        if row.status != "READY":
            continue
        if "create" in target:
            created += 1
        else:
            modified += 1
            replacements += len(target["replace"])
    print(f"Ready to modify: {modified} | Ready to create: {created} | Replacements verified: {replacements}")
