import hashlib
import streamlit as st
from .blueprint_state import BLUEPRINT_SECTIONS, format_value, parse_value, _request_blueprint_overview


# ============================================================
# BLUEPRINT EDITOR
# ============================================================

def render_editor(
    blueprint_service,
    project_id,
    user_id,
    active_section,
    section,
    editor_revision,
    accepted_sections,
    total_sections,
    revision,
    displayed_revision,
):
    section_number = list(BLUEPRINT_SECTIONS).index(active_section) + 1
    label = BLUEPRINT_SECTIONS[active_section]
    if section.accepted:
        status_label = "ACCEPTED"
        status_icon_html = (
            '<span class="blueprint-status-check" aria-hidden="true">✓</span>'
        )
        editor_note = "This section has been approved."
    elif section.value:
        status_label = "READY FOR REVIEW"
        # st.html sanitizes inline SVG in this status chip. Render the
        # exact map loop through the shared CSS icon class instead.
        status_icon_html = (
            '<span class="blueprint-status-loop" aria-hidden="true"></span>'
        )
        editor_note = "Review the draft, then save your edits or approve it."
    else:
        status_label = "NEEDS A FIRST DRAFT"
        status_icon_html = ""
        editor_note = "Write your draft here, then save it before approval."

    st.html(f"""
      <div class="blueprint-section-meta">
        <div><div class="blueprint-panel-kicker">SECTION {section_number:02d} / {total_sections:02d}</div>
        <div class="blueprint-panel-title">{label}</div>
        <div class="blueprint-editor-note">{editor_note}</div></div>
        <div class="blueprint-status-chip" style="display:inline-flex;align-items:center;gap:5px;">{status_icon_html}{status_label}</div>
      </div>
    """)

    saved_text = format_value(section.value)
    saved_key = hashlib.sha256(saved_text.encode("utf-8")).hexdigest()[:12]
    current_value = st.text_area(
        "Edit your proposal",
        value=saved_text,
        height=220,
        label_visibility="collapsed",
        key=f"blueprint_editor_{project_id}_{active_section}_{editor_revision}_{saved_key}",
        placeholder=f"Develop the {label.lower()} for your story…",
    )
    has_changes = current_value != saved_text

    overview_column, save_column, accept_column = st.columns(
        [0.34, 1.0, 1.0],
        gap="small",
    )
    with save_column:
        with st.container(key="blueprint_save_action"):
            if not has_changes:
                st.html(
                    """
                    <div class="blueprint-locked-action" aria-disabled="true">
                        <span>SAVE DRAFT</span>
                    </div>
                    """
                )
            elif st.button("SAVE DRAFT", key=f"save_{active_section}", use_container_width=True):
                try:
                    blueprint_service.update_section(
                        project_id=project_id,
                        section_name=active_section,
                        value=parse_value(active_section, current_value),
                        user_id=user_id,
                        expected_revision=revision,
                    )
                    st.session_state["blueprint_editor_revision"] = editor_revision + 1
                    st.rerun()
                except Exception as error:
                    st.error(f"Could not save changes: {error}")

    with overview_column:
        with st.container(key="blueprint_overview_action"):
            st.button(
                "OVERVIEW  ↑",
                key="blueprint_back_to_overview",
                type="secondary",
                use_container_width=True,
                on_click=_request_blueprint_overview,
            )

    with accept_column:
        can_accept = bool(section.value) and not has_changes and not section.accepted

        def accept_active_section():
            # The callback can be invoked only for a section that is
            # still eligible for approval in the current render.
            if not can_accept:
                return

            try:
                blueprint_service.accept_section(
                    project_id=project_id,
                    section_name=active_section,
                    user_id=user_id,
                    expected_revision=displayed_revision,
                )
                if accepted_sections + 1 >= total_sections:
                    st.session_state["blueprint_scroll_to_studio"] = True
                st.session_state.pop("_blueprint_accept_error", None)
            except Exception as error:
                st.session_state["_blueprint_accept_error"] = (
                    f"Could not accept section: {error}"
                )

        # Keep the accept widget's kind and DOM identity unchanged.
        # A CSS marker controls the locked appearance without switching
        # the Streamlit button from primary to secondary after approval.
        with st.container(key=f"blueprint_accept_action_{active_section}"):
            # Choose the first label when acceptance is allowed, otherwise the second.
            accept_state = "ready" if can_accept else "locked"
            st.html(
                f'<span class="blueprint-accept-state-marker '
                f'blueprint-accept-state-marker--{accept_state}" '
                'aria-hidden="true"></span>'
            )
            st.button(
                "ACCEPT THIS SECTION  →",
                key=f"accept_{active_section}",
                type="primary",
                use_container_width=True,
                disabled=not can_accept,
                on_click=accept_active_section,
            )


    accept_error = st.session_state.pop("_blueprint_accept_error", None)
    if accept_error:
        st.error(accept_error)



    return has_changes


# ============================================================
# MANUAL TESTS
# ============================================================
# 1. Change an accepted title. Verify the Save button activates and the previous text is preserved until saving.
# 2. Save and accept. Reopen the title and compare the stored value.
