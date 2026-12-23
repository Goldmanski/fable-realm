# EIDOS ENGINE desktop

Use the Windows environment that runs THE AION. From the repository root, create or repair the **EIDOS ENGINE** desktop shortcut:

```powershell
python -m src.fable_realm.ui.eidos_desktop --setup
```

Open the shortcut or run the same module without `--setup`. The native window opens **Analytics**, **Packages**, and **Update history**. Refresh the current view from its toolbar. Custom dates use YYYY-MM-DD and include both boundaries. The selected workspace is the repository that supplied the module. Setup refuses to replace an unrelated shortcut with the same name or one created for another workspace.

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

In **Packages**, use **Open file…** to select a local .eidos.json outside the catalog. **Preview** reads the package again and shows changes only for READY. Added lines are green and removed lines are red. A partial preview requires a full CLI preview before approval. Refresh rechecks the selected file. Use **Preview → Install** in Packages or select a completed installation in Update history and choose **Preview rollback → Roll back**. Review all affected files, including removals. Only a complete READY preview enables confirmation. Cancel or refresh clears approval. The local EIDOS process rechecks the fingerprint and file state. It uses the same locking, backups and archive as the terminal. Check the report for archive warnings. Restart the affected application after code changes. Do not terminate an operation in progress.

## Static quality checks

A complete READY package preview now shows QUALITY PASS, WARN or FAIL above the diff. The same check runs again before installation. It inspects the proposed result bytes in memory, checks Python compilation and JSON parsing including duplicate object keys, and uses the local Git source inventory to detect newly unresolved local imports and suggest tests by filename. Invalid Python, malformed JSON or duplicate JSON object keys block installation in the desktop. New unresolved local imports also block desktop installation; an unavailable inventory is reported as UNVERIFIED and is advisory. Dynamic imports and imported attributes are not checked. This is not a security sandbox or a functional test. No proposed code, test, database operation or AI request is executed. Review the diff and run appropriate tests separately on a genuinely isolated environment. CLI and Chrome retain their existing validation and permissions.

## Model advice

Choose a task scope in **Model advice**. Small, well-defined work starts with Instant; complex or uncertain work starts with Thinking. The history covers the last 30 local days and counts each Chrome task once if all recorded replies have the same explicit model label. Unknown, mixed and automatic labels are excluded. The clean-build rate describes tasks with a recorded build result and no recorded validation rejection; it does not measure functional correctness. A small task is advised to use Thinking if both Instant and Thinking have at least ten build-outcome tasks and Thinking leads by at least 25 percentage points. These are conservative heuristic thresholds, not a statistical test. History lacks task categories and controlled comparisons. No model is switched, no AI request is sent, and no data is written. Refresh after recording new tasks.

## Projects (manual multi-provider workbench)

Use Projects to choose a local Git root, enter a task and select existing source files, or use Suggest files to review a proposed list. Choose ChatGPT or Claude, export ZIP and copy the prompt, then attach and paste manually in the selected AI interface. Copy its JSON object without code fences and choose Paste JSON draft. Review the diff before Install. The package is bound to the exact selected root and archived as a workspace envelope; ordinary Fable Realm packages remain unchanged. The portable scope permits replacements in selected sources only. Existing EIDOS validation, transaction, backups and project-scoped history are reused. The Projects window can preview and roll back portable installations in the selected root. The root must be selected again each time; project discovery, Chrome automation for Claude, generic import validation and reported provider usage are not implemented. Suggestions rank Git-tracked source paths and include direct Python imports, matching tests and project instructions. Data/JSON/TXT files are not auto-selected. If no relevant filename is found, select sources manually. The list is reviewed before export. No provider API requests or target project code are executed. Portable envelopes are excluded from the legacy script comparison; provider usage is not measured.

## Local verification

1. Run setup twice. Open **EIDOS ENGINE** from the desktop while THE AION is stopped.
2. Select **7 days** in Analytics. Compare counts and coverage with EIDOS ANALYTICS in THE AION for the same dates. Select **Custom**, enter a valid range and press **Refresh**. Reverse the range to see validation.
3. In **Packages**, select a sample and read its validation. In **Update history**, select a run and inspect the file states and backups.
4. With the launcher update installed, start **THE AION — Local DEV** normally. Press **E** and then **N** in its terminal. The native viewer should open and the terminal should still support the existing DEV code renewal.
