"""Offline guide content. Stable topic IDs and translatable display strings."""
from .eidos_text import tr


def guide_topics():
    # A topic contains its label, optional destination screen, and article blocks.
    # Translate prose when a guide is opened; commands and stable IDs stay literal.
    return (
        ("start", tr("Getting started"), "context", (
            ("heading", tr("What EIDOS does")),
            ("body", tr("EIDOS is a local tool for controlled AI-assisted code changes. It helps select relevant sources, prepare a reviewable update, check the exact files and retain an update history. You decide what to share, what to install and what to roll back.")),
            ("heading", tr("Your first task")),
            ("body", tr("1. Open a local Git repository in EIDOS PROJECTS. The active workspace is shown in the left panel.\n2. Describe a small, clear task in Context and select the needed source files.\n3. Export the context or use the connected Chrome extension. Send the message yourself in ChatGPT or Claude.\n4. Review the model's draft, build the package and preview it in EIDOS ENGINE.\n5. Install only after a complete READY preview and your confirmation. Test the affected behavior in the project.")),
            ("heading", tr("Project modes")),
            ("body", tr("Legacy package mode accepts the original strict EIDOS v1 format for a Fable Realm workspace. Workspace package mode binds an update to the selected Git project and its exported source context. Do not reuse a package from another project. EIDOS does not commit or push to Git automatically.")),
        )),
        ("context", tr("Preparing context"), "context", (
            ("heading", tr("Choose only relevant files")),
            ("body", tr("State the desired result, what must remain unchanged, and how to verify it. Choose the AI provider, then use Suggest files for likely sources or Select files to choose them manually. Suggestions are not guaranteed to be complete. Review the file list and exclude secrets, credentials and unrelated private data.")),
            ("body", tr("The desktop context supports 1–32 selected source files and a total source limit of 750,000 bytes. Source bytes are measured before compression; a ZIP size is not a token count. N/A means a size could not be measured.")),
            ("heading", tr("Export and share")),
            ("body", tr("Export ZIP + copy prompt prepares the selected context and copies the task prompt. Attach the ZIP in your AI conversation (or import it through the extension) and paste the prompt. Verify the attachments yourself before sending. If the AI requests specific missing sources, review and add only those. Export a fresh context when source files, task or project change.")),
            ("heading", tr("Manual workspace workflow")),
            ("body", tr("For a draft prepared from the desktop context, copy only the JSON object without surrounding code fences. Return to Packages and choose Paste JSON draft. The local builder validates it against the exported snapshot. Do not paste a draft from another conversation or an older snapshot.")),
        )),
        ("chrome", tr("ChatGPT and Claude"), "settings", (
            ("heading", tr("Connect the browser")),
            ("body", tr("Start the local server from Settings, or enable automatic startup in Setup Wizard. In ChatGPT open Advanced > Connection; in Claude open Context > Connection. Choose Connect to EIDOS ENGINE and approve the browser's native messaging permission when asked. Both panels share the connection preference.")),
            ("body", tr("Check the workspace displayed by the extension. A registered native host alone does not prove a live browser connection. Use Check connection or reopen the popup with the server running.")),
            ("heading", tr("Context, Answer, Package, Statistics")),
            ("body", tr("Context: describe the task, review source suggestions and attach the selected files. ChatGPT uses the ZIP workflow; Claude can attach a JSON source document converted locally. Verify that the attachment and prompt are present, then send manually.\nAnswer: read the completed model answer. Approve supplementary source requests only when needed.\nPackage: preview the exact draft; after approval build and download the reviewed package, or copy a manual workspace draft to EIDOS.\nStatistics: observed replies, model labels, preparation and validation events; reported usage appears only where available.")),
            ("body", tr("The extension never sends the chat automatically and does not install code. A changed conversation, workspace or draft requires another review. If the connection drops, reconnect to the same project before continuing.")),
        )),
        ("packages", tr("Packages and validation"), "packages", (
            ("heading", tr("Review before installing")),
            ("body", tr("Select a local .eidos.json package in Packages. Choose Preview and read every changed file. Green additions and red removals describe the intended change. READY means the package matches the current source and the applicable static checks allow review. It does not mean the feature works or that business logic is correct.")),
            ("body", tr("Strict EIDOS v1 uses exact source replacements and before/after hashes. A workspace-bound package also checks the selected project and its exported context. Protected engine files cannot be changed through an ordinary legacy package. Use a separately approved product update to maintain the engine itself.")),
            ("heading", tr("What the status means")),
            ("body", tr("READY — review the complete diff, then choose Install and confirm.\nALREADY APPLIED — the expected result is already present; do not install it again.\nConflict or blocked — source or package state does not match, or validation refused the change. Re-read the current source and rebuild; do not force a stale update.\nQUALITY FAIL — static inspection found a blocking issue. Correct the package before retrying.")),
            ("heading", tr("After installation")),
            ("body", tr("Read the operation result and any archive warning. Restart the affected application if required. Test the desired behavior, an error case and a likely regression. Keep the scope small and independent; do not claim functional correctness based on a successful package check.")),
        )),
        ("examples", tr("Update examples"), "packages", (
            ("heading", tr("EXAMPLES ONLY — NOT FOR INSTALLATION")),
            ("body", tr("These are read-only illustrations of delivery formats. The JSON fragments omit required hashes and complete payloads. Never install a guide example. The Packages screen lists actual updates only.")),
            ("heading", tr("Project update — source change")),
            ("code", "example_project_source.eidos.json\n{\n  \"format\": 1,\n  \"category\": \"eidos\",\n  \"files\": [{\n    \"path\": \"src/fable_realm/ui/account_usage_view.py\",\n    \"replace\": [{\"old\": \"All operations\", \"new\": \"All activity\"}]\n  }]\n}"),
            ("body", tr("Preview and install in the selected project after verifying exact source hashes.")),
            ("heading", tr("Engine update — managed DEV")),
            ("code", "example_engine_update.eidos.json\n{\n  \"format\": 1,\n  \"category\": \"engine-update\",\n  \"files\": [{\"path\": \"eidos_engine/ui/eidos_desktop_window.py\"}]\n}"),
            ("body", tr("Installed engine paths, DEV authorization, preview and restart.")),
            ("heading", tr("Extension update — managed DEV")),
            ("code", "example_extension_update.eidos.json\n{\n  \"format\": 1,\n  \"category\": \"extension-update\",\n  \"files\": [{\"path\": \"eidos-chrome/manifest.json\"}]\n}"),
            ("body", tr("Managed browser extension assets; reload the extension when requested.")),
            ("heading", tr("Development script (.py) — source preflight")),
            ("code", "example_source_preflight.py\nfrom pathlib import Path\nfrom hashlib import sha256\n\nsource = Path(\"src/fable_realm/ui/account_usage_view.py\")\nprint(\"PREVIEW:\", source, sha256(source.read_bytes()).hexdigest())"),
            ("body", tr("A development script is not an EIDOS package. Review it separately; a real updater must check hashes, create verified backups and ask for approval before writing. This example only prints a file hash.")),
            ("heading", tr("Context archive (.zip) — provider handoff")),
            ("code", "example_eidos_context.zip\n  src/fable_realm/ui/account_usage_view.py\n  AGENTS.md\n  ..."),
            ("body", tr("A ZIP contains selected source files and context metadata, not an update to install. Review its contents before sharing.")),
            ("heading", tr("Legacy test fixtures")),
            ("body", tr("The original JSON fixtures remain in docs/eidos/examples for documentation and tests. They are excluded from the desktop installation list.")),
        )),
        ("history", tr("History and rollback"), "history", (
            ("heading", tr("Trace local updates")),
            ("body", tr("Update history lists recorded runs for the active workspace, including UTC start time, update identity, state and recorded target count. The target count is not necessarily the number of successfully modified files. Select an entry to inspect its journal and current state.")),
            ("heading", tr("Safely undo a change")),
            ("body", tr("Select a completed installation, choose Preview rollback (or the applicable portable review), and inspect the proposed restoration. Confirm Roll back only after a complete READY preview. The engine rechecks the current state; unrelated later edits can block a restore. Do not bypass a conflict.")),
            ("body", tr("Rollback restores eligible source files from the recorded backup. It is not a rollback of databases, provider conversations, remote Git history, or arbitrary user data. If a journal reports an unfinished operation or recovery is required, stop further changes and inspect the journal before proceeding.")),
        )),
        ("analytics", tr("Understanding analytics"), "analytics", (
            ("heading", tr("Read the four analytics views")),
            ("body", tr("Overview summarizes estimated delivery savings and recorded usage. Savings shows comparable deliveries, reference size, package size, method and tokenizer. Model usage separates Codex and browser providers. Validation reports observed outcomes and coverage. Choose the date range for the current workspace; custom dates include both boundaries.")),
            ("heading", tr("Measured, estimated, not measured")),
            ("body", tr("Measured: stored byte counts or token counters actually reported by a provider or imported from Codex. Measured zero is a valid zero. Estimated: a calculated comparison or tokenizer estimate, not the provider's actual bill. N/A: no available measurement or no valid comparison; it is not zero.")),
            ("heading", tr("What delivery savings actually measure")),
            ("body", tr("The delivery comparison estimates the difference between a reference update script and an EIDOS package for the same comparable change. For each compatible comparison, estimated tokens saved = reference tokens minus package tokens. The percentage is that difference divided by the reference token count. The summary uses sums of the compared deliveries, not the average of their individual percentages.")),
            ("code", tr("Example: reference 1,000 tokens, package 600 tokens.\n400 fewer estimated tokens / 1,000 = 40% delivery savings.")),
            ("body", tr("This is an illustrative calculation, not your actual savings. It compares update formats only. It excludes other conversation input, history, system instructions, source context, retries and total AI session consumption. Negative differences are increases, not savings. A zero reference or missing pair has no valid percentage; check how many deliveries were compared.")),
            ("heading", tr("Recorded model usage")),
            ("body", tr("Provider counters are reported only when available. Coverage tells you how many observed responses or samples include totals. Share uses the available reported total tokens, not the provider's subscription allowance. Cached input and reasoning are reported separately and are not added again. Codex and EIDOS task usage can overlap, so do not sum them as a total bill.")),
            ("heading", tr("Validation coverage")),
            ("body", tr("Validation outcome counts are events. Coverage counts distinct tasks with an observed outcome. A task may have several attempts; an unobserved outcome is not a failure. A successful build or preview does not demonstrate functional correctness.")),
        )),
        ("codex", tr("Codex and model advice"), "models", (
            ("heading", tr("Codex measurements")),
            ("body", tr("Codex analytics use imported local JSONL metadata. Only verified workspace attribution is included in the project's totals; older same-name sessions without a verified path are excluded. Reimport the original session to verify its workspace association without counting the same samples again.")),
            ("body", tr("In the standalone source edition, an explicit import can be run from its installation directory using the command below. Replace the illustrative paths with your own existing session file and project root. Import is not automatic.")),
            ("code", 'python -m eidos_engine --import-codex "SESSION.jsonl" --workspace "PROJECT_ROOT"'),
            ("body", tr("Imported usage and limit observations are historical measurements, not real-time billing or a prediction of your remaining allowance.")),
            ("heading", tr("Model advice")),
            ("body", tr("Model advice recommends Instant or Thinking for ChatGPT based on task scope and eligible recent workspace history. The calculation considers the last 30 days of clearly labeled, single-model Chrome tasks. If comparable evidence is insufficient, it uses scope-based advice. Complex, risky or unclear changes call for deeper reasoning. This is a recommendation, not automatic model switching or a guarantee of success.")),
        )),
        ("setup", tr("Setup and local data"), "settings", (
            ("heading", tr("Configure the local environment")),
            ("body", tr("Setup Wizard checks Windows Python, Git, the data directory, the loopback port and the Chrome native host. Open it from Settings. For the standalone source edition, run the command below before opening a project if storage configuration is needed.")),
            ("code", "python -m eidos_engine --wizard"),
            ("body", tr("Create shortcut uses the current installation. Finish records your reviewed setup; Continue later does not save that review. The optional automatic server startup is off by default and can be changed in the wizard. Hide to tray keeps the server running, while closing the engine stops it.")),
            ("heading", tr("Where your information lives")),
            ("code", "%LOCALAPPDATA%\\EIDOS\\data\n%LOCALAPPDATA%\\EIDOS\\projects.json"),
            ("body", tr("The independent data directory contains local update history, backups, archived packages, analytics and resumable tool-session data. The separate project registry lists selected repositories; source code stays in those repositories. Existing migrated data is copied and verified, not moved or deleted. The retained legacy copies are not a live synchronization target.")),
            ("body", tr("Storage migration is explicit and must run before opening a project with other EIDOS processes closed. Do not delete the original data or manually merge directories. Never run an older EIDOS installation against the old location after switching the active storage. Existing Chrome configuration may remain at its original path for compatibility.")),
        )),
        ("trouble", tr("Troubleshooting"), "settings", (
            ("heading", tr("Local server cannot start")),
            ("body", tr("Open Setup Wizard and refresh the diagnostics. If port 8765 is occupied, close the other known EIDOS instance completely, including its tray window, then retry. Hiding a window does not stop its server. Do not stop a process you cannot identify or change Windows security settings simply to free a port.")),
            ("heading", tr("Chrome is not connected")),
            ("body", tr("Check that the intended project is open and the server is ready. Open the extension and check its connection. If the native host is missing or damaged, use Configure Chrome in Setup Wizard. It can recover a recognized extension ID and repair a verified registration after confirmation. Another recognized EIDOS registration must be switched explicitly; an unknown registration is protected.")),
            ("body", tr("An installed version may be unavailable to the diagnostic for unpacked extensions. This is not proof of failure. Do not remove and reinstall a working extension. In development, replacing its files in the same folder and reloading the existing entry preserves its ID. Normal release installation is planned through the Chrome Web Store; the current source edition still includes the development ZIP.")),
            ("heading", tr("Package or statistics not behaving as expected")),
            ("body", tr("If a preview is blocked, verify the workspace, source version and draft provenance; obtain a fresh context if necessary. If statistics are missing, check the date range, workspace and measurement coverage. A visible file name does not prove the AI received the file. On an attachment failure, inspect the composer and use the extension's attachment fallback. For a storage error, stop and inspect the activation state rather than copying or erasing data manually.")),
        )),
    )


def matching_topics(topics, query):
    """Match all words against translated guide text without touching user data."""
    terms = query.casefold().split()
    if not terms:
        return list(topics)
    result = []
    for topic in topics:
        _, title, _, blocks = topic
        haystack = " ".join((title, *(text for _, text in blocks))).casefold()
        if all(term in haystack for term in terms):
            result.append(topic)
    return result
