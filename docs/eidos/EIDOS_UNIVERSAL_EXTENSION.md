# EIDOS Universal Extension — stage 15E

## Implemented in 0.2.26

One installed Chrome extension already selects the ChatGPT or Claude view through its entry point. Shared core, localization and classic visual assets are reused. The two provider controllers remain separate. This release shares the workflow tab renderer and connection header, moves Claude connection controls into Settings, and aligns the Settings navigation and status presentation. Provider-specific interaction, response reading, draft handling, validation, attachment and task state remain unchanged.

## Implemented in 0.2.27 — functional parity, first slice

Shared core validates context proposals, scope variants, file sizes, limits and draft imports. Claude adds Minimal/Recommended/Extended choices, approved index search and explicit file selection, checks task and conversation before context export, and rejects stale proposals. Claude also accepts a manually pasted context request and local JSON draft file with explicit origin confirmation before preview. Both panels provide statistics refresh and a matched footer. Attachment format and manual task entry remain provider-specific. Static profiles, manual path selection, repair workflow, manual connection fallback and full common controller parity remain pending.

## Implemented in 0.2.28 — settings and repair

Claude supports static profile suggestions from its explicit task, manual paths, and an explicitly checked manual loopback port/token connection using the existing shared pairing preference. Profile and path lists and repair diagnostics share validation helpers with ChatGPT. Both paths verify snapshot file identity. Claude prepares a bounded repair message for classified draft errors, lets the author review it, and inserts it only into an empty or already matching composer; copying is a fallback. No automatic send. Native connection remains preferred when opted in, without automatic manual fallback.

## Planned: remaining functional parity

Use a common workflow and capability contract for Context, Answer, Package, Statistics and Settings. Keep provider adapters responsible for page detection, prompt insertion, visible response extraction, attachment and documented provider-specific capabilities. Preserve ChatGPT ZIP and Claude attachment/import paths until equivalence is verified. Bring common file selection, import, profile and draft controls into both views where supported; an unsupported operation must be explained, not silently simulated. Keep the existing manual send and desktop READY/apply boundaries.

## Implemented in 0.2.29 — Context Handoff, first working slice

In an active native Fable Realm workspace, the sending provider reviews a manually written checkpoint and the exact list of files in its current snapshot. The authenticated loopback server re-exports all verified current bytes without creating a new snapshot ID. A new destination tab receives a short-lived, tab-scoped session offer (15 minutes); the author opens EIDOS, reviews the checkpoint/files and explicitly accepts. No automatic message submission, no raw pairing token in the offer. Unrelated or stale snapshots, unsupported source paths, nonempty destination composer and changed workspace are rejected. The maximum source size is 750000 bytes for compatibility with the Claude converter. The original conversation remains intact.

The same task ID and snapshot ID are used in both providers. Only a task/context association already recorded for the sender can authorize the destination; acceptance is stored as an idempotent handoff event, not a second context-prepared event. Provider-specific replies count independently under the same task. A later attachment failure is not a successful delivery; existing retry/fallback remains available. Full conversation extraction, automatic semantic checkpoint, large-context chunking and handoff with manual pairing or portable workspaces are not included.

## Implemented in 0.2.30 - proposed checkpoint from visible conversation

Both adapters can propose an editable checkpoint from rendered messages starting at the first visible attachment of the current task. No model request is made. Light keeps the anchor and two recent turns (2500 characters), Smart keeps the anchor and five recent turns (8000 characters), and Visible history uses the anchor and up to 23 recent turns (11500 characters). The labels describe deterministic excerpt selection, not semantic summarization. Omitted or truncated excerpts are marked. The current JSON draft can be included only by explicit opt-in and is labeled unverified. Common credential patterns are masked on a best-effort basis; review and remove sensitive information before transferring. Missing or inaccessible task attachment requires a manual checkpoint. No hidden or unloaded conversation history is read. Existing task/snapshot identity, review and manual-send boundaries are unchanged.

## Planned: expanded Context Handoff

A task has a stable task_id across providers. A context_id identifies an immutable source snapshot; a new snapshot receives a new ID. Conversation state is scoped by provider, conversation_id and workspace_id, not just the current tab. Transferring a task creates a new provider conversation binding without overwriting the original. The user chooses the destination and reviews the transfer payload before attaching or inserting it; the extension never sends the message itself.

- Light: task objective, decisions, current progress and next action.
- Smart (default): Light plus selected current source files, relevant visible excerpts and pending draft/validation information.
- Full: explicitly selected available conversation material and relevant attachments, subject to size limits and review; no promise of hidden or inaccessible provider history.
- Use deterministic checkpoints from the existing task data when provider quota is exhausted; no model call is required for basic transfer. Optional later NOUS summarization is separate and consent-based.
- Exclude tokens, credentials, cookies, hidden instructions and unrelated private data. Do not silently persist full conversation histories. Show precisely what will leave the local workspace. No automatic transfer or submission.
- Preserve source snapshot identity and verify freshness against the selected project. If stale, distinguish historical context from refreshed current files. Never silently substitute sources for an existing draft; invalidate preview and revalidate the draft after context/project changes.
- Preserve incomplete or failed attachments as incomplete. Record the new conversation association only after the user confirms the handoff; cancellation preserves both original task and existing destination state.
- Keep one task history, with distinct provider/conversation events, separate estimated and reported usage and idempotent event IDs. Do not double count prior context delivery or infer hidden provider usage.
- Package installation, archival for statistics and developer access retain existing desktop controls.

## Acceptance and rollout

1. Shared shell (0.2.26): matching tabs, header and Settings navigation; prior workflows still operate.
2. Functional parity: shared context controls and draft/response handling with provider adapters; test unsupported capabilities explicitly.
3. Handoff: ChatGPT to Claude and Claude to ChatGPT, same task identity, canceled transfer, stale snapshot, changed workspace, missing excerpts and interrupted attachment; no automatic send and no session overwrite.
4. Statistics: one task across providers, no duplicate counters and preserved old history. Verify repeated transfers and offline recovery without paid AI calls.

Stage 2 has common context and settings controls in 0.2.28; attachment and composer adapters remain separate. Stage 3 now includes a manual or proposed visible-excerpt checkpoint + verified sources transfer; semantic summarization and Stage 4 reporting improvements remain planned.

## Checkpoint troubleshooting

ChatGPT also recognizes accepted-prompt and assistant-response search units and individually marked messages. Mixed-role wrappers are not exported as one turn. If the task attachment is not rendered, scroll to the original message with the EIDOS file and reopen the extension. An unrecognized conversation structure is reported separately. Manual checkpoint remains available.

Snapshot comparison uses exact path-to-SHA-256 membership independently of object order. Chrome session storage may reorder keys. Any changed, added, or missing path/hash still blocks acceptance; the server verifies current source bytes.

Handoff into ChatGPT inserts the reviewed message before ZIP attachment and rechecks the complete message afterwards. A composer containing only whitespace is treated as empty; changed user text is never overwritten. Unconfirmed insertion exposes an expanded manual review, retry and copy. A provider transfer preserves the latest requested task stage; destination draft-format instructions apply only to implementation or package requests. No automatic send.

Claude native task recovery retains at most 16 task attachment metadata records in local extension storage (workspace, conversation, task/snapshot identity, source hashes and names). It never persists prompt text, source contents or pairing token in recovery records. After extension reload it restores only the same active native workspace and a conversation containing its exact visible sent attachment names. Pre-upgrade sessions without saved recovery metadata cannot be reconstructed.

Version 0.2.35 shows a pending incoming handoff immediately on opening either provider popup: Context is selected, accept and cancel precede the reviewed checkpoint and file list, and ordinary context preparation is hidden until the offer is resolved. Explicit acceptance and manual send are unchanged.

Version 0.2.36 flattens generated checkpoints on the verified attachment anchor, removes recognized EIDOS control suffixes, deduplicates exact historical excerpts and preserves the original objective and latest visible user request within the selected scope. This is deterministic, not semantic summarization. Claude can re-associate an existing native conversation after pairing rotation using verified sent attachment metadata; native ChatGPT handoff recovery requires the exact workspace. Both statistics panes explicitly identify providers and show accepted provider/snapshot associations (not a count of re-transfers), while recorded replies and reported usage remain separate. Full browser regression and repeated live transfers remain final acceptance tests.

## Delivery archival
After successful project apply, keep canonical journal and backups in EIDOS data and mirror explicitly selected root/inbox packages into archive/eidos-updates/project/<run-id>. After a product publication, verify the installed manifest and changed file hashes before mirroring the exact package and inverse into archive/eidos-updates/product/<id>. Only unchanged working copies in approved root/inbox locations are removed. Staged, failed, changed, and external packages remain available. No existing journal or managed installation backup is moved.
