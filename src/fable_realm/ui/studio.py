"""Fable Realm — Storytelling Studio interface.

The first Studio version connects the approved Blueprint to the existing
project-initialization service and presents the resulting story in a two-panel
workspace. Editing and AI Co-Author actions are intentionally left for the
next implementation steps.
"""

from html import escape
from uuid import uuid4

import streamlit as st

from src.fable_realm.ui.navigation import render_navigation
from src.fable_realm.ui.loading_screen import fullscreen_loading_screen
from src.fable_realm.ui.workflow_progress import (
    STUDIO_CHAPTER_TARGET,
    render_workflow_progress,
)
from src.fable_realm.ui.buttons import (
    BUTTON_GOLD,
    BUTTON_GOLD_MOVING,
    render_button_system,
)


DEFAULT_MODEL = "gpt-4o"
STUDIO_TABS = ("story", "elements", "relations")


def _safe_text(value):
    if value is None:
        return ""
    return escape(str(value))


def _render_studio_styles():
    st.html(
        """
        <style>
        [data-testid="stMainBlockContainer"],
        .block-container {
            max-width: 1780px !important;
            width: 100% !important;
            padding: 0 clamp(18px, 2.4vw, 42px) 42px !important;
            margin: 0 auto !important;
        }

        [data-testid="stAppViewContainer"] {
            background: #080b11 !important;
        }

        /* Match Concept and Blueprint: a fixed 190px workflow header. */
        .st-key-studio_workspace_top {
            position: fixed !important;
            z-index: 1000000 !important;
            top: 0 !important;
            left: 0 !important;
            right: 0 !important;
            width: 100vw !important;
            height: 190px !important;
            min-height: 190px !important;
            max-height: 190px !important;
            padding: 28px clamp(24px, 4vw, 64px) 14px !important;
            box-sizing: border-box !important;
            overflow: visible !important;
            background: #080b11 !important;
        }

        .st-key-studio_workspace_top > [data-testid="stVerticalBlock"] {
            gap: 0 !important;
            overflow: visible !important;
        }

        .st-key-studio_workspace_top [data-testid="stElementContainer"] {
            overflow: visible !important;
        }

        .st-key-studio_workspace_top .app-navigation-spacer {
            height: 40px !important;
        }

        .st-key-studio_workspace {
            width: 100%;
            max-width: 1780px;
            margin: 190px auto 0 !important;
        }

        .studio-project-head {
            display: flex;
            justify-content: space-between;
            align-items: flex-end;
            gap: 24px;
            margin: 0 0 20px;
            padding: 0 2px 17px;
            border-bottom: 1px solid rgba(214,183,126,.16);
        }

        .studio-eyebrow {
            color: #D6B77E;
            font: 700 9px Arial, sans-serif;
            letter-spacing: 2px;
            text-transform: uppercase;
        }

        .studio-project-title {
            margin-top: 7px;
            color: #F1E6D2;
            font: 30px/1.12 Georgia, serif;
            letter-spacing: .1px;
        }

        .studio-project-subtitle {
            margin-top: 7px;
            color: rgba(224,214,196,.64);
            font: 12px/1.45 Georgia, serif;
        }

        .studio-project-status {
            display: inline-flex;
            align-items: center;
            gap: 7px;
            padding: 8px 12px;
            border: 1px solid rgba(214,183,126,.30);
            border-radius: 999px;
            color: #D6B77E;
            background: rgba(12,17,24,.75);
            font: 700 8px Arial, sans-serif;
            letter-spacing: 1.4px;
            white-space: nowrap;
        }

        .studio-project-status-dot {
            width: 6px;
            height: 6px;
            border-radius: 50%;
            background: #D6B77E;
            box-shadow: 0 0 8px rgba(214,183,126,.45);
        }

        .st-key-studio_story_view,
        .st-key-studio_editing_console {
            box-sizing: border-box;
            min-height: 690px;
            padding: 22px 24px 24px;
            border: 1px solid rgba(184,154,98,.24);
            border-radius: 13px;
            background: #0C1118;
            box-shadow: 0 12px 34px rgba(0,0,0,.13);
        }

        .st-key-studio_story_view > [data-testid="stVerticalBlock"],
        .st-key-studio_editing_console > [data-testid="stVerticalBlock"] {
            gap: 14px !important;
        }

        .studio-panel-heading {
            display: flex;
            justify-content: space-between;
            align-items: center;
            gap: 12px;
            padding-bottom: 13px;
            border-bottom: 1px solid rgba(214,183,126,.15);
        }

        .studio-panel-kicker {
            color: #D6B77E;
            font: 700 9px Arial, sans-serif;
            letter-spacing: 1.8px;
            text-transform: uppercase;
        }

        .studio-panel-description {
            margin-top: 5px;
            color: rgba(224,214,196,.55);
            font: 11px/1.4 Georgia, serif;
        }

        .studio-panel-status {
            color: rgba(224,214,196,.55);
            font: 700 8px Arial, sans-serif;
            letter-spacing: 1.1px;
            white-space: nowrap;
        }

        .studio-tab-caption {
            color: rgba(224,214,196,.46);
            font: 700 8px Arial, sans-serif;
            letter-spacing: 1.2px;
            text-transform: uppercase;
        }

        .st-key-studio_tab_story,
        .st-key-studio_tab_elements,
        .st-key-studio_tab_relations {
            min-width: 0;
        }

        .studio-content-card {
            box-sizing: border-box;
            padding: 17px 18px;
            border: 1px solid rgba(214,183,126,.13);
            border-radius: 9px;
            background: #0A0F16;
        }

        .studio-content-eyebrow {
            color: #D6B77E;
            font: 700 8px Arial, sans-serif;
            letter-spacing: 1.5px;
            text-transform: uppercase;
        }

        .studio-content-title {
            margin-top: 6px;
            color: #F1E6D2;
            font: 22px/1.2 Georgia, serif;
        }

        .studio-story-copy {
            color: #D9D3C8;
            font: 14px/1.8 Georgia, serif;
            white-space: pre-wrap;
        }

        .studio-dialogue-card {
            margin: 9px 0;
            padding: 12px 14px;
            border-left: 2px solid rgba(214,183,126,.52);
            border-radius: 0 7px 7px 0;
            background: rgba(21,27,37,.72);
        }

        .studio-dialogue-speaker {
            margin-bottom: 5px;
            color: #D6B77E;
            font: 700 8px Arial, sans-serif;
            letter-spacing: 1.4px;
            text-transform: uppercase;
        }

        .studio-dialogue-text {
            color: #E4DED3;
            font: 13px/1.65 Georgia, serif;
        }

        .studio-meta-list {
            display: flex;
            flex-wrap: wrap;
            gap: 6px;
            margin-top: 12px;
        }

        .studio-meta-chip {
            display: inline-flex;
            align-items: center;
            padding: 5px 8px;
            border: 1px solid rgba(214,183,126,.18);
            border-radius: 999px;
            color: rgba(224,214,196,.72);
            background: rgba(21,27,37,.72);
            font: 700 8px Arial, sans-serif;
            letter-spacing: .6px;
        }

        .studio-element-card {
            height: 100%;
            padding: 14px 15px;
            border: 1px solid rgba(214,183,126,.15);
            border-radius: 9px;
            background: #0A0F16;
        }

        .studio-element-name {
            color: #F1E6D2;
            font: 17px/1.25 Georgia, serif;
        }

        .studio-element-role {
            margin-top: 5px;
            color: #D6B77E;
            font: 700 8px Arial, sans-serif;
            letter-spacing: 1.2px;
            text-transform: uppercase;
        }

        .studio-element-description {
            margin-top: 9px;
            color: rgba(224,214,196,.72);
            font: 12px/1.6 Georgia, serif;
        }

        .studio-relationship-card {
            display: grid;
            grid-template-columns: minmax(0,1fr) 100px minmax(0,1fr);
            align-items: center;
            gap: 9px;
            margin: 9px 0;
            padding: 13px 12px;
            border: 1px solid rgba(214,183,126,.14);
            border-radius: 9px;
            background: #0A0F16;
        }

        .studio-relationship-node {
            padding: 9px 7px;
            border: 1px solid rgba(214,183,126,.20);
            border-radius: 7px;
            color: #F1E6D2;
            background: #151B25;
            font: 12px Georgia, serif;
            text-align: center;
        }

        .studio-relationship-edge {
            color: #D6B77E;
            font: 700 8px/1.45 Arial, sans-serif;
            letter-spacing: .7px;
            text-align: center;
            text-transform: uppercase;
        }

        .studio-context-box {
            padding: 13px 14px;
            border: 1px solid rgba(214,183,126,.15);
            border-radius: 9px;
            background: #0A0F16;
        }

        .studio-context-label {
            color: rgba(224,214,196,.52);
            font: 700 8px Arial, sans-serif;
            letter-spacing: 1.4px;
            text-transform: uppercase;
        }

        .studio-context-value {
            margin-top: 6px;
            color: #E9D9BD;
            font: 13px Georgia, serif;
        }

        .studio-chat-message {
            padding: 15px 16px;
            border: 1px solid rgba(214,183,126,.14);
            border-radius: 9px;
            background: #151B25;
        }

        .studio-chat-author {
            color: #D6B77E;
            font: 700 8px Arial, sans-serif;
            letter-spacing: 1.5px;
        }

        .studio-chat-copy {
            margin-top: 8px;
            color: #D9D3C8;
            font: 13px/1.7 Georgia, serif;
        }

        .studio-tool-pills {
            display: flex;
            flex-wrap: wrap;
            gap: 6px;
        }

        .studio-tool-pill {
            padding: 6px 9px;
            border: 1px solid rgba(214,183,126,.14);
            border-radius: 999px;
            color: rgba(224,214,196,.55);
            background: rgba(21,27,37,.56);
            font: 700 8px Arial, sans-serif;
            letter-spacing: .7px;
        }

        .studio-console-note {
            padding: 11px 12px;
            border-left: 2px solid rgba(214,183,126,.44);
            color: rgba(224,214,196,.58);
            background: rgba(21,27,37,.42);
            font: 11px/1.55 Georgia, serif;
        }

        .studio-empty-state {
            padding: 26px 18px;
            border: 1px dashed rgba(214,183,126,.22);
            border-radius: 9px;
            color: rgba(224,214,196,.64);
            background: rgba(10,15,22,.55);
            font: 12px/1.6 Georgia, serif;
            text-align: center;
        }

        .studio-section-heading {
            margin: 4px 0 10px;
            color: #D6B77E;
            font: 700 9px Arial, sans-serif;
            letter-spacing: 1.5px;
            text-transform: uppercase;
        }

        @media (max-width: 1050px) {
            .st-key-studio_story_view,
            .st-key-studio_editing_console {
                min-height: 0;
                padding: 18px 17px;
            }
            .studio-project-title {
                font-size: 25px;
            }
        }

        @media (max-width: 760px) {
            .studio-project-head {
                align-items: flex-start;
                flex-direction: column;
                gap: 12px;
            }
            .studio-relationship-card {
                grid-template-columns: minmax(0,1fr) 74px minmax(0,1fr);
                gap: 5px;
            }
        }
        </style>
        """
    )


def _initialize_or_load_story(services, project_id, user_id):
    project_creation_service = services["project_creation_service"]
    project_repository = project_creation_service.story_project_repository
    story_repository = project_creation_service.story_repository

    project = project_repository.get_by_id_for_user(
        project_id=project_id,
        user_id=user_id,
    )

    if project is None:
        raise ValueError("The active project could not be found for this user.")

    if project.story_id is None:
        blueprint = services["blueprint_service"].get_blueprint(
            project_id=project.id,
            user_id=user_id,
        )

        if blueprint is None:
            raise ValueError(
                "This project has no approved Blueprint to initialize. "
                "Return to Blueprint and complete all sections first."
            )

        with fullscreen_loading_screen(
            "Bringing your story to life — creating chapters, scenes and illustrations..."
        ):
            project, story = project_creation_service.complete_project_from_blueprint(
                project=project,
                blueprint=blueprint,
                story_id=str(uuid4()),
                world_id=str(uuid4()),
                model=DEFAULT_MODEL,
                user_id=user_id,
            )

        return project, story

    story = story_repository.get_by_id(project.story_id)

    if story is None:
        raise ValueError("The story linked to this project could not be loaded.")

    return project, story


def _set_active_tab(tab_name):
    if tab_name in STUDIO_TABS:
        st.session_state["studio_active_tab"] = tab_name


def _get_scene_selection(story):
    chapters = story.chapters or []

    if not chapters:
        return None, None

    chapter_options = [str(chapter.id) for chapter in chapters]
    chapter_titles = {
        str(chapter.id): f"CHAPTER {chapter.number:02d} · {chapter.title}"
        for chapter in chapters
    }

    current_chapter_id = st.session_state.get("studio_chapter_id")
    if current_chapter_id not in chapter_options:
        current_chapter_id = chapter_options[0]
        st.session_state["studio_chapter_id"] = current_chapter_id

    selected_chapter_id = st.selectbox(
        "Chapter",
        options=chapter_options,
        format_func=lambda value: chapter_titles.get(value, value),
        key="studio_chapter_picker",
        label_visibility="collapsed",
    )
    st.session_state["studio_chapter_id"] = selected_chapter_id

    previous_chapter_id = st.session_state.get("_studio_active_chapter_id")
    if previous_chapter_id != selected_chapter_id:
        st.session_state["_studio_active_chapter_id"] = selected_chapter_id
        st.session_state.pop("studio_scene_id", None)
        st.session_state.pop("studio_scene_picker", None)

    selected_chapter = next(
        chapter for chapter in chapters if str(chapter.id) == selected_chapter_id
    )

    scenes = selected_chapter.scenes or []
    if not scenes:
        return selected_chapter, None

    scene_options = [str(scene.id) for scene in scenes]
    scene_titles = {str(scene.id): scene.title for scene in scenes}

    current_scene_id = st.session_state.get("studio_scene_id")
    if current_scene_id not in scene_options:
        current_scene_id = scene_options[0]
        st.session_state["studio_scene_id"] = current_scene_id

    selected_scene_id = st.selectbox(
        "Scene",
        options=scene_options,
        format_func=lambda value: scene_titles.get(value, value),
        key="studio_scene_picker",
        label_visibility="collapsed",
    )
    st.session_state["studio_scene_id"] = selected_scene_id

    selected_scene = next(
        scene for scene in scenes if str(scene.id) == selected_scene_id
    )
    return selected_chapter, selected_scene


def _render_story_tab(story, project_creation_service):
    chapter, scene = _get_scene_selection(story)

    if chapter is None:
        st.markdown(
            '<div class="studio-empty-state">Your story does not contain any chapters yet.</div>',
            unsafe_allow_html=True,
        )
        return

    st.markdown('<div class="studio-tab-caption">CHAPTER NAVIGATION</div>', unsafe_allow_html=True)

    if scene is None:
        st.markdown(
            '<div class="studio-empty-state">This chapter does not contain any scenes yet.</div>',
            unsafe_allow_html=True,
        )
        return

    scene_number = next(
        (index for index, item in enumerate(chapter.scenes, start=1) if item.id == scene.id),
        1,
    )

    st.markdown(
        f"""
        <div class="studio-content-card">
            <div class="studio-content-eyebrow">CHAPTER {chapter.number:02d} · SCENE {scene_number:02d}</div>
            <div class="studio-content-title">{_safe_text(scene.title)}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    if scene.illustration_id is not None:
        illustration = story.get_illustration(scene.illustration_id)
        if illustration is not None:
            try:
                image_bytes = project_creation_service.image_storage.get(
                    illustration.storage_key
                )
                st.image(image_bytes, use_container_width=True)
            except Exception as error:
                st.caption(f"Scene illustration is currently unavailable: {error}")

    narrative = scene.content or ""
    if narrative:
        st.markdown('<div class="studio-section-heading">NARRATIVE</div>', unsafe_allow_html=True)
        st.markdown(
            f'<div class="studio-story-copy">{_safe_text(narrative).replace(chr(10), "<br>")}</div>',
            unsafe_allow_html=True,
        )

    if scene.dialogue:
        st.markdown('<div class="studio-section-heading">DIALOGUE</div>', unsafe_allow_html=True)
        for line in scene.dialogue:
            character = story.get_character(line.speaker_character_id)
            speaker = character.name if character is not None else "Unknown speaker"
            st.markdown(
                f"""
                <div class="studio-dialogue-card">
                    <div class="studio-dialogue-speaker">{_safe_text(speaker)}</div>
                    <div class="studio-dialogue-text">{_safe_text(line.text)}</div>
                </div>
                """,
                unsafe_allow_html=True,
            )

    character_names = []
    for character_id in scene.character_ids:
        character = story.get_character(character_id)
        if character is not None:
            character_names.append(character.name)

    location = story.get_location(scene.location_id) if scene.location_id is not None else None
    artifact_names = []
    for artifact_id in scene.artifact_ids:
        artifact = story.get_artifact(artifact_id)
        if artifact is not None:
            artifact_names.append(artifact.name)

    metadata = []
    if character_names:
        metadata.append("CHARACTERS · " + ", ".join(character_names))
    if location is not None:
        metadata.append("LOCATION · " + location.name)
    if artifact_names:
        metadata.append("ARTIFACTS · " + ", ".join(artifact_names))

    if metadata:
        chips = "".join(
            f'<span class="studio-meta-chip">{_safe_text(item)}</span>'
            for item in metadata
        )
        st.markdown(
            f'<div class="studio-meta-list">{chips}</div>',
            unsafe_allow_html=True,
        )


def _render_elements_tab(story):
    st.markdown('<div class="studio-section-heading">WORLD</div>', unsafe_allow_html=True)
    if story.world is not None:
        st.markdown(
            f"""
            <div class="studio-element-card">
                <div class="studio-element-name">{_safe_text(story.world.name)}</div>
                <div class="studio-element-role">STORY WORLD</div>
                <div class="studio-element-description">{_safe_text(story.world.description)}</div>
            </div>
            """,
            unsafe_allow_html=True,
        )
    else:
        st.caption("No world profile has been added yet.")

    character_columns = st.columns(2, gap="small")
    for index, character in enumerate(story.characters or []):
        with character_columns[index % 2]:
            st.markdown(
                f"""
                <div class="studio-element-card">
                    <div class="studio-element-name">{_safe_text(character.name)}</div>
                    <div class="studio-element-role">{_safe_text(character.role)}</div>
                    <div class="studio-element-description">{_safe_text(character.description)}</div>
                </div>
                """,
                unsafe_allow_html=True,
            )

    if not story.characters:
        st.caption("No character profiles have been added yet.")

    location_columns = st.columns(2, gap="small")
    for index, location in enumerate(story.locations or []):
        with location_columns[index % 2]:
            st.markdown(
                f"""
                <div class="studio-element-card">
                    <div class="studio-element-name">{_safe_text(location.name)}</div>
                    <div class="studio-element-role">LOCATION</div>
                    <div class="studio-element-description">{_safe_text(location.description)}</div>
                </div>
                """,
                unsafe_allow_html=True,
            )

    if story.artifacts:
        st.markdown('<div class="studio-section-heading">ARTIFACTS</div>', unsafe_allow_html=True)
        artifact_columns = st.columns(2, gap="small")
        for index, artifact in enumerate(story.artifacts):
            with artifact_columns[index % 2]:
                st.markdown(
                    f"""
                    <div class="studio-element-card">
                        <div class="studio-element-name">{_safe_text(artifact.name)}</div>
                        <div class="studio-element-role">ARTIFACT</div>
                        <div class="studio-element-description">{_safe_text(artifact.description)}</div>
                    </div>
                    """,
                    unsafe_allow_html=True,
                )


def _render_relations_tab(story):
    characters = {character.id: character for character in story.characters}

    if not story.relationships:
        st.markdown(
            '<div class="studio-empty-state">No character relationships have been defined for this story yet.</div>',
            unsafe_allow_html=True,
        )
        return

    for relationship in story.relationships:
        first_character = characters.get(relationship.character_id)
        second_character = characters.get(relationship.related_character_id)

        first_name = first_character.name if first_character is not None else "Unknown character"
        second_name = second_character.name if second_character is not None else "Unknown character"

        st.markdown(
            f"""
            <div class="studio-relationship-card">
                <div class="studio-relationship-node">{_safe_text(first_name)}</div>
                <div class="studio-relationship-edge">
                    {_safe_text(relationship.relationship_type)}<br>↔
                </div>
                <div class="studio-relationship-node">{_safe_text(second_name)}</div>
            </div>
            <div class="studio-element-description">{_safe_text(relationship.description)}</div>
            """,
            unsafe_allow_html=True,
        )


def _render_story_view(story, project_creation_service):
    with st.container(key="studio_story_view"):
        st.markdown(
            """
            <div class="studio-panel-heading">
                <div>
                    <div class="studio-panel-kicker">STORY VIEW</div>
                    <div class="studio-panel-description">Your story, chapters and scenes</div>
                </div>
                <div class="studio-panel-status">LIVE PROJECT</div>
            </div>
            """,
            unsafe_allow_html=True,
        )

        active_tab = st.session_state.get("studio_active_tab", "story")
        tab_columns = st.columns(3, gap="small")
        tab_labels = {
            "story": "STORY",
            "elements": "ELEMENTS",
            "relations": "RELATIONS",
        }

        for column, tab_name in zip(tab_columns, STUDIO_TABS):
            with column:
                st.button(
                    tab_labels[tab_name],
                    key=f"studio_tab_{tab_name}",
                    type="primary" if active_tab == tab_name else "secondary",
                    use_container_width=True,
                    on_click=_set_active_tab,
                    args=(tab_name,),
                )

        render_button_system(
            [
                {
                    "selector": f".st-key-studio_tab_{tab_name} [data-testid='stButton'] button",
                    "variant": BUTTON_GOLD_MOVING if active_tab == tab_name else BUTTON_GOLD,
                    "moving_light": active_tab == tab_name,
                }
                for tab_name in STUDIO_TABS
            ],
            helper_key="studio_tab_button_system",
        )

        active_tab = st.session_state.get("studio_active_tab", "story")
        if active_tab == "story":
            _render_story_tab(story, project_creation_service)
        elif active_tab == "elements":
            _render_elements_tab(story)
        else:
            _render_relations_tab(story)


def _render_editing_console(story):
    selected_scene_title = "No scene selected"
    selected_scene_id = st.session_state.get("studio_scene_id")

    for chapter in story.chapters:
        for scene in chapter.scenes:
            if str(scene.id) == str(selected_scene_id):
                selected_scene_title = scene.title
                break

    with st.container(key="studio_editing_console"):
        st.markdown(
            """
            <div class="studio-panel-heading">
                <div>
                    <div class="studio-panel-kicker">EDITING CONSOLE</div>
                    <div class="studio-panel-description">Your creative workspace</div>
                </div>
                <div class="studio-panel-status">AI CO-AUTHOR</div>
            </div>
            """,
            unsafe_allow_html=True,
        )

        st.markdown(
            f"""
            <div class="studio-context-box">
                <div class="studio-context-label">CURRENT ELEMENT</div>
                <div class="studio-context-value">{_safe_text(selected_scene_title)}</div>
            </div>
            """,
            unsafe_allow_html=True,
        )

        st.markdown(
            f"""
            <div class="studio-chat-message">
                <div class="studio-chat-author">FABLE REALM · AI CO-AUTHOR</div>
                <div class="studio-chat-copy">
                    Your story is ready to be developed. Select a scene or an element
                    in Story View to establish the context for your next creative step.
                    I will be able to help you expand, rewrite and refine the story here.
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )

        st.markdown('<div class="studio-section-heading">PLANNED QUICK ACTIONS</div>', unsafe_allow_html=True)
        st.markdown(
            """
            <div class="studio-tool-pills">
                <span class="studio-tool-pill">CONTINUE</span>
                <span class="studio-tool-pill">EXPAND</span>
                <span class="studio-tool-pill">REWRITE</span>
                <span class="studio-tool-pill">SHORTEN</span>
                <span class="studio-tool-pill">IMPROVE</span>
                <span class="studio-tool-pill">PLOT TWIST</span>
                <span class="studio-tool-pill">CHECK CONSISTENCY</span>
                <span class="studio-tool-pill">ANALYZE CHARACTER</span>
            </div>
            """,
            unsafe_allow_html=True,
        )

        st.markdown(
            """
            <div class="studio-console-note">
                The AI Co-Author conversation and its editing actions will be connected
                in the next implementation step. For now, this panel establishes the
                final workspace layout and the selected story context.
            </div>
            """,
            unsafe_allow_html=True,
        )

        st.text_area(
            "Message to AI Co-Author",
            placeholder="Ask your Co-Author to develop a scene, character or idea...",
            height=112,
            disabled=True,
            key="studio_ai_message_disabled",
        )
        st.button(
            "SEND TO CO-AUTHOR  →",
            key="studio_ai_send_disabled",
            use_container_width=True,
            disabled=True,
        )

        render_button_system(
            [
                {
                    "selector": ".st-key-studio_ai_send_disabled [data-testid='stButton'] button",
                    "variant": BUTTON_GOLD,
                    "moving_light": False,
                }
            ],
            helper_key="studio_console_button_system",
        )


def _render_studio_header(chapter_count=None):
    """Render Studio navigation and workflow progress in the shared top header."""
    with st.container(key="studio_workspace_top"):
        render_navigation("studio", back_page="blueprint")

        if chapter_count is not None:
            render_workflow_progress(
                active_step=3,
                completed_items=chapter_count,
                total_items=STUDIO_CHAPTER_TARGET,
            )


def render_studio(services, user_id):
    """Render Studio and initialize the story on its first authorized entry."""
    _render_studio_styles()

    project_id = st.session_state.get("concept_project_id")
    if project_id is None:
        _render_studio_header()
        st.error("No active project was found. Return to Home and open a project first.")
        return

    try:
        project, story = _initialize_or_load_story(
            services=services,
            project_id=project_id,
            user_id=user_id,
        )
    except Exception as error:
        _render_studio_header()
        st.error(f"Studio could not be opened: {error}")
        st.info("Your Blueprint remains available. Return to Blueprint and retry when ready.")
        return

    if st.session_state.get("_studio_loaded_project_id") != str(project.id):
        st.session_state["_studio_loaded_project_id"] = str(project.id)
        st.session_state["studio_active_tab"] = "story"
        st.session_state.pop("studio_chapter_id", None)
        st.session_state.pop("studio_scene_id", None)
        st.session_state.pop("studio_chapter_picker", None)
        st.session_state.pop("studio_scene_picker", None)
        st.session_state.pop("_studio_active_chapter_id", None)

    project_creation_service = services["project_creation_service"]
    chapter_count = len(story.chapters or [])

    # Keep the header in the exact same fixed position as Concept and Blueprint.
    _render_studio_header(chapter_count=chapter_count)

    with st.container(key="studio_workspace"):
        genre = getattr(getattr(story, "settings", None), "genre", "")
        st.markdown(
            f"""
            <div class="studio-project-head">
                <div>
                    <div class="studio-eyebrow">STORY DEVELOPMENT · STEP THREE</div>
                    <div class="studio-project-title">{_safe_text(project.title or story.title)}</div>
                    <div class="studio-project-subtitle">{_safe_text(genre)} · Your story workspace</div>
                </div>
                <div class="studio-project-status">
                    <span class="studio-project-status-dot"></span>
                    {_safe_text(project.status).upper()}
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )

        story_column, console_column = st.columns([1, 1], gap="medium")

        with story_column:
            _render_story_view(story, project_creation_service)

        with console_column:
            _render_editing_console(story)
