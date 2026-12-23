# EIDOS 13D — task activity

EIDOS Chrome 0.2.9 sends bounded events to the existing localhost server
using the current pairing. Events use the same schema and workspace key
as EIDOS Analytics 13B. Start or restart the updated tool server with its
usual options. To read activity totals, run from the project directory.

    python -m tools.eidos.analytics.activity

A task starts when EIDOS prepares its initial context. Its identity survives
browser and server restarts using the existing context recovery. Approved
supplements retain that task identity. Preparing and attaching an additional
ZIP to the composer are separate events. Attachment to the composer does not
confirm that a message was sent.

Model invocations in Chrome correspond to completed, recognized model replies
read by the extension. The extension records an invocation once per stable
reply identity and associates later preview and build attempts with it while
the draft is unchanged. Choose the visible model manually before reading if
the UI does not expose a recognized model ID on the response. A missing model
label stays unknown. If EIDOS cannot match a stable message identifier and
confirm the sent ZIP in this conversation, the draft is still readable.
The invocation is not counted in that case.

The extension records follow-up replies, ZIP retry requests, corrections
inserted into the composer and local validation outcomes. The count of
follow-up replies is separate from the count of retry requests. Model access
comes from the active ChatGPT tab, so this adapter cannot observe unvisited
replies or internal provider calls. Other adapters can use the shared
task_store functions with their own stable source identities.

If the analytics endpoint is temporarily unavailable, Chrome keeps pending
metadata for the same pairing and tries again when EIDOS reconnects. A repeat
with the same event ID does not create another record. An explicit new
validation attempt receives its own ID. The analytics payload excludes prompts,
answers, ZIP bytes, code, paths, session tokens and raw ChatGPT message IDs.


## Label existing replies

Use the task ID or its unique prefix. First inspect the numbered replies.
Then fill the known models for the matching rows in one transaction.

    python -m tools.eidos.analytics.activity --task TASK_PREFIX
    python -m tools.eidos.analytics.activity --task TASK_PREFIX --label 1 instant --label 2 thinking

An existing different label causes the command to fail. Repeating the same
labels is safe. Reading a reply again in Chrome can also fill its missing
label. The original observation and linked validation keep their IDs.

## Claude 0.2.15

The Claude Chrome adapter uses the same authenticated metadata endpoint with
source chrome-claude and provider claude. Existing requests without source
remain ChatGPT. Claude model labels are explicitly selected or entered by the
user; an absent label remains unknown. Observed replies and additional JSON
context documents are recorded separately. No prompt, source text or actual
token values are inferred. The legacy CLI reply-label command remains ChatGPT-only.
