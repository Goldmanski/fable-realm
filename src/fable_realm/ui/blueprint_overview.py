from html import escape
import streamlit as st
from .blueprint_state import BLUEPRINT_SECTIONS, format_value, _select_blueprint_section
from .navigation import navigate_to, render_navigation
from .workflow_progress import render_workflow_progress
from .coauthor_panel import render_workflow_progress_palette


# ============================================================
# BLUEPRINT OVERVIEW
# ============================================================

def render_overview(
    blueprint,
    active_section,
    accepted_sections,
    sections_in_review,
    total_sections,
    progress_percentage,
):
    with st.container(key="blueprint_workspace_top"):
        render_navigation("blueprint", back_page="concept")
        render_workflow_progress(
            active_step=2,
            completed_items=accepted_sections,
            total_items=total_sections,
        )
        render_workflow_progress_palette()
    studio_locked = accepted_sections < total_sections

    with st.container(key="blueprint_overview"):
        with st.container(key="blueprint_topbar"):
            header_copy_column, header_progress_column, header_action_column = st.columns(
                [1.1, 2.2, 1.35],
                gap="medium",
            )

            with header_copy_column:
                st.html("""
                  <div class="blueprint-page-head">
                    <div class="blueprint-eyebrow">STORY DEVELOPMENT · STEP TWO</div>
                    <div class="blueprint-heading" style="position: relative;">The Story Blueprint<span class="fable-stage-subtitle" style="position: absolute; top: calc(100% + 6px); left: 0; display: block; font: 400 11px/1.4 Georgia, serif; color: rgba(224,214,196,.55); letter-spacing: normal; margin: 0; white-space: nowrap; pointer-events: none;">Develop your story’s structure.</span></div>
                  </div>
                """)

            with header_progress_column:
                st.html(f"""
                  <div class="blueprint-approval-copy blueprint-top-progress">
                    <div class="blueprint-approval-status">
                      <span><strong>{accepted_sections}</strong> of {total_sections} sections approved</span>
                      <span class="blueprint-approval-ready">{sections_in_review} ready for review</span>
                    </div>
                    <div class="blueprint-approval-progress" role="progressbar" aria-label="Approved story sections" aria-valuemin="0" aria-valuemax="{total_sections}" aria-valuenow="{accepted_sections}">
                      <div class="blueprint-approval-progress-fill" style="width:{progress_percentage:.1f}%"></div>
                    </div>
                  </div>
                """)

            with header_action_column:
                with st.container(key="blueprint_studio_action"):
                    if studio_locked:
                        st.html(
                            """
                            <div class="blueprint-locked-action" aria-disabled="true">
                                <span>CONTINUE TO STUDIO</span>
                                <span class="fable-button__lock" aria-label="Locked"></span>
                            </div>
                            """
                        )
                    else:
                        st.button(
                            "CONTINUE TO STUDIO  →",
                            key="blueprint_go_studio",
                            type="secondary",
                            use_container_width=True,
                            on_click=navigate_to,
                            args=("studio",),
                        )

        groups = [
            ("seed", "✦", "THE SPARK", "The heart of the idea", ("title", "synopsis", "genre")),
            ("world", "◎", "THE WORLD", "Where it all unfolds", ("world", "main_characters", "atmosphere")),
            ("arc", "↗", "THE STORY ARC", "What drives the tale", ("main_conflict", "plot_outline", "story_direction")),
        ]
        group_columns = st.columns(3, gap="small")
        for group_column, (group_key, group_number, group_title, group_note, section_names) in zip(group_columns, groups):
            with group_column:
                with st.container(key=f"blueprint_group_{group_key}"):
                    st.html(f"""
                      <div class="blueprint-group-head">
                        <div class="blueprint-group-mark">{group_number}</div>
                        <div><div class="blueprint-group-title">{group_title}</div>
                        <div class="blueprint-group-note">{group_note}</div></div>
                      </div>
                    """)
                    for section_name in section_names:
                        current = getattr(blueprint, section_name)
                        index = list(BLUEPRINT_SECTIONS).index(section_name) + 1
                        if current.accepted:
                            state = "ACCEPTED"
                            state_key = "accepted"
                        elif current.value:
                            state = "READY FOR REVIEW"
                            state_key = "review"
                        else:
                            state = "＋  NEEDS A FIRST DRAFT"
                            state_key = "draft"
                        excerpt = format_value(current.value) or format_value(current.source_value)
                        excerpt = " ".join(excerpt.split())
                        if len(excerpt) > 90:
                            excerpt = excerpt[:87].rsplit(" ", 1)[0] + "…"
                        if not excerpt:
                            excerpt = "A blank page, ready for your idea."
                        with st.container(key=f"blueprint_item_{section_name}"):
                            st.html(
                                f'<span class="blueprint-item-status-marker '
                                f'blueprint-item-status-marker--{state_key}" '
                                'aria-hidden="true"></span>'
                            )
                            button_type = "secondary"
                            if section_name == active_section:
                                button_type = "primary"
                            st.button(
                                f"**{index:02d} {BLUEPRINT_SECTIONS[section_name]}**\n\n{state}\n\n{excerpt}",
                                key=f"nav_{section_name}",
                                use_container_width=True,
                                type=button_type,
                                on_click=_select_blueprint_section,
                                args=(section_name,),
                            )



def render_approval(
    blueprint_service,
    project_id,
    user_id,
    accepted_sections,
    sections_in_review,
    total_sections,
    progress_percentage,
    revision,
):
    if accepted_sections == total_sections:
        approval_title = "Blueprint approved"
        approval_subtitle = (
            "Your story plan is complete."
        )
    elif sections_in_review > 0:
        approval_title = "Ready to move on?"
        approval_subtitle = "Accept every section in review at once."
    else:
        approval_title = "Approve finished sections"
        approval_subtitle = "Complete a draft to make it ready for approval."

    with st.container(key="blueprint_approval"):
        approval_summary_column, approval_progress_column, approval_action_column = st.columns(
            [1.0, 2.4, 1.35],
            gap="small",
        )

        with approval_summary_column:
            st.html(f"""
              <div class="blueprint-approval-copy">
                <div class="blueprint-approval-title">{approval_title}</div>
                <div class="blueprint-approval-subtitle">{approval_subtitle}</div>
              </div>
            """)

        with approval_progress_column:
            st.html(f"""
              <div class="blueprint-approval-copy">
                <div class="blueprint-approval-status">
                  <span><strong>{accepted_sections}</strong> of {total_sections} sections approved</span>
                  <span class="blueprint-approval-ready">{sections_in_review} ready for review</span>
                </div>
                <div class="blueprint-approval-progress" role="progressbar" aria-label="Approved story sections" aria-valuemin="0" aria-valuemax="{total_sections}" aria-valuenow="{accepted_sections}">
                  <div class="blueprint-approval-progress-fill" style="width:{progress_percentage:.1f}%"></div>
                </div>
              </div>
            """)

        with approval_action_column:
            if accepted_sections == total_sections:
                approval_button_label = "BLUEPRINT APPROVED  ✓"
                approval_button_disabled = True
            elif sections_in_review > 0:
                if sections_in_review == 1:
                    approval_button_label = "ACCEPT LAST SECTION  →"
                else:
                    approval_button_label = f"ACCEPT ALL {sections_in_review} SECTIONS  →"
                approval_button_disabled = False
            else:
                approval_button_label = "COMPLETE A DRAFT TO CONTINUE"
                approval_button_disabled = True

            if approval_button_disabled:
                st.html(
                    f"""
                    <div class="blueprint-locked-action blueprint-approval-inactive-action" aria-disabled="true">
                        <span>{escape(approval_button_label)}</span>
                    </div>
                    """
                )
            elif st.button(
                approval_button_label,
                key="blueprint_approve_all",
                use_container_width=True,
            ):
                try:
                    blueprint_service.accept_all(project_id, user_id, expected_revision=revision)
                    if accepted_sections + sections_in_review >= total_sections:
                        st.session_state["blueprint_scroll_to_studio"] = True
                    st.rerun()
                except Exception as error:
                    st.error(f"Could not approve sections: {error}")


# ============================================================
# MANUAL TESTS
# ============================================================
# 1. Accept one section and check its marker and the progress count.
# 2. Approve the remaining sections. Studio should now be available.
