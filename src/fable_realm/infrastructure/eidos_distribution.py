"""Export an independent EIDOS ENGINE source installation, with no user data."""
import argparse
import hashlib
import json
from pathlib import Path
import stat
from zipfile import ZIP_DEFLATED, ZipFile

from tools.eidos.repository import inspect
from .eidos_runtime import installation_root


# Explicit allowlist: no application source, databases, profiles, credentials,
# backups, environment files, project registry or caches enter the distribution.
SOURCES = {
    'eidos-branding/eidos-engine-mark.png': 'eidos-branding/eidos-engine-mark.png',
    'eidos-branding/eidos-engine.ico': 'eidos-branding/eidos-engine.ico',
    'eidos-branding/eidos-projects-mark.png': 'eidos-branding/eidos-projects-mark.png',
    'eidos-branding/eidos-projects.ico': 'eidos-branding/eidos-projects.ico',
    'eidos-chrome-0.2.36.zip': 'eidos-chrome-0.2.36.zip',
    'src/fable_realm/infrastructure/eidos_analytics_reader.py': 'eidos_engine/infrastructure/eidos_analytics_reader.py',
    'src/fable_realm/infrastructure/eidos_desktop_actions.py': 'eidos_engine/infrastructure/eidos_desktop_actions.py',
    'src/fable_realm/infrastructure/eidos_history_dashboard.py': 'eidos_engine/infrastructure/eidos_history_dashboard.py',
    'src/fable_realm/infrastructure/eidos_model_advice.py': 'eidos_engine/infrastructure/eidos_model_advice.py',
    'src/fable_realm/infrastructure/eidos_portable_context.py': 'eidos_engine/infrastructure/eidos_portable_context.py',
    'src/fable_realm/infrastructure/eidos_project_registry.py': 'eidos_engine/infrastructure/eidos_project_registry.py',
    'src/fable_realm/infrastructure/eidos_quality.py': 'eidos_engine/infrastructure/eidos_quality.py',
    'src/fable_realm/infrastructure/eidos_reader.py': 'eidos_engine/infrastructure/eidos_reader.py',
    'src/fable_realm/infrastructure/eidos_runtime.py': 'eidos_engine/infrastructure/eidos_runtime.py',
    'src/fable_realm/infrastructure/eidos_developer_access.py': 'eidos_engine/infrastructure/eidos_developer_access.py',
    'src/fable_realm/infrastructure/eidos_product_update.py': 'eidos_engine/infrastructure/eidos_product_update.py',
    'src/fable_realm/infrastructure/eidos_setup.py': 'eidos_engine/infrastructure/eidos_setup.py',
    'src/fable_realm/ui/eidos_setup_wizard.py': 'eidos_engine/ui/eidos_setup_wizard.py',
    'src/fable_realm/ui/eidos_guide.py': 'eidos_engine/ui/eidos_guide.py',
    'src/fable_realm/ui/eidos_guide_content.py': 'eidos_engine/ui/eidos_guide_content.py',
    'src/fable_realm/infrastructure/eidos_workspace_tools.py': 'eidos_engine/infrastructure/eidos_workspace_tools.py',
    'src/fable_realm/ui/eidos_chrome_host.py': 'eidos_engine/ui/eidos_chrome_host.py',
    'src/fable_realm/ui/eidos_classic_theme.py': 'eidos_engine/ui/eidos_classic_theme.py',
    'src/fable_realm/ui/eidos_desktop.py': 'eidos_engine/ui/eidos_desktop.py',
    'src/fable_realm/ui/eidos_desktop_server.py': 'eidos_engine/ui/eidos_desktop_server.py',
    'src/fable_realm/ui/eidos_desktop_window.py': 'eidos_engine/ui/eidos_desktop_window.py',
    'src/fable_realm/ui/eidos_projects_window.py': 'eidos_engine/ui/eidos_projects_window.py',
    'src/fable_realm/ui/eidos_report_panels.py': 'eidos_engine/ui/eidos_report_panels.py',
    'src/fable_realm/ui/eidos_selection_table.py': 'eidos_engine/ui/eidos_selection_table.py',
    'src/fable_realm/ui/eidos_locale_pl.py': 'eidos_engine/ui/eidos_locale_pl.py',
    'src/fable_realm/ui/eidos_text.py': 'eidos_engine/ui/eidos_text.py',
    'src/fable_realm/ui/eidos_tray.py': 'eidos_engine/ui/eidos_tray.py',
    'src/fable_realm/ui/eidos_workspace_context.py': 'eidos_engine/ui/eidos_workspace_context.py',
    'tools/__init__.py': 'tools/__init__.py',
    'tools/eidos/__init__.py': 'tools/eidos/__init__.py',
    'tools/eidos/analytics/__init__.py': 'tools/eidos/analytics/__init__.py',
    'tools/eidos/analytics/activity.py': 'tools/eidos/analytics/activity.py',
    'tools/eidos/analytics/app_server.py': 'tools/eidos/analytics/app_server.py',
    'tools/eidos/analytics/baseline.py': 'tools/eidos/analytics/baseline.py',
    'tools/eidos/analytics/codex_status.py': 'tools/eidos/analytics/codex_status.py',
    'tools/eidos/analytics/codex_workspace_schema.sql': 'tools/eidos/analytics/codex_workspace_schema.sql',
    'tools/eidos/analytics/database.py': 'tools/eidos/analytics/database.py',
    'tools/eidos/analytics/delivery_archive.py': 'tools/eidos/analytics/delivery_archive.py',
    'tools/eidos/analytics/delivery_schema.sql': 'tools/eidos/analytics/delivery_schema.sql',
    'tools/eidos/analytics/delivery_tokens.py': 'tools/eidos/analytics/delivery_tokens.py',
    'tools/eidos/analytics/history_review.py': 'tools/eidos/analytics/history_review.py',
    'tools/eidos/analytics/history_schema.sql': 'tools/eidos/analytics/history_schema.sql',
    'tools/eidos/analytics/legacy_template_v1.txt': 'tools/eidos/analytics/legacy_template_v1.txt',
    'tools/eidos/analytics/metrics.py': 'tools/eidos/analytics/metrics.py',
    'tools/eidos/analytics/reports.py': 'tools/eidos/analytics/reports.py',
    'tools/eidos/analytics/schema.sql': 'tools/eidos/analytics/schema.sql',
    'tools/eidos/analytics/session_reader.py': 'tools/eidos/analytics/session_reader.py',
    'tools/eidos/analytics/task_schema.sql': 'tools/eidos/analytics/task_schema.sql',
    'tools/eidos/analytics/task_statistics.py': 'tools/eidos/analytics/task_statistics.py',
    'tools/eidos/analytics/task_store.py': 'tools/eidos/analytics/task_store.py',
    'tools/eidos/builder.py': 'tools/eidos/builder.py',
    'tools/eidos/cli.py': 'tools/eidos/cli.py',
    'tools/eidos/context_resolver.py': 'tools/eidos/context_resolver.py',
    'tools/eidos/dependency_graph.py': 'tools/eidos/dependency_graph.py',
    'tools/eidos/history.py': 'tools/eidos/history.py',
    'tools/eidos/package.py': 'tools/eidos/package.py',
    'tools/eidos/planner.py': 'tools/eidos/planner.py',
    'tools/eidos/portable.py': 'tools/eidos/portable.py',
    'tools/eidos/preview.py': 'tools/eidos/preview.py',
    'tools/eidos/project_index.py': 'tools/eidos/project_index.py',
    'tools/eidos/recovery.py': 'tools/eidos/recovery.py',
    'tools/eidos/repository.py': 'tools/eidos/repository.py',
    'tools/eidos/tool_server.py': 'tools/eidos/tool_server.py',
    'tools/eidos/tool_session.py': 'tools/eidos/tool_session.py',
    'tools/eidos/storage.py': 'tools/eidos/storage.py',
    'tools/eidos/storage_migration.py': 'tools/eidos/storage_migration.py',
    'tools/eidos/transaction.py': 'tools/eidos/transaction.py',
}
GENERATED = {
    "eidos_engine/__init__.py": b'"""EIDOS ENGINE standalone application."""\n',
    "eidos_engine/ui/__init__.py": b"",
    "eidos_engine/infrastructure/__init__.py": b"",
    "eidos_engine/__main__.py": b"from .ui.eidos_desktop import main\nraise SystemExit(main())\n",
    "README.md": b"""# EIDOS ENGINE - standalone source edition

Requirements: Windows, Python 3.11 with Tkinter, and Git on PATH.
For a new install, extract into an independent directory, not into a project.
For an existing standalone install, close EIDOS and update the same directory.
From that directory run: python -m eidos_engine

The Windows developer installer is available separately. It bundles Python,
creates managed shortcuts and keeps local user data separate. Git remains required.
The Setup Wizard opens on first standalone start. Review local diagnostics,
configure storage and Chrome with explicit consent, and select Finish.
Reopen it from Settings or run python -m eidos_engine --wizard.
Open Help & Guide in the workbench for offline, searchable operating instructions.
Select English or Polski in Settings, save, then restart EIDOS.
Development Chrome installs may still require an extension ID; the future
Chrome Web Store release will remove manual ZIP installation.

Select or add a local Git project. Existing projects and EIDOS history are
read from the current Windows user's existing data locations. Nothing is
moved, copied or deleted as part of this export. To preview storage migration:
python -m tools.eidos.storage_migration plan
To copy and activate it (close all EIDOS processes first):
python -m tools.eidos.storage_migration apply
Original data and existing Chrome pairing remain intact. The legacy Fable Realm project supports
ordinary strict v1 packages. Other Git projects use workspace-bound
packages and explicit selected-source replacements.

To explicitly import one Codex session, run python -m eidos_engine --import-codex SESSION.jsonl --workspace PROJECT_ROOT. This is not an automatic import.

The optional command python -m eidos_engine --setup creates a separate
EIDOS ENGINE Standalone shortcut, without replacing the original shortcut.
Close the old EIDOS window before starting the new server, as both use
localhost port 8765. If Chrome is paired with the old installation, unpair
it there first and pair the new installation using the same extension ID.
Do not remove the extension. The included Chrome ZIP is version 0.2.36.

Review and confirm each write in the desktop app. No target project code
is executed by the update runner. This source edition is not the final
Windows EXE installer and does not migrate or replace user data.
""",
}


def source_bytes(root, relative):
    path = root
    for part in Path(relative).parts:
        path = path / part
        info = inspect(path)
        if info is None:
            raise ValueError(f"Distribution source is missing: {relative}")
        if path != root / relative and not stat.S_ISDIR(info.st_mode):
            raise ValueError(f"Invalid source directory: {relative}")
    if not stat.S_ISREG(info.st_mode) or info.st_nlink != 1:
        raise ValueError(f"Invalid source file: {relative}")
    return path.read_bytes()


def export_distribution(root, destination, *, edition="user"):
    if edition not in ("user", "dev"):
        raise ValueError("Unknown EIDOS edition.")
    root = Path(root).resolve(strict=True)
    destination = Path(destination).absolute()
    if destination.suffix.lower() != ".zip":
        raise ValueError("Choose a new ZIP filename.")
    # Read and validate all sources before opening a destination.
    files = {target: source_bytes(root, source) for source, target in SOURCES.items()}
    files.update(GENERATED)
    files["eidos_engine/_edition.py"] = ("EDITION = " + repr(edition) + "\n").encode("ascii")
    files.setdefault("tools/__init__.py", b"")
    for path, data in files.items():
        if path.endswith(".py"):
            compile(data, path, "exec", dont_inherit=True)
    manifest = {path: hashlib.sha256(data).hexdigest() for path, data in sorted(files.items())}
    files["distribution-manifest.json"] = (json.dumps(manifest, indent=2) + "\n").encode("utf-8")
    # Exclusive creation: existing files are never overwritten.
    with ZipFile(destination, "x", ZIP_DEFLATED) as archive:
        for path, data in sorted(files.items()):
            archive.writestr(path, data)
    return destination


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("destination", type=Path, help="new standalone source ZIP")
    args = parser.parse_args()
    print(export_distribution(installation_root(), args.destination))


if __name__ == "__main__":
    main()
