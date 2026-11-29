from textwrap import dedent

import streamlit as st

from src.fable_realm.ui.navigation import render_navigation

DEFAULT_MODEL = "gpt-4o"

BLUEPRINT_SECTIONS = {
    "title": "Title",
    "synopsis": "Synopsis",
    "genre": "Genre",
    "world": "World",
    "main_characters": "Main Characters",
    "atmosphere": "Atmosphere",
    "main_conflict": "Main Conflict",
    "plot_outline": "Plot Outline",
    "story_direction": "Story Direction",
}

LIST_SECTIONS = [
    "main_characters",
    "plot_outline",
]


def format_value(value):

    if isinstance(value, list):
        return "\n".join(value)

    return value or ""


def parse_value(section_name, value):

    if section_name in LIST_SECTIONS:
        return [
            line.strip()
            for line in value.splitlines()
            if line.strip()
        ]

    return value.strip()


def render_blueprint(services, user_id):

    project_id = st.session_state.get("concept_project_id")

    if project_id is None:
        st.error("No active project found.")
        return

    blueprint_service = services["blueprint_service"]
    project_creation_service = services["project_creation_service"]

    # LOAD OR GENERATE BLUEPRINT

    blueprint = blueprint_service.get_blueprint(
        project_id=project_id,
        user_id=user_id,
    )

    if blueprint is None:

        try:

            with st.spinner("Generating your Story Blueprint..."):

                _, blueprint = project_creation_service.generate_project_blueprint(
                    project_id=project_id,
                    model=DEFAULT_MODEL,
                    user_id=user_id,
                )

        except Exception as error:
            st.error(f"Could not generate the Blueprint: {error}")
            return

    # INITIALIZE SELECTED SECTION

    if "blueprint_active_section" not in st.session_state:
        st.session_state["blueprint_active_section"] = "title"

    active_section = st.session_state["blueprint_active_section"]

    if active_section not in BLUEPRINT_SECTIONS:
        active_section = "title"
        st.session_state["blueprint_active_section"] = active_section

    # EDITOR REVISION

    editor_revision = st.session_state.get(
        "blueprint_editor_revision",
        0,
    )

    # CUSTOM STYLING

    st.markdown(
        dedent(
            """
            <style>
            .blueprint-progress {
                height: 5px;
                width: 100%;
                background: rgba(255,255,255,0.10);
                border-radius: 10px;
                overflow: hidden;
                margin: 8px 0 20px 0;
            }

            .blueprint-progress-fill {
                height: 100%;
                background: #B89A62;
                border-radius: 10px;
            }

            .blueprint-summary {
                display: grid;
                grid-template-columns: repeat(3, 1fr);
                gap: 12px;
                margin: 20px 0;
            }

            .blueprint-stat {
                background: rgba(255,255,255,0.035);
                border: 1px solid rgba(255,255,255,0.09);
                border-radius: 10px;
                padding: 15px 18px;
            }

            .blueprint-stat-label {
                font-size: 11px;
                letter-spacing: 1.2px;
                color: #999999;
                text-transform: uppercase;
            }

            .blueprint-stat-value {
                font-size: 26px;
                font-weight: 600;
                margin-top: 5px;
            }

            .blueprint-label {
                font-size: 11px;
                font-weight: 600;
                letter-spacing: 1.2px;
                color: #B89A62;
                margin: 12px 0 8px 0;
            }
            </style>
            """
        ),
        unsafe_allow_html=True,
    )

    # PAGE HEADER

    header_column, back_column = st.columns([5, 1])

    with header_column:

        st.title("Story Blueprint")

        st.caption("FORGE A FABLE / STORY DEVELOPMENT")

    with back_column:

        if st.button("← Concept", use_container_width=True):

            st.session_state["current_page"] = "concept"
            st.rerun()

    st.write(
        "Shape your story. Review the proposals, "
        "refine the details and decide what becomes part of your story."
    )

    # PROGRESS SUMMARY

    accepted_sections = 0
    sections_in_review = 0
    sections_missing = 0

    for section_name in BLUEPRINT_SECTIONS:

        section = getattr(blueprint, section_name)

        if section.accepted:
            accepted_sections += 1

        elif section.value:
            sections_in_review += 1

        else:
            sections_missing += 1

    total_sections = len(BLUEPRINT_SECTIONS)

    progress_percentage = accepted_sections / total_sections * 100

    st.html(
        f"""
        <div class="blueprint-summary">

            <div class="blueprint-stat">
                <div class="blueprint-stat-label">Sections</div>
                <div class="blueprint-stat-value">{total_sections}</div>
            </div>

            <div class="blueprint-stat">
                <div class="blueprint-stat-label">Accepted</div>
                <div class="blueprint-stat-value">{accepted_sections}</div>
            </div>

            <div class="blueprint-stat">
                <div class="blueprint-stat-label">In Review</div>
                <div class="blueprint-stat-value">{sections_in_review + sections_missing}</div>
            </div>

        </div>

        <div class="blueprint-progress">
            <div class="blueprint-progress-fill"
                 style="width: {progress_percentage}%;">
            </div>
        </div>
        """
    )

    st.divider()

    # WORKSPACE

    navigation_column, editor_column = st.columns(
        [1, 2.6],
        gap="large",
    )

    # LEFT: STORY STRUCTURE

    with navigation_column:

        st.caption("STORY STRUCTURE")

        st.markdown("**Blueprint sections**")

        with st.container(key="blueprint_navigation"):

            for index, (section_name, label) in enumerate(
                BLUEPRINT_SECTIONS.items(),
                start=1,
            ):

                section = getattr(blueprint, section_name)

                if section.accepted:
                    status = "✓"
                elif section.value:
                    status = "●"
                else:
                    status = "○"

                button_label = f"{index:02d}  {label}    {status}"

                if st.button(
                    button_label,
                    key=f"nav_{section_name}",
                    use_container_width=True,
                    type=(
                        "primary"
                        if section_name == active_section
                        else "secondary"
                    ),
                ):

                    st.session_state["blueprint_active_section"] = section_name
                    st.rerun()

        st.divider()

        st.caption("BLUEPRINT STATUS")

        st.write(f"Accepted: **{accepted_sections} / {total_sections}**")
        st.write(f"Needs review: **{sections_in_review}**")
        st.write(f"Needs content: **{sections_missing}**")

    # RIGHT: ACTIVE SECTION EDITOR

    with editor_column:

        section = getattr(blueprint, active_section)
        label = BLUEPRINT_SECTIONS[active_section]

        section_number = list(BLUEPRINT_SECTIONS).index(active_section) + 1

        # SECTION HEADER

        st.caption(
            f"SECTION {section_number:02d} / {total_sections}"
        )

        title_column, status_column = st.columns([3, 1])

        with title_column:
            st.subheader(label)

        with status_column:

            if section.accepted:
                st.success("Accepted")
            elif section.value:
                st.warning("In review")
            else:
                st.info("Needs content")

        # ORIGINAL CONCEPT

        st.markdown(
            '<div class="blueprint-label">ORIGINAL CONCEPT</div>',
            unsafe_allow_html=True,
        )

        with st.container(key="blueprint_original"):

            if section.source_value is not None:
                st.write(format_value(section.source_value))
            else:
                st.caption(
                    "No direct source value. "
                    "This section was generated from the approved Concept."
                )

        # BLUEPRINT PROPOSAL

        st.markdown(
            '<div class="blueprint-label">BLUEPRINT PROPOSAL</div>',
            unsafe_allow_html=True,
        )

        current_value = st.text_area(
            "Edit your proposal",
            value=format_value(section.value),
            height=260,
            label_visibility="collapsed",
            key=f"blueprint_editor_{active_section}_{editor_revision}",
        )

        has_changes = current_value != format_value(section.value)

        # SAVE AND ACCEPT

        save_column, accept_column = st.columns(2)

        with save_column:

            if st.button(
                "Save changes",
                key=f"save_{active_section}",
                use_container_width=True,
                disabled=not has_changes,
            ):

                try:

                    new_value = parse_value(
                        active_section,
                        current_value,
                    )

                    blueprint_service.update_section(
                        project_id=project_id,
                        section_name=active_section,
                        value=new_value,
                        user_id=user_id,
                    )

                    st.session_state["blueprint_editor_revision"] = editor_revision + 1
                    st.rerun()

                except Exception as error:
                    st.error(f"Could not save changes: {error}")

        with accept_column:

            if st.button(
                "Accept section",
                key=f"accept_{active_section}",
                type="primary",
                use_container_width=True,
                disabled=(
                    not section.value
                    or has_changes
                    or section.accepted
                ),
            ):

                try:

                    blueprint_service.accept_section(
                        project_id=project_id,
                        section_name=active_section,
                        user_id=user_id,
                    )

                    st.rerun()

                except Exception as error:
                    st.error(f"Could not accept section: {error}")

        if has_changes:
            st.caption("Save your changes before accepting this section.")

        # AI CO-AUTHOR

        st.divider()

        st.markdown("### ✨ AI Co-Author")

        st.caption(
            "Ask AI to refine the selected section while preserving "
            "the rest of your Blueprint."
        )

        instruction_column, action_column = st.columns([4, 1])

        with instruction_column:

            instruction = st.text_input(
                "AI instruction",
                placeholder="What would you like to improve?",
                key=f"ai_instruction_{active_section}",
                label_visibility="collapsed",
            )

        with action_column:

            improve_clicked = st.button(
                "Improve",
                key=f"improve_{active_section}",
                use_container_width=True,
            )

        if improve_clicked:

            if not instruction.strip():
                st.warning("Enter an instruction for AI.")

            elif has_changes:
                st.warning(
                    "Save your manual changes before asking AI to improve this section."
                )

            else:

                try:

                    with st.spinner("AI is refining your section..."):

                        blueprint_service.generate_section_update(
                            project_id=project_id,
                            section_name=active_section,
                            user_instruction=instruction,
                            model=DEFAULT_MODEL,
                            user_id=user_id,
                        )

                    st.session_state["blueprint_editor_revision"] = editor_revision + 1
                    st.rerun()

                except Exception as error:
                    st.error(f"Could not improve section: {error}")

    # BLUEPRINT APPROVAL

    st.divider()

    approval_column, action_column = st.columns([3, 2])

    with approval_column:

        st.subheader("Blueprint approval")

        st.caption(
            "Accept all completed sections when you are satisfied "
            "with the proposals."
        )

    with action_column:

        if st.button(
            "Accept all completed sections",
            use_container_width=True,
            disabled=accepted_sections == total_sections,
        ):

            try:

                blueprint_service.accept_all(
                    project_id=project_id,
                    user_id=user_id,
                )

                st.rerun()

            except Exception as error:
                st.error(f"Could not accept sections: {error}")