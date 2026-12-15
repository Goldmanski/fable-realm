# ============================================================
# IMPORTS
# ============================================================

import streamlit as st

from .coauthor_concept_review import icon
from .coauthor_theme import BIOS_TAB_ACTIVE, BIOS_TABS_BLUE, BIOS_TEXT, COAUTHOR_FONT

from ..application.coauthor_impact_assessment import (
    assess_dialogue_impact,
    assessment_fingerprint,
)


# ============================================================
# DIALOGUE CHANGE PREVIEW
# ============================================================

def clear_preview():
    # A report is meaningful only while its exact proposal is being reviewed.
    st.session_state.pop("studio_pending_dialogue_preview", None)
    st.session_state.pop("studio_dialogue_impact_report", None)
    st.session_state.pop("studio_dialogue_impact_error", None)
    st.session_state.pop("studio_dialogue_impact_key", None)


@st.dialog("Story Impact Analysis", width="large")
def show_dialogue_preview(change, context, context_error, story_ai_service, model):
    st.html(f"""
        <style>
        .st-key-studio_impact_nav [data-testid="stHorizontalBlock"] {{
            gap: 0;
            background: {BIOS_TABS_BLUE};
            overflow-x: auto;
        }}
        .st-key-studio_impact_nav [data-testid="stColumn"] {{
            flex: 0 0 auto;
            width: auto;
        }}
        .st-key-studio_impact_nav button, .studio-impact-active {{
            display: flex;
            align-items: center;
            min-height: 28px;
            padding: 0 10px;
            border: 0;
            border-radius: 0;
            color: {BIOS_TEXT};
            font: 12px {COAUTHOR_FONT};
            white-space: nowrap;
        }}
        .st-key-studio_impact_nav button {{
            background: transparent;
        }}
        .st-key-studio_impact_nav button p {{
            font: inherit;
        }}
        .st-key-studio_impact_nav button:is(:hover, :focus-visible) {{
            background: #d8d2c4;
            color: #24252e;
        }}
        .studio-impact-active {{
            background: {BIOS_TAB_ACTIVE};
        }}
        </style>
    """)
    with st.container(key="studio_impact_nav"):
        home, dialogue, impact = st.columns(3)
        if home.button("TARS HOME", key="studio_impact_home"):
            st.session_state["studio_tars_paused_impact"] = change
            st.session_state.pop("studio_pending_dialogue_preview", None)
            st.rerun()
        if dialogue.button("DIALOGUE REVIEW", key="studio_impact_dialogue"):
            clear_preview()
            st.rerun()
        with impact:
            st.html('<span class="studio-impact-active" aria-current="page">IMPACT ANALYSIS</span>')

    # Show the exact text that the author accepted in the conversation.
    st.caption("DIALOGUE CHANGE · PREVIEW")
    current, proposed = st.columns(2)
    with current:
        st.subheader("Current")
        st.write(change.before)
    with proposed:
        st.subheader("Proposed")
        st.write(change.after)

    # These elements are candidates for assessment, not confirmed conflicts.
    st.subheader("Related context")
    if context_error:
        st.error(f"Could not inspect the selected dialogue: {context_error}")
    else:
        st.caption(f"{context.chapter_title} › {context.scene_title}")
        st.caption("Scope: speaker, scene narration and adjacent dialogue lines.")
        for element in context.elements:
            with st.expander(element.title):
                st.caption(element.reason)
                st.write(element.content)

    # The report belongs to one exact preview and is discarded when it changes.
    report = st.session_state.get("studio_dialogue_impact_report")
    if context:
        fingerprint = assessment_fingerprint(change, context)
    else:
        fingerprint = None
    if st.session_state.get("studio_dialogue_impact_key") != fingerprint:
        st.session_state.pop("studio_dialogue_impact_report", None)
        st.session_state.pop("studio_dialogue_impact_error", None)
        st.session_state["studio_dialogue_impact_key"] = fingerprint
        report = None
    elif report is not None and report.fingerprint != fingerprint:
        st.session_state.pop("studio_dialogue_impact_report", None)
        report = None

    st.subheader("TARS assessment")
    if context is not None and st.button("Assess narrative impact"):
        # A new attempt replaces the previous report even when the call fails.
        st.session_state.pop("studio_dialogue_impact_report", None)
        report = None
        try:
            with st.spinner("TARS is assessing the provided context..."):
                report = assess_dialogue_impact(story_ai_service, change, context, model)
            st.session_state["studio_dialogue_impact_report"] = report
            st.session_state.pop("studio_dialogue_impact_error", None)
        except Exception:
            st.session_state["studio_dialogue_impact_error"] = (
                "TARS could not complete a reliable assessment. Please try again."
            )

    error = st.session_state.get("studio_dialogue_impact_error")
    if error and context is not None:
        st.warning(error)
    if report is None:
        st.info("Narrative continuity and risk levels have not been assessed.")
    else:
        st.write(report.summary)
        st.caption("Level I is optional editorial feedback. Level II flags a possible mismatch for review.")
        if not report.findings:
            st.write("TARS found no specific issues or editorial observations in the supplied context.")
        for finding in report.findings:
            if finding.category == 'observation':
                label = 'Editorial observation'
            else:
                label = 'Potential conflict'
            st.html(f'<b style="color:#59b96d">{icon(finding.level, terminal=True)} [{finding.level}] {label.upper()}</b>')
            with st.expander(finding.title):
                st.write(finding.explanation)
                st.caption("Excerpt from the proposed dialogue")
                st.write(finding.proposal_excerpt)
                source = finding.evidence_kind.replace("_", " ").capitalize()
                st.caption(f"Related evidence · {source}")
                st.write(finding.evidence)
                if finding.compatible_reading:
                    st.caption("How both passages can fit")
                    st.write(finding.compatible_reading)

    st.caption("Levels reflect TARS's suggestions within the listed context. Other scenes and structural impact were not assessed.")
    # Saving stays disabled until the approval flow is implemented.
    st.button("Approve", disabled=True, help="Available after impact analysis and saving are implemented.")

    if st.button("Cancel edit"):
        # Discard both the preview and the draft for this dialogue line.
        clear_preview()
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


# ============================================================
# MANUAL TESTS
# ============================================================

if __name__ == "__main__":

    from types import SimpleNamespace
    from unittest.mock import MagicMock, patch
    from inspect import unwrap

    # --------------------------------------------------------
    # TEST RETURN TO TARS AND CANCEL AN EDIT
    # --------------------------------------------------------

    change = SimpleNamespace(
        project_id="project", story_id="story", scene_id="scene", line_id="line",
        before="Original", after="Proposed",
    )
    key = ("project", "story", "scene", "line")
    drafts = {key: "draft"}
    session = {"studio_dialogue_drafts": drafts}

    # Exercise the dialog body with simulated controls and no browser session.
    preview = unwrap(show_dialogue_preview)
    with patch("__main__.st") as interface:
        interface.session_state = session
        interface.button.return_value = False
        home, dialogue, impact, current, proposed = [MagicMock() for _ in range(5)]
        interface.columns.side_effect = [(home, dialogue, impact), (current, proposed)] * 2
        home.button.return_value = False
        dialogue.button.return_value = True
        session["studio_pending_dialogue_preview"] = change
        session["studio_dialogue_impact_error"] = "Review failed"
        preview(change, None, "Missing context", None, "test")
        assert key in drafts
        assert "studio_pending_dialogue_preview" not in session
        assert "studio_dialogue_impact_error" not in session

        dialogue.button.return_value = False
        interface.button.side_effect = lambda label, **kwargs: label == "Cancel edit"
        session["studio_pending_dialogue_preview"] = change
        session["studio_coauthor_current_output"] = {"context_signature": "scene"}
        preview(change, None, "Missing context", None, "test")
        assert key not in drafts
        assert "studio_pending_dialogue_preview" not in session
        assert session["studio_coauthor_current_output"]["context_signature"] == "scene"

    print("RETURN TO TARS AND CANCEL AN EDIT PASSED")

    print("\n--- ALL TESTS PASSED ---")
