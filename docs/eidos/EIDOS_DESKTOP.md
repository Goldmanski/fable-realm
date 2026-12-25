# EIDOS ENGINE desktop

Use the Windows environment that runs THE AION. From the repository root, create or repair the **EIDOS ENGINE** desktop shortcut:

```powershell
python -m src.fable_realm.ui.eidos_desktop --setup
```

Open the shortcut or run the same module without `--setup`. The project chooser opens first and preselects the most recently opened repository. The native window contains **Analytics**, **Context**, **Packages**, **Update history**, **Model advice**, and **Settings**. Refresh a report from its toolbar. Custom dates use YYYY-MM-DD and include both boundaries. Switch project returns to the chooser and clears the previous review. Setup refuses to replace an unrelated shortcut with the same name or one created for another workspace.

With the separate launcher update installed, press **E** in the **THE AION — Local DEV** terminal or run:

```powershell
python .\start_the_aion_local_dev.py --eidos
```

The desktop viewer runs from the signed-in Windows account with its existing filesystem access. It uses the same local read-only analytics and package checks as the browser panels. The viewer does not start the tool server until you choose **Start server**. It does not need Chrome or Google sign-in to display local data. THE AION web DEV retains its Google pairing and DEV code. Press **N** in the launcher terminal to renew the existing web DEV code. Close EIDOS with the window close button. The launcher can open it again with **E**. The desktop uses Windows account permissions. Each write requires a separate confirmation. The browser and web DEV panel retain their existing restrictions.

## Start the tool server and pair Chrome

1. Reload EIDOS — ChatGPT 0.2.12 or later in Chrome. Replacing the files in the already loaded extension folder preserves the local extension ID and its saved conversation state. In `chrome://extensions`, copy the EIDOS extension **ID** from Details.
2. In EIDOS ENGINE select **Pair Chrome** and enter that ID once. This registers a per-user Chrome native messaging host for this workspace. The session token stays out of the setup dialog.
3. Select **Start server**. EIDOS uses the existing HTTP server on `127.0.0.1:8765` with project context and session recovery. If a separate EIDOS server already owns the port, stop that instance first.
4. In the Chrome popup, open **Zaawansowane → Połączenie**, choose **Połącz z EIDOS ENGINE**, and approve Chrome's native messaging permission. Subsequent popup opens retrieve the connection automatically while the desktop server runs. The handoff uses a local authenticated Windows pipe. The extension holds the automatic connection in popup memory.
5. Choose **Stop server** or close EIDOS ENGINE to stop the server. It can take a moment for an in-progress request to finish. Restart and reopen the same conversation to check that EIDOS can preview its existing draft without another ZIP. **Unpair Chrome** removes the native host registration for this workspace. In the popup, **Zapomnij połączenie** also disables automatic connection. The manual connection fields still support a standalone CLI server.

## Workbench

**Hide to tray** hides the window without stopping the server. Click the Windows notification icon to restore it. If Explorer restarts, the window should reappear. The close button still stops the server and exits. Check both cases with Chrome connected.

In **Packages**, select a row from the package list to read its file scope. In **Update history**, select a row showing UTC start, update, state and recorded target count. The count describes journal targets, not necessarily successfully modified files. In **Packages**, use **Open file…** to select a local .eidos.json outside the catalog. **Preview** reads the package again and shows changes only for READY. Added lines are green and removed lines are red. A partial preview requires a full CLI preview before approval. Refresh rechecks the selected file. Use **Preview → Install** in Packages or select a completed installation in Update history and choose **Preview rollback → Roll back**. Review all affected files, including removals. Only a complete READY preview enables confirmation. Cancel or refresh clears approval. The local EIDOS process rechecks the fingerprint and file state. It uses the same locking, backups and archive as the terminal. Check the report for archive warnings. Restart the affected application after code changes. Do not terminate an operation in progress.

Context shows the selected source count and source bytes (before compression); unavailable sizes are not shown as zero. The exported ZIP size is reported separately. Settings shows the active repository, current data location, and the active English interface language. The data location is informational: this release does not move data or change the storage configuration. Desktop strings can use the shared text lookup; the Polish translation and language selector are a later step.

## Static quality checks

A complete READY package preview now shows QUALITY PASS, WARN or FAIL above the diff. The same check runs again before installation. It inspects the proposed result bytes in memory, checks Python compilation and JSON parsing including duplicate object keys, and uses the local Git source inventory to detect newly unresolved local imports and suggest tests by filename. Invalid Python, malformed JSON or duplicate JSON object keys block installation in the desktop. New unresolved local imports also block desktop installation; an unavailable inventory is reported as UNVERIFIED and is advisory. Dynamic imports and imported attributes are not checked. This is not a security sandbox or a functional test. No proposed code, test, database operation or AI request is executed. Review the diff and run appropriate tests separately on a genuinely isolated environment. CLI and Chrome retain their existing validation and permissions.

## Model advice

Choose a task scope in **Model advice**. Small, well-defined work starts with Instant; complex or uncertain work starts with Thinking. The history covers the last 30 local days and counts each Chrome task once if all recorded replies have the same explicit model label. Unknown, mixed and automatic labels are excluded. The clean-build rate describes tasks with a recorded build result and no recorded validation rejection; it does not measure functional correctness. A small task is advised to use Thinking if both Instant and Thinking have at least ten build-outcome tasks and Thinking leads by at least 25 percentage points. These are conservative heuristic thresholds, not a statistical test. History lacks task categories and controlled comparisons. No model is switched, no AI request is sent, and no data is written. Refresh after recording new tasks.

## Projects (manual multi-provider workbench)

Use Projects to choose a local Git root, enter a task and select existing source files, or use Suggest files to review a proposed list. Choose ChatGPT or Claude, export ZIP and copy the prompt, then attach and paste manually in the selected AI interface. Copy its JSON object without code fences and choose Paste JSON draft. Review the diff before Install. The package is bound to the exact selected root and archived as a workspace envelope; ordinary Fable Realm packages remain unchanged. The portable scope permits replacements in selected sources only. Existing EIDOS validation, transaction, backups and project-scoped history are reused. The Projects window can preview and roll back portable installations in the selected root. The recent-project list remembers the last opened repository; select Open project to confirm. Project discovery and Chrome automation for Claude are not part of this desktop step. Suggestions rank Git-tracked source paths and include direct Python imports, matching tests and project instructions. Data/JSON/TXT files are not auto-selected. If no relevant filename is found, select sources manually. The list is reviewed before export. No provider API requests or target project code are executed. Portable envelopes are excluded from the legacy script comparison; provider usage is not measured.

## Standalone source distribution

The development checkout can export a standalone installation without moving any project or user data:

```powershell
python -m src.fable_realm.infrastructure.eidos_distribution eidos-engine-standalone.zip
```

Extract the archive into a new directory outside the project. Run `python -m eidos_engine` there. The project chooser no longer requires Fable Realm. The installation root supplies the executable modules and assets; the selected Git root supplies only project sources and workspace identity. Legacy Fable Realm strict packages remain supported when its layout is recognized. Other Git projects use workspace-bound packages. Existing data locations are unchanged until the dedicated migration step. Close the integrated engine before starting the standalone local server; pair Chrome explicitly if its existing registration belongs to the old installation. `--setup` creates a separate standalone shortcut.

## Local verification

1. Run setup twice. Open **EIDOS ENGINE** from the desktop while THE AION is stopped.
2. Select **7 days** in Analytics. Compare counts and coverage with EIDOS ANALYTICS in THE AION for the same dates. Select **Custom**, enter a valid range and press **Refresh**. Reverse the range to see validation.
3. In **Packages**, select a sample and read its validation. In **Update history**, select a run and inspect the file states and backups.
4. With the launcher update installed, start **THE AION — Local DEV** normally. Press **E** and then **N** in its terminal. The native viewer should open and the terminal should still support the existing DEV code renewal.

## EIDOS 1.0 — updated release plan

- 11 Storage: shared migration, explicit verified copy into LOCALAPPDATA/EIDOS/data.
  Run python -m tools.eidos.storage_migration plan, then apply while all EIDOS and CLI
  instances are closed. COPY is required. Old data remains, no merge. An interrupted
  destination or lock requires manual inspection. Do not start outdated binaries after
  activation: they still use old storage. Existing Chrome pairing remains at its original
  location; projects.json is already in EIDOS. No change to strict v1 format.
- 12 Setup Wizard: detect Python/Git, old instances, port conflict, missing/empty native
  registration, extension identity and protocol compatibility. Offer explicit repair and
  migration, preserve user consent before switching an existing installation.
- 13 Help & Guide; 14 English/Polish.
- 15 Windows EXE: stable product paths, signed distribution where available, Chrome Web
  Store extension and automatic Chrome updates. One initial user consent may be required.
  No manual extension ZIP extraction or reload for normal users. Developer ZIP remains
  development-only. Do not modify Chrome enterprise policy to bypass consent.
- 16 Integration tests: fresh install, upgrade, port conflict, pairing recovery, migration,
  both ChatGPT and Claude, and no data loss. 17 Release after verified results.

### Stage 12: Setup Wizard
Standalone first start opens the Classic wizard before project selection. Check Python
and Git, independent storage, port 8765 and the native messaging registration. Finish
records review for this installation (not browser connectivity) and the optional automatic
server start preference, disabled by default; Continue later skips
without recording it. Settings opens the same wizard. Use --wizard to reopen before
project selection, and --setup to create the shortcut as before. Storage configuration
copies only the existing stage 11 allowlist after confirmation; close every other EIDOS
instance and CLI. While a project is open, storage changes are disabled.
A registered or installed EIDOS extension ID is recovered when unambiguous. Multiple or
unknown IDs require explicit identification. Recognized old registrations may be switched
only after confirmation; unknown registrations are never overwritten. The old manifest
and data stay intact. The browser extension remains 0.2.22; native registration is not
proof of a working connection. Browser installation and automatic distribution through
Chrome Web Store are stage 15, after publication. No process is automatically stopped.

### Stage 13: Help & Guide
Open Help & Guide in the left navigation. Search the offline topics or select one
directly. The guide explains context, browser workflow, packages and rollback, analytics,
Codex, model advice, setup, data locations and troubleshooting. Related-screen buttons
navigate only; the guide never applies updates, runs commands or accesses private data.
The article content uses eidos_text.tr for the upcoming English/Polish localization.
The guide distinguishes recorded, estimated and unavailable measurements; delivery
format savings must not be interpreted as total AI consumption.

## Interface language

Settings → Interface language: select English or Polski, Save language and restart EIDOS. The explicit local preference is separate from project data. The offline guide is searchable in the active display language. Technical package states, identifiers, source code, commands and raw diagnostic output remain unchanged. No data migration is performed by choosing a language.

Chrome 0.2.23 adds a shared browser language preference in Connection, stored locally by Chrome. Reopen the popup after saving. Desktop and browser preferences are independent. Raw backend diagnostics and AI prompts remain unchanged. Upgrade the existing unpacked extension in its current directory and reload its existing entry; do not remove it. Chrome 0.2.24 displays the running version and opens the Chrome extensions page from both providers and outside conversations. Save or finish active tasks before manual reload; Chrome 0.2.25 reports its running version and identifies a managed-version mismatch through the native pairing channel. Only outside conversations, after explicit confirmation, may the extension reload itself. Finish active tasks first; session state may be lost.

## Windows developer installer (Stage 15)

Run the EXE as the current Windows user, after closing all EIDOS windows and tray processes. It installs into %LOCALAPPDATA%/Programs/EIDOS ENGINE, using a private Python runtime; Git must already be on PATH. It creates EIDOS ENGINE 1.0 desktop and Start Menu shortcuts and a per-user Windows uninstall entry. Unknown shortcuts or installation files are preserved. Upgrades require a verified intact managed install and retain the prior program directory. Uninstall retires the managed program directory to a recovery folder; it does not delete project or EIDOS user data. The old source installation and extension remain intact.

The managed extension directory is included already extracted. For an existing EIDOS Chrome extension, leave it installed and use Setup Wizard > Configure Chrome to review and switch the recognized host after closing the old server. For a first installation, select Load unpacked in chrome://extensions and choose the managed eidos-chrome directory, then pair. This development Chrome workflow still requires user approval and manual reload on extension updates. Store publication and code signing are release tasks; no browser policy is modified. Use **Copy Chrome extensions address** in Setup Wizard, then switch to Chrome and press Ctrl+L, Ctrl+V and Enter; the wizard does not launch a new browser window.

Build locally using the explicit trusted Conda Python 3.11 runtime and package-cache paths: python docs/eidos/eidos_build_windows.py --runtime "%CONDA_PREFIX%" --cache "PATH_TO_CONDA_PKGS" --output "EIDOS-ENGINE-Setup.exe". The build includes selected standard-library and runtime files, component notices and inventory; no site-packages or account data. The current build is unsigned and for local developer testing. Verify runtime redistribution notices and clean Windows installation before public release.

The installer now displays live installation phases after confirmation. The extraction bar measures files extracted; other phases indicate activity without estimating completion percentages. The responsive window closes when the installation succeeds or reports an error. It cannot be closed during the installation transaction. Run the developer installer with --self-test-progress to verify progress on a temporary test installation without touching Windows registration, user data or shortcuts.

### Managed installation controls

The Setup Wizard opened before a project is selected offers Choose project and start server when environment, storage and port checks allow it. It records the reviewed setup and opens the project chooser; the server starts once only after the user selects a project. Cancelling project selection starts nothing. The independent automatic startup checkbox stays visible in the wizard footer. In an open workspace the wizard starts the server for that workspace.

In a managed installation, Settings includes Uninstall EIDOS. Confirming closes EIDOS and its server, then the native launcher releases its instance guard and opens the standard uninstall confirmation. Cancelling leaves the installation intact. Uninstall retains user data, original source projects and browser profile. This button is not available in source-only installations.

### EIDOS User / DEV editions

Stage 15A: distributions default to User; the Windows builder accepts an explicit --edition dev switch and embeds the edition in the installation manifest. Source mode defaults to User. Project paths cannot target the managed product directory, private EIDOS/FableRealm storage, or recognized standalone installations even through an ancestor Git project. The common repository qualification check applies to plan, publication and restoration. DEV access is a local capability, not a Windows privilege boundary: DEV edition may enroll a separate salted passphrase stored in EIDOS/dev-auth-v1.json; unlock expires after 30 minutes, can be locked, and throttles repeated wrong entries. By default it is process-local; optional remembered DEV stores only a DPAPI-protected ticket under EIDOS/dev-session-v1.bin, bound to the current credential and original wall/monotonic deadline. Product operations must call DeveloperAccess.require(), revalidating the credential record, and require separate preview and confirmation. The future central THE AION identity, entitlements and signed distribution are planned, not implemented. User packages remain strict EIDOS v1. Build DEV and User for the same stable managed installation path, never silently change profiles or user data. Stage 15B will integrate reviewed product updates through a separate managed publication transaction.

Build with --edition dev for local DEV testing; default --edition user cannot enroll or unlock DEV. The System section follows Work and Analysis in a single scrollable sidebar and contains the DEV unlock/lock action only in the DEV edition. All navigation buttons use the same classic bevel and original pixel icons, with a sunken active state. The informational footer shows server status, the last Chrome report state, workspace safety and engine version; User edition is labelled there. Registration or a previous report does not imply a live browser connection. The Packages navigation label counts the currently listed entries when nonzero, refreshed on startup, package refresh and DEV access changes. Configure the separate passphrase locally, never in chat. By default restarting or changing project locks the session; an explicitly remembered DEV session restores only until the original deadline. Product updates require DEV and separate preview/confirmation.

### EIDOS DEV product updates (15B)

Product packages use strict v1 with category engine-update or extension-update. Only existing allowlisted text files in the managed DEV engine or active unpacked eidos-chrome directory may be replaced. No project, runtime, native launcher, edition marker, Chrome profile or new file targets. Manifest permission/configuration changes require a full installer. The local desktop must revalidate DeveloperAccess.require() at preview and staging; ordinary projects and browser/HTTP tools cannot publish these packages. The preview binds the package bytes and complete installed manifest. Stage a verified copy beside the installation, update its manifests, archive the original and a verified inverse strict-v1 package in EIDOS/product-updates, then close the server and desktop with exit 33. Native maintenance independently verifies the current and staged inventories, DEV edition, matching ticket and allowed changed paths, smoke-tests the staged runtime, and uses the existing managed publication transaction. Prior installation remains available. Both native maintenance handoffs explicitly use the system temporary directory as the working directory; the shortcut may start in the installation itself, which otherwise locks the directory on Windows. The isolated native maintenance regression test starts a child from an installation-like directory and verifies that the directory can be renamed while the child remains alive. A failed stage or publication is retained for diagnosis, never silently overwritten. DEV Packages > Recover product update verifies active managed installation, reviews pending copy/ticket and after confirmation moves only those fixed paths into a unique sibling recovery directory, never publishes or deletes them. A stale preview or invalid active installation blocks recovery. The next native installer and uninstaller block pending product paths before changing the installation; existing older installer binaries do not gain this guard from a Python product package. Open the archived rollback.eidos.json in Packages after successful publication to reverse the replacement. Active unpacked Chrome files may need a manual reload; the original bundled ZIP is not rewritten. Product updates are separate from project history and analytics. Full installer still required for new files, native changes and release signatures. Chrome automation is stage 15C; centralized account/license/distribution and signing are stage 16.5.

### Dedicated package inbox

Use Project package folder to open the active workspace inbox. DEV package folder is available only after DEV unlock. By default inboxes use LOCALAPPDATA/EIDOS/packages. A real existing `.eidos-packages` directory opts the active project into `.eidos-packages/projects` and `.eidos-packages/product`. Existing AppData packages are still visible with a `legacy/` catalog prefix. Copy packages into the matching directory and press Refresh. Open file supports individual external files; every install still requires preview and confirmation. Verified deliveries are archived and removed only if unchanged. Canonical rollback storage does not move. Exclude `.eidos-packages` from Git.

### EIDOS Chrome managed extension identity (15C)

The setup wizard verifies the managed unpacked manifest against the installation manifest and derives its expected Chromium ID from the absolute Windows folder path for keyless extensions. It displays the current file version and expected ID, not a claim that Chrome has loaded it. Managed Settings pairing opens the same wizard. Registration always requires explicit confirmation, protects unknown registrations, and never modifies Chrome profiles or policies. Unpacked first load and bootstrap reload still need Chrome's supported UI. Chrome 0.2.25 reports its running version, and mismatch reload requires explicit confirmation outside a conversation. Stage 15D preserves an optional DEV session for at most 30 minutes across EIDOS restarts using current-user Windows DPAPI. Explicit lock revokes the ticket, credential changes or expiry deny access, and restart does not extend expiry. Product confirmation and User-edition denial remain mandatory. This is a local capability, not a boundary against the Windows account owner.


### Windows window movement

The main desktop window enables Tk's Windows layered backing surface before it is shown, then restores full opacity (255). This lets the compositor move the window without repeatedly drawing its child widgets. Projects and Setup retain their original rendering surface. DEV polling still verifies authorizations and pending recovery state, but only changes widget options when values differ. Keep this behavior when adding desktop features; test title-bar dragging, resizing, minimize/restore, tray restore and DEV expiry. Programmatic movement is not a substitute for an interactive drag test.

All EIDOS-owned Tk windows share the Windows title-bar move limiter through eidos_classic_theme.configure_window_motion (automatically called by configure_classic; explicitly called for source-review dialogs). Native system dialogs remain unchanged. The move loop coalesces intermediate mouse-driven positions using the respective window HWND. At each new move/size loop, it queries the nearest monitor once and uses its configured refresh rate, capped at 120 Hz; missing or invalid values fall back to 60 Hz. The limit stays fixed during a single drag, so moving to another display uses its refresh rate on the next drag. It forwards resize, keyboard moves and other native placement messages, cancels stale pending positions and applies the final pending position only if the native geometry is still the expected drag geometry. Keep the native subclass callback alive until the HWND is destroyed. No opacity change occurs during dragging. Real mouse drag on the development machine reproduced lag in both Tk and Toplevel and recovered responsiveness with the 60 Hz limiter; snap, escape, resizing, tray and multi-monitor behavior still require interactive regression checks.

An interactive comparison on the development machine (120 Hz display) confirmed that 120 Hz looked best during slow dragging while fast dragging remained responsive. This is not a guarantee of higher refresh on every display or graphics driver; no changes to Windows display settings are made.

### Window placement and update continuation

Git inventory launches without a console window on Windows. Own Tk child windows center on the actual native parent rectangle and clamp to its monitor work area before mapping. A startup chooser or setup window with a hidden parent uses the last saved main-window placement; only first-run windows without saved geometry retain default placement. The visible project selector is transient to its owner. Main window geometry is saved outside the project at EIDOS/window-state-v1.json and restored on the nearest available monitor. After successful native product publication, the maintenance process releases its installation mutex and starts the installed launcher with --resume. The desktop validates the last registered Git project (or opens the selector if unavailable), restores geometry, restarts a previously running server and shows the Packages view. Failed publication does not restart automatically. Chrome may still require reload and DEV authorization still follows its own expiry rules.
