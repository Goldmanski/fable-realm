# ============================================================
# IMPORTS
# ============================================================

import streamlit as st


# ============================================================
# DIALOGUE CHANGE PREVIEW
# ============================================================

@st.dialog("Story Impact Analysis", width="large")
def show_dialogue_preview(change):
    # Show the exact text that the author accepted in the conversation.
    st.caption("DIALOGUE CHANGE · PREVIEW")
    current, proposed = st.columns(2)
    with current:
        st.subheader("Current")
        st.write(change.before)
    with proposed:
        st.subheader("Proposed")
        st.write(change.after)

    # Saving stays disabled until impact analysis and the approval flow exist.
    st.info("Impact analysis is not available yet. Related elements and risk levels have not been assessed.")
    st.button("Approve", disabled=True, help="Available after impact analysis and saving are implemented.")

    back, cancel = st.columns(2)
    if back.button("Back to TARS"):
        # Keep the draft so the author can continue the conversation.
        st.session_state.pop("studio_pending_dialogue_preview", None)
        st.rerun()

    if cancel.button("Cancel edit"):
        # Discard both the preview and the draft for this dialogue line.
        st.session_state.pop("studio_pending_dialogue_preview", None)
        key = (change.project_id, change.story_id, change.scene_id, change.line_id)
        st.session_state.get("studio_dialogue_drafts", {}).pop(key, None)

        # Replace the previous preview message while keeping its scene context.
        output = st.session_state.get("studio_coauthor_current_output")
        if output:
            st.session_state["studio_coauthor_current_output"] = {
                "context_signature": output.get("context_signature"),
                "text": "The edit was cancelled. The original dialogue is unchanged.",
            }
        st.rerun()
