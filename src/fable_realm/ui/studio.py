"""Fable Realm — Storytelling Studio interface.

Studio uses a three-panel creative workspace: story structure, the selected
scene, and the AI Co-Author / elements panel. The shared workflow header,
project initialization, scene selection, and existing story data remain intact.
"""

from html import escape
import logging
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
RIGHT_PANEL_TABS = ("ai", "elements")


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

        /* Shared fixed header: same position and dimensions as Concept/Blueprint. */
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
            margin: var(--fable-workspace-content-offset, 140px) auto 0 !important;
        }

        /* Match Blueprint's 16px spacing between the project header and workbench. */
        .st-key-studio_workspace > [data-testid="stVerticalBlock"] {
            gap: 16px !important;
        }

        .st-key-studio_error_state {
            width: 100%;
            max-width: 1780px;
            margin: var(--fable-workspace-content-offset, 140px) auto 0 !important;
        }

        /* Project identity: Blueprint-style framed header below workflow progress. */
        .st-key-studio_project_header {
            position: relative;
            width: 100%;
            min-height: 0;
            box-sizing: border-box;
            margin: 0 !important;
            padding: 18px 26px;
            overflow: hidden;
            border: 1px solid rgba(184,154,98,.36);
            border-radius: 13px;
            background:
                linear-gradient(110deg,rgba(214,183,126,.085) 0%,rgba(214,183,126,.035) 34%,transparent 68%),
                linear-gradient(180deg,rgba(214,183,126,.76) 0%,rgba(214,183,126,.72) 24%,rgba(214,183,126,.5) 52%,rgba(214,183,126,.28) 78%,rgba(214,183,126,.1) 94%,transparent 100%) left top / 2px 100% no-repeat,
                #0c1118;
            box-shadow: inset 0 0 38px rgba(214,183,126,.025);
        }

        .st-key-studio_project_header::before {
            content: "";
            position: absolute;
            top: 0;
            left: 0;
            width: 12px;
            height: 12px;
            box-sizing: border-box;
            border-top: 2px solid rgba(214,183,126,.76);
            border-left: 2px solid rgba(214,183,126,.76);
            border-radius: 12px 0 0 0;
            pointer-events: none;
        }

        .st-key-studio_project_header::after {
            content: "";
            position: absolute;
            top: 0;
            right: 0;
            left: 0;
            height: 2px;
            background: linear-gradient(90deg,rgba(214,183,126,.76) 0%,rgba(214,183,126,.72) 24%,rgba(214,183,126,.5) 52%,rgba(214,183,126,.28) 78%,rgba(214,183,126,.1) 94%,transparent 100%);
            pointer-events: none;
        }

        .st-key-studio_project_header > [data-testid="stVerticalBlock"] {
            gap: 0 !important;
        }

        .studio-project-header-content {
            display: flex;
            justify-content: space-between;
            align-items: center;
            gap: 24px;
            min-width: 0;
        }

        .studio-eyebrow {
            color: #D6B77E;
            font: 700 9px Arial, sans-serif;
            letter-spacing: 2px;
            text-transform: uppercase;
        }

        .studio-project-title {
            margin-top: 6px;
            color: #F1E6D2;
            font: 29px/1.12 Georgia, serif;
            letter-spacing: .1px;
        }

        .studio-project-subtitle {
            margin-top: 6px;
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

        /* Three-panel workbench mirrors the intended Studio composition. */
        .st-key-studio_workbench {
            width: 100%;
        }

        .st-key-studio_story_structure,
        .st-key-studio_scene_workspace,
        .st-key-studio_right_panel {
            position: relative;
            box-sizing: border-box;
            min-width: 0;
            height: max(520px, min(760px, calc(100vh - 365px)));
            min-height: 520px;
            max-height: none;
            padding: 15px 15px 17px;
            overflow-y: auto;
            scrollbar-width: thin;
            scrollbar-color: rgba(214,183,126,.26) transparent;
            border: 1px solid rgba(184,154,98,.36);
            border-radius: 12px;
            background:
                linear-gradient(110deg,rgba(214,183,126,.085) 0%,rgba(214,183,126,.035) 34%,transparent 68%),
                linear-gradient(180deg,rgba(214,183,126,.76) 0%,rgba(214,183,126,.72) 24%,rgba(214,183,126,.5) 52%,rgba(214,183,126,.28) 78%,rgba(214,183,126,.1) 94%,transparent 100%) left top / 2px 100% no-repeat,
                #0c1118;
            box-shadow: inset 0 0 38px rgba(214,183,126,.025), 0 10px 28px rgba(0,0,0,.13);
        }

        .st-key-studio_story_structure::before,
        .st-key-studio_scene_workspace::before,
        .st-key-studio_right_panel::before {
            content: "";
            position: absolute;
            top: 0;
            left: 0;
            width: 12px;
            height: 12px;
            box-sizing: border-box;
            border-top: 2px solid rgba(214,183,126,.76);
            border-left: 2px solid rgba(214,183,126,.76);
            border-radius: 12px 0 0 0;
            pointer-events: none;
        }

        .st-key-studio_story_structure::after,
        .st-key-studio_scene_workspace::after,
        .st-key-studio_right_panel::after {
            content: "";
            position: absolute;
            top: 0;
            right: 0;
            left: 0;
            height: 2px;
            background: linear-gradient(90deg,rgba(214,183,126,.76) 0%,rgba(214,183,126,.72) 24%,rgba(214,183,126,.5) 52%,rgba(214,183,126,.28) 78%,rgba(214,183,126,.1) 94%,transparent 100%);
            pointer-events: none;
        }

        div[data-testid="stHorizontalBlock"]:has(.st-key-studio_story_structure) {
            align-items: stretch !important;
            gap: 16px !important;
        }

        div[data-testid="stHorizontalBlock"]:has(.st-key-studio_story_structure) > [data-testid="column"] {
            display: flex;
            align-items: stretch;
            min-width: 0;
        }

        .st-key-studio_story_structure > [data-testid="stVerticalBlock"],
        .st-key-studio_scene_workspace > [data-testid="stVerticalBlock"],
        .st-key-studio_right_panel > [data-testid="stVerticalBlock"] {
            gap: 12px !important;
            min-width: 0;
        }

        .studio-panel-heading {
            display: flex;
            justify-content: space-between;
            align-items: center;
            gap: 10px;
            padding-bottom: 12px;
            border-bottom: 1px solid rgba(214,183,126,.15);
        }

        .studio-panel-kicker {
            color: #D6B77E;
            font: 700 9px Arial, sans-serif;
            letter-spacing: 1.7px;
            text-transform: uppercase;
        }

        .studio-panel-description {
            margin-top: 5px;
            color: rgba(224,214,196,.55);
            font: 11px/1.4 Georgia, serif;
        }

        .studio-panel-status {
            color: rgba(224,214,196,.48);
            font: 700 8px Arial, sans-serif;
            letter-spacing: 1px;
            white-space: nowrap;
        }

        /* Story Structure navigation. */
        .st-key-studio_story_structure details {
            border: 0 !important;
            border-bottom: 1px solid rgba(214,183,126,.10) !important;
            border-radius: 0 !important;
            background: transparent !important;
        }

        .st-key-studio_story_structure details summary {
            padding: 9px 3px !important;
            color: #E8DDCB !important;
            font: 13px Georgia, serif !important;
        }

        .st-key-studio_story_structure details summary:hover {
            color: #D6B77E !important;
        }

        .st-key-studio_story_structure details [data-testid="stExpanderDetails"] {
            padding: 1px 0 7px !important;
        }

        [class*="st-key-studio_scene_option_"] [data-testid="stButton"] {
            width: 100%;
        }

        [class*="st-key-studio_scene_option_"] [data-testid="stButton"] button {
            width: 100% !important;
            min-height: 38px !important;
            justify-content: flex-start !important;
            padding: 7px 10px !important;
            border-radius: 6px !important;
            text-align: left !important;
            white-space: normal !important;
            font: 12px/1.35 Georgia, serif !important;
        }

        .st-key-studio_structure_actions [data-testid="stButton"] button {
            min-height: 39px !important;
            font-size: 10px !important;
            letter-spacing: .8px !important;
        }

        .st-key-studio_scene_elements {
            margin-top: 8px;
            padding-top: 12px;
            border-top: 1px solid rgba(214,183,126,.14);
        }

        /* Center scene workspace. */
        .studio-scene-toolbar {
            display: flex;
            align-items: center;
            min-width: 0;
            gap: 8px;
        }

        .studio-scene-toolbar-title {
            min-width: 0;
            color: #F1E6D2;
            font: 600 14px/1.3 Georgia, serif;
        }

        .st-key-studio_scene_previous [data-testid="stButton"] button,
        .st-key-studio_scene_next [data-testid="stButton"] button {
            min-width: 34px !important;
            width: 34px !important;
            min-height: 34px !important;
            height: 34px !important;
            padding: 0 !important;
        }

        .studio-scene-main {
            display: grid;
            grid-template-columns: minmax(0,1.08fr) minmax(0,.92fr);
            gap: 14px;
            align-items: start;
        }

        .studio-scene-illustration {
            min-width: 0;
            overflow: hidden;
            border: 1px solid rgba(214,183,126,.16);
            border-radius: 8px;
            background: #080B11;
        }

        .studio-scene-illustration img {
            display: block;
            width: 100%;
            max-height: 330px;
            object-fit: cover;
        }

        .studio-scene-narrative {
            min-width: 0;
            color: #D9D3C8;
            font: 13px/1.72 Georgia, serif;
            white-space: pre-wrap;
            overflow-wrap: anywhere;
        }

        .studio-scene-narrative-empty {
            padding: 16px;
            border: 1px dashed rgba(214,183,126,.18);
            border-radius: 8px;
            color: rgba(224,214,196,.52);
            font: 12px/1.6 Georgia, serif;
        }

        .studio-section-heading {
            margin: 3px 0 8px;
            color: #D6B77E;
            font: 700 8px Arial, sans-serif;
            letter-spacing: 1.5px;
            text-transform: uppercase;
        }

        .studio-dialogue-card {
            margin: 8px 0;
            padding: 10px 12px;
            border-left: 2px solid rgba(214,183,126,.5);
            border-radius: 0 6px 6px 0;
            background: rgba(21,27,37,.72);
        }

        .studio-dialogue-speaker {
            margin-bottom: 4px;
            color: #D6B77E;
            font: 700 8px Arial, sans-serif;
            letter-spacing: 1.2px;
            text-transform: uppercase;
        }

        .studio-dialogue-text {
            color: #E4DED3;
            font: 12px/1.6 Georgia, serif;
        }

        .studio-scene-element-card {
            height: 100%;
            min-height: 76px;
            padding: 10px 11px;
            border: 1px solid rgba(214,183,126,.14);
            border-radius: 7px;
            background: #0A0F16;
        }

        .studio-scene-element-label {
            color: rgba(224,214,196,.52);
            font: 700 7px Arial, sans-serif;
            letter-spacing: 1.2px;
            text-transform: uppercase;
        }

        .studio-scene-element-value {
            margin-top: 6px;
            color: #E9D9BD;
            font: 12px/1.4 Georgia, serif;
            overflow-wrap: anywhere;
        }

        .studio-meta-list {
            display: flex;
            flex-wrap: wrap;
            gap: 5px;
            margin-top: 8px;
        }

        .studio-meta-chip {
            display: inline-flex;
            align-items: center;
            padding: 4px 7px;
            border: 1px solid rgba(214,183,126,.16);
            border-radius: 999px;
            color: rgba(224,214,196,.72);
            background: rgba(21,27,37,.72);
            font: 700 7px Arial, sans-serif;
            letter-spacing: .4px;
        }

        /* Right panel tabs and AI Co-Author. */
        .st-key-studio_right_tab_ai [data-testid="stButton"] button,
        .st-key-studio_right_tab_elements [data-testid="stButton"] button {
            min-height: 38px !important;
            padding: 0 6px !important;
            border-radius: 6px 6px 0 0 !important;
            font-size: 9px !important;
            letter-spacing: .9px !important;
        }

        .studio-right-tab-caption {
            margin-top: 1px;
            padding: 10px 0 8px;
            border-top: 1px solid rgba(214,183,126,.14);
            color: #D6B77E;
            font: 700 8px Arial, sans-serif;
            letter-spacing: 1.4px;
        }

        .studio-context-box {
            padding: 11px 12px;
            border: 1px solid rgba(214,183,126,.14);
            border-radius: 7px;
            background: #0A0F16;
        }

        .studio-context-label {
            color: rgba(224,214,196,.52);
            font: 700 7px Arial, sans-serif;
            letter-spacing: 1.3px;
            text-transform: uppercase;
        }

        .studio-context-value {
            margin-top: 5px;
            color: #E9D9BD;
            font: 12px/1.4 Georgia, serif;
        }

        .studio-chat-message {
            padding: 12px 13px;
            border: 1px solid rgba(214,183,126,.14);
            border-radius: 8px;
            background: #151B25;
        }

        .studio-chat-author {
            color: #D6B77E;
            font: 700 8px Arial, sans-serif;
            letter-spacing: 1.3px;
        }

        .studio-chat-copy {
            margin-top: 7px;
            color: #D9D3C8;
            font: 12px/1.62 Georgia, serif;
        }

        .studio-action-list {
            display: flex;
            flex-direction: column;
            gap: 6px;
        }

        .studio-action-item {
            padding: 9px 10px;
            border: 1px solid rgba(214,183,126,.12);
            border-radius: 6px;
            color: rgba(224,214,196,.76);
            background: #151B25;
            font: 11px Georgia, serif;
        }

        .studio-tool-pills {
            display: flex;
            flex-wrap: wrap;
            gap: 5px;
        }

        .studio-tool-pill {
            padding: 5px 7px;
            border: 1px solid rgba(214,183,126,.14);
            border-radius: 999px;
            color: rgba(224,214,196,.55);
            background: rgba(21,27,37,.56);
            font: 700 7px Arial, sans-serif;
            letter-spacing: .55px;
        }

        .studio-console-note {
            padding: 9px 10px;
            border-left: 2px solid rgba(214,183,126,.38);
            color: rgba(224,214,196,.54);
            background: rgba(21,27,37,.42);
            font: 10px/1.5 Georgia, serif;
        }

        .st-key-studio_ai_message [data-testid="stTextArea"] textarea {
            min-height: 86px !important;
            border: 1px solid rgba(184,154,98,.30) !important;
            border-radius: 7px !important;
            background: #151B25 !important;
            color: #E0D6C4 !important;
            font: 12px/1.5 Georgia, serif !important;
        }

        .st-key-studio_ai_send [data-testid="stButton"] button {
            min-height: 40px !important;
            font-size: 9px !important;
            letter-spacing: .9px !important;
        }

        /* Compact element directory in the right-hand Elements tab. */
        .st-key-studio_right_panel details {
            border: 1px solid rgba(214,183,126,.12) !important;
            border-radius: 7px !important;
            background: #0A0F16 !important;
        }

        .st-key-studio_right_panel details summary {
            padding: 9px 10px !important;
            color: #E8DDCB !important;
            font: 11px Georgia, serif !important;
        }

        .st-key-studio_right_panel details [data-testid="stExpanderDetails"] {
            padding: 3px 10px 10px !important;
        }

        .studio-element-card {
            margin: 6px 0;
            padding: 9px 10px;
            border: 1px solid rgba(214,183,126,.12);
            border-radius: 6px;
            background: #151B25;
        }

        .studio-element-name {
            color: #F1E6D2;
            font: 13px/1.3 Georgia, serif;
        }

        .studio-element-role {
            margin-top: 4px;
            color: #D6B77E;
            font: 700 7px Arial, sans-serif;
            letter-spacing: 1.1px;
            text-transform: uppercase;
        }

        .studio-element-description {
            margin-top: 6px;
            color: rgba(224,214,196,.66);
            font: 10px/1.5 Georgia, serif;
        }

        .studio-relationship-card {
            display: grid;
            grid-template-columns: minmax(0,1fr) 68px minmax(0,1fr);
            align-items: center;
            gap: 5px;
            margin: 7px 0;
            padding: 8px;
            border: 1px solid rgba(214,183,126,.12);
            border-radius: 7px;
            background: #151B25;
        }

        .studio-relationship-node {
            padding: 7px 5px;
            border: 1px solid rgba(214,183,126,.18);
            border-radius: 5px;
            color: #F1E6D2;
            background: #0C1118;
            font: 10px Georgia, serif;
            text-align: center;
        }

        .studio-relationship-edge {
            color: #D6B77E;
            font: 700 7px/1.35 Arial, sans-serif;
            text-align: center;
            text-transform: uppercase;
        }

        .studio-empty-state {
            padding: 20px 14px;
            border: 1px dashed rgba(214,183,126,.20);
            border-radius: 8px;
            color: rgba(224,214,196,.58);
            background: rgba(10,15,22,.55);
            font: 11px/1.55 Georgia, serif;
            text-align: center;
        }

        @media (max-width: 1180px) {
            div[data-testid="stHorizontalBlock"]:has(.st-key-studio_story_structure) {
                flex-direction: column !important;
                align-items: stretch !important;
            }
            div[data-testid="stHorizontalBlock"]:has(.st-key-studio_story_structure) > [data-testid="column"] {
                width: 100% !important;
                min-width: 0 !important;
                flex: 1 1 auto !important;
            }
        }

        @media (max-width: 760px) {
            .st-key-studio_project_header {
                padding: 16px 18px;
            }
            .studio-project-header-content {
                align-items: flex-start;
                flex-direction: column;
                gap: 10px;
            }
            .studio-project-title {
                font-size: 24px;
            }
            div[data-testid="stHorizontalBlock"]:has(.st-key-studio_story_structure) {
                flex-direction: column !important;
                align-items: stretch !important;
            }
            div[data-testid="stHorizontalBlock"]:has(.st-key-studio_story_structure) > [data-testid="column"] {
                width: 100% !important;
                min-width: 0 !important;
                flex: 1 1 auto !important;
            }
            .st-key-studio_story_structure,
            .st-key-studio_scene_workspace,
            .st-key-studio_right_panel {
                height: auto;
                min-height: 0;
                max-height: none;
                overflow: visible;
                padding: 13px;
            }
            .studio-scene-main {
                grid-template-columns: 1fr;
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


def _select_studio_scene(chapter_id, scene_id):
    st.session_state["studio_chapter_id"] = str(chapter_id)
    st.session_state["studio_scene_id"] = str(scene_id)


def _set_right_panel_tab(tab_name):
    if tab_name in RIGHT_PANEL_TABS:
        st.session_state["studio_right_panel_tab"] = tab_name


def _get_scene_selection(story):
    chapters = story.chapters or []
    if not chapters:
        return None, None

    chapter_ids = [str(chapter.id) for chapter in chapters]
    chapter_id = st.session_state.get("studio_chapter_id")
    if chapter_id not in chapter_ids:
        chapter = next(
            (item for item in chapters if item.scenes),
            chapters[0],
        )
        chapter_id = str(chapter.id)
        st.session_state["studio_chapter_id"] = chapter_id

    chapter = next(item for item in chapters if str(item.id) == chapter_id)
    scenes = chapter.scenes or []
    if not scenes:
        st.session_state.pop("studio_scene_id", None)
        return chapter, None

    scene_ids = [str(scene.id) for scene in scenes]
    scene_id = st.session_state.get("studio_scene_id")
    if scene_id not in scene_ids:
        scene_id = str(scenes[0].id)
        st.session_state["studio_scene_id"] = scene_id

    scene = next(item for item in scenes if str(item.id) == scene_id)
    return chapter, scene


def _get_ordered_scene_refs(story):
    scene_refs = []
    for chapter in story.chapters or []:
        for scene in chapter.scenes or []:
            scene_refs.append((str(chapter.id), str(scene.id)))
    return scene_refs


def _render_story_structure(story, selected_chapter, selected_scene):
    with st.container(key="studio_story_structure"):
        st.markdown(
            f"""
            <div class="studio-panel-heading">
                <div>
                    <div class="studio-panel-kicker">STORY STRUCTURE</div>
                    <div class="studio-panel-description">Chapters and scenes</div>
                </div>
                <div class="studio-panel-status">{len(story.chapters or [])} CHAPTERS</div>
            </div>
            """,
            unsafe_allow_html=True,
        )

        button_configs = []
        current_chapter_id = str(selected_chapter.id) if selected_chapter else None
        current_scene_id = str(selected_scene.id) if selected_scene else None

        if not story.chapters:
            st.markdown(
                '<div class="studio-empty-state">No chapters have been created yet.</div>',
                unsafe_allow_html=True,
            )
        else:
            for chapter_index, chapter in enumerate(story.chapters):
                chapter_id = str(chapter.id)
                chapter_title = _safe_text(chapter.title or "Untitled Chapter")
                chapter_number = getattr(chapter, "number", chapter_index + 1)
                if str(chapter.title or "").strip().lower() == "prologue":
                    chapter_label = "PROLOGUE"
                else:
                    chapter_label = f"CHAPTER {chapter_number:02d} · {chapter_title}"

                with st.expander(
                    chapter_label,
                    expanded=(chapter_id == current_chapter_id),
                ):
                    chapter_scenes = chapter.scenes or []
                    if not chapter_scenes:
                        st.caption("No scenes in this chapter yet.")
                    for scene_index, scene in enumerate(chapter_scenes):
                        scene_key = f"studio_scene_option_{chapter_index}_{scene_index}"
                        is_selected = (
                            chapter_id == current_chapter_id
                            and str(scene.id) == current_scene_id
                        )
                        with st.container(key=scene_key):
                            st.button(
                                f"SCENE {scene_index + 1:02d} · {scene.title}",
                                key=f"studio_scene_select_{chapter_index}_{scene_index}",
                                type="primary" if is_selected else "secondary",
                                use_container_width=True,
                                on_click=_select_studio_scene,
                                args=(chapter_id, str(scene.id)),
                            )
                        button_configs.append(
                            {
                                "selector": f".st-key-{scene_key} [data-testid='stButton'] button",
                                "variant": BUTTON_GOLD_MOVING if is_selected else BUTTON_GOLD,
                                "moving_light": is_selected,
                            }
                        )

        if button_configs:
            render_button_system(
                button_configs,
                helper_key="studio_story_structure_button_system",
            )

        with st.container(key="studio_structure_actions"):
            st.button(
                "＋  ADD SCENE",
                key="studio_add_scene_placeholder",
                use_container_width=True,
                disabled=True,
                help="Scene creation will be connected in a later Studio implementation step.",
            )
            st.button(
                "＋  START NEXT CHAPTER",
                key="studio_add_chapter_placeholder",
                use_container_width=True,
                disabled=True,
                help="Chapter creation will be connected in a later Studio implementation step.",
            )


def _render_scene_toolbar(story, chapter, scene):
    scene_refs = _get_ordered_scene_refs(story)
    current_ref = (
        (str(chapter.id), str(scene.id))
        if chapter is not None and scene is not None
        else None
    )
    try:
        current_index = scene_refs.index(current_ref)
    except ValueError:
        current_index = -1

    previous_ref = scene_refs[current_index - 1] if current_index > 0 else None
    next_ref = (
        scene_refs[current_index + 1]
        if current_index >= 0 and current_index + 1 < len(scene_refs)
        else None
    )

    previous_column, title_column, next_column = st.columns([0.12, 0.76, 0.12])
    with previous_column:
        with st.container(key="studio_scene_previous"):
            st.button(
                "‹",
                key="studio_scene_previous_button",
                disabled=previous_ref is None,
                on_click=_select_studio_scene,
                args=previous_ref if previous_ref else ("", ""),
                use_container_width=True,
            )
    with title_column:
        chapter_label = (
            f"CHAPTER {getattr(chapter, 'number', 1):02d}"
            if chapter is not None
            else "CHAPTER"
        )
        scene_label = scene.title if scene is not None else "No scene selected"
        st.markdown(
            f'<div class="studio-scene-toolbar-title">{chapter_label} · {_safe_text(scene_label)}</div>',
            unsafe_allow_html=True,
        )
    with next_column:
        with st.container(key="studio_scene_next"):
            st.button(
                "›",
                key="studio_scene_next_button",
                disabled=next_ref is None,
                on_click=_select_studio_scene,
                args=next_ref if next_ref else ("", ""),
                use_container_width=True,
            )

    render_button_system(
        [
            {
                "selector": ".st-key-studio_scene_previous [data-testid='stButton'] button",
                "variant": BUTTON_GOLD,
                "moving_light": False,
            },
            {
                "selector": ".st-key-studio_scene_next [data-testid='stButton'] button",
                "variant": BUTTON_GOLD,
                "moving_light": False,
            },
        ],
        helper_key="studio_scene_navigation_button_system",
    )


def _render_scene_elements(story, scene):
    with st.container(key="studio_scene_elements"):
        st.markdown('<div class="studio-section-heading">SCENE ELEMENTS</div>', unsafe_allow_html=True)

        character_names = []
        for character_id in (scene.character_ids or []) if scene is not None else []:
            character = story.get_character(character_id)
            if character is not None:
                character_names.append(character.name)

        location = (
            story.get_location(scene.location_id)
            if scene is not None and scene.location_id is not None
            else None
        )
        artifact_names = []
        for artifact_id in (scene.artifact_ids or []) if scene is not None else []:
            artifact = story.get_artifact(artifact_id)
            if artifact is not None:
                artifact_names.append(artifact.name)

        element_columns = st.columns(3, gap="small")
        values = (
            ("CHARACTERS", ", ".join(character_names) or "None assigned"),
            ("LOCATION", location.name if location is not None else "None assigned"),
            ("ARTIFACTS", ", ".join(artifact_names) or "None assigned"),
        )
        for column, (label, value) in zip(element_columns, values):
            with column:
                st.markdown(
                    f"""
                    <div class="studio-scene-element-card">
                        <div class="studio-scene-element-label">{label}</div>
                        <div class="studio-scene-element-value">{_safe_text(value)}</div>
                    </div>
                    """,
                    unsafe_allow_html=True,
                )


def _render_scene_workspace(story, project_creation_service, chapter, scene):
    with st.container(key="studio_scene_workspace"):
        _render_scene_toolbar(story, chapter, scene)

        if chapter is None or scene is None:
            st.markdown(
                '<div class="studio-empty-state">Choose a scene from Story Structure to begin.</div>',
                unsafe_allow_html=True,
            )
            return

        scene_number = next(
            (index for index, item in enumerate(chapter.scenes or [], start=1) if item.id == scene.id),
            1,
        )
        st.markdown(
            f'<div class="studio-section-heading">CHAPTER {chapter.number:02d} · SCENE {scene_number:02d}</div>',
            unsafe_allow_html=True,
        )

        image_column, narrative_column = st.columns([1.08, .92], gap="small")
        with image_column:
            if scene.illustration_id is not None:
                illustration = story.get_illustration(scene.illustration_id)
                if illustration is not None:
                    try:
                        image_bytes = project_creation_service.image_storage.get(
                            illustration.storage_key
                        )
                        with st.container(key="studio_scene_illustration"):
                            st.image(image_bytes, use_container_width=True)
                    except Exception as error:
                        st.caption(f"Scene illustration is currently unavailable: {error}")
                else:
                    st.markdown(
                        '<div class="studio-scene-narrative-empty">Illustration is not available.</div>',
                        unsafe_allow_html=True,
                    )
            else:
                st.markdown(
                    '<div class="studio-scene-narrative-empty">No illustration has been generated for this scene yet.</div>',
                    unsafe_allow_html=True,
                )

        with narrative_column:
            narrative = scene.content or ""
            if narrative:
                st.markdown(
                    f'<div class="studio-scene-narrative">{_safe_text(narrative).replace(chr(10), "<br>")}</div>',
                    unsafe_allow_html=True,
                )
            else:
                st.markdown(
                    '<div class="studio-scene-narrative-empty">This scene is waiting for its story.</div>',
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

        _render_scene_elements(story, scene)


def _render_right_ai_panel(story, selected_scene):
    scene_title = selected_scene.title if selected_scene is not None else "No scene selected"

    st.markdown(
        """
        <div class="studio-panel-heading">
            <div>
                <div class="studio-panel-kicker">AI CO-AUTHOR</div>
                <div class="studio-panel-description">What would you like to do with this scene?</div>
            </div>
            <div class="studio-panel-status">AI</div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    st.markdown(
        f"""
        <div class="studio-context-box">
            <div class="studio-context-label">CURRENT SCENE</div>
            <div class="studio-context-value">{_safe_text(scene_title)}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    action_labels = (
        "✎  Edit selected element",
        "▤  Rewrite scene",
        "＋  Expand scene",
        "☼  Change atmosphere",
        "⤨  Suggest alternatives",
    )
    st.markdown(
        '<div class="studio-action-list">'
        + "".join(
            f'<div class="studio-action-item">{_safe_text(label)}</div>'
            for label in action_labels
        )
        + "</div>",
        unsafe_allow_html=True,
    )

    st.markdown(
        """
        <div class="studio-chat-message">
            <div class="studio-chat-author">FABLE REALM · AI CO-AUTHOR</div>
            <div class="studio-chat-copy">
                Select a scene or an element to establish the context for your next creative step.
                The AI Co-Author conversation and editing actions will be connected in the next
                implementation step.
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    st.text_area(
        "Message to AI Co-Author",
        placeholder="Describe the change you'd like to make...",
        height=86,
        disabled=True,
        key="studio_ai_message",
        label_visibility="collapsed",
    )
    st.button(
        "SEND TO CO-AUTHOR  →",
        key="studio_ai_send",
        use_container_width=True,
        disabled=True,
    )
    render_button_system(
        [
            {
                "selector": ".st-key-studio_ai_send [data-testid='stButton'] button",
                "variant": BUTTON_GOLD,
                "moving_light": False,
            }
        ],
        helper_key="studio_ai_send_button_system",
    )


def _render_story_elements_directory(story):
    st.markdown(
        """
        <div class="studio-panel-heading">
            <div>
                <div class="studio-panel-kicker">STORY ELEMENTS</div>
                <div class="studio-panel-description">Characters, places and connections</div>
            </div>
            <div class="studio-panel-status">LIBRARY</div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    world = story.world
    with st.expander(f"WORLD · {1 if world is not None else 0}", expanded=True):
        if world is not None:
            st.markdown(
                f"""
                <div class="studio-element-card">
                    <div class="studio-element-name">{_safe_text(world.name)}</div>
                    <div class="studio-element-role">STORY WORLD</div>
                    <div class="studio-element-description">{_safe_text(world.description)}</div>
                </div>
                """,
                unsafe_allow_html=True,
            )
        else:
            st.caption("No world profile has been added yet.")

    with st.expander(f"CHARACTERS · {len(story.characters or [])}", expanded=False):
        if story.characters:
            for character in story.characters:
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
        else:
            st.caption("No character profiles have been added yet.")

    with st.expander(f"LOCATIONS · {len(story.locations or [])}", expanded=False):
        if story.locations:
            for location in story.locations:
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
        else:
            st.caption("No locations have been added yet.")

    with st.expander(f"ARTIFACTS · {len(story.artifacts or [])}", expanded=False):
        if story.artifacts:
            for artifact in story.artifacts:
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
        else:
            st.caption("No artifacts have been added yet.")

    with st.expander(f"RELATIONSHIPS · {len(story.relationships or [])}", expanded=False):
        characters = {character.id: character for character in story.characters or []}
        if story.relationships:
            for relationship in story.relationships:
                first_character = characters.get(relationship.character_id)
                second_character = characters.get(relationship.related_character_id)
                first_name = first_character.name if first_character else "Unknown character"
                second_name = second_character.name if second_character else "Unknown character"
                st.markdown(
                    f"""
                    <div class="studio-relationship-card">
                        <div class="studio-relationship-node">{_safe_text(first_name)}</div>
                        <div class="studio-relationship-edge">{_safe_text(relationship.relationship_type)}<br>↔</div>
                        <div class="studio-relationship-node">{_safe_text(second_name)}</div>
                    </div>
                    <div class="studio-element-description">{_safe_text(relationship.description)}</div>
                    """,
                    unsafe_allow_html=True,
                )
        else:
            st.caption("No relationships have been defined yet.")


def _render_right_panel(story, selected_scene):
    with st.container(key="studio_right_panel"):
        active_tab = st.session_state.get("studio_right_panel_tab", "ai")
        if active_tab not in RIGHT_PANEL_TABS:
            active_tab = "ai"
            st.session_state["studio_right_panel_tab"] = active_tab

        ai_column, elements_column = st.columns(2, gap="small")
        with ai_column:
            with st.container(key="studio_right_tab_ai"):
                st.button(
                    "AI CO-AUTHOR",
                    key="studio_right_tab_ai_button",
                    type="primary" if active_tab == "ai" else "secondary",
                    use_container_width=True,
                    on_click=_set_right_panel_tab,
                    args=("ai",),
                )
        with elements_column:
            with st.container(key="studio_right_tab_elements"):
                st.button(
                    "ELEMENTS",
                    key="studio_right_tab_elements_button",
                    type="primary" if active_tab == "elements" else "secondary",
                    use_container_width=True,
                    on_click=_set_right_panel_tab,
                    args=("elements",),
                )

        render_button_system(
            [
                {
                    "selector": ".st-key-studio_right_tab_ai [data-testid='stButton'] button",
                    "variant": BUTTON_GOLD_MOVING if active_tab == "ai" else BUTTON_GOLD,
                    "moving_light": active_tab == "ai",
                },
                {
                    "selector": ".st-key-studio_right_tab_elements [data-testid='stButton'] button",
                    "variant": BUTTON_GOLD_MOVING if active_tab == "elements" else BUTTON_GOLD,
                    "moving_light": active_tab == "elements",
                },
            ],
            helper_key="studio_right_panel_tabs_button_system",
        )

        if active_tab == "ai":
            _render_right_ai_panel(story, selected_scene)
        else:
            _render_story_elements_directory(story)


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
    """Render the three-panel Studio and initialize its story on first entry."""
    _render_studio_styles()

    project_id = st.session_state.get("concept_project_id")
    if project_id is None:
        _render_studio_header()
        with st.container(key="studio_error_state"):
            st.error("No active project was found. Return to Home and open a project first.")
        return

    try:
        project, story = _initialize_or_load_story(
            services=services,
            project_id=project_id,
            user_id=user_id,
        )
    except Exception as error:
        logging.exception("Studio initialization failed")
        _render_studio_header()
        with st.container(key="studio_error_state"):
            st.error(f"Studio could not be opened: {type(error).__name__}: {error}")
            st.info("Your Blueprint remains available. Return to Blueprint and retry when ready.")
        return

    if st.session_state.get("_studio_loaded_project_id") != str(project.id):
        st.session_state["_studio_loaded_project_id"] = str(project.id)
        st.session_state["studio_right_panel_tab"] = "ai"
        st.session_state.pop("studio_chapter_id", None)
        st.session_state.pop("studio_scene_id", None)
        st.session_state.pop("studio_chapter_picker", None)
        st.session_state.pop("studio_scene_picker", None)
        st.session_state.pop("_studio_active_chapter_id", None)

    project_creation_service = services["project_creation_service"]
    chapters = story.chapters or []
    chapter, scene = _get_scene_selection(story)
    chapter_count = len(chapters)

    _render_studio_header(chapter_count=chapter_count)

    with st.container(key="studio_workspace"):
        genre = getattr(getattr(story, "settings", None), "genre", "")
        with st.container(key="studio_project_header"):
            st.markdown(
                f"""
                <div class="studio-project-header-content">
                    <div>
                        <div class="studio-eyebrow">STORYTELLING STUDIO · STEP THREE</div>
                        <div class="studio-project-title">{_safe_text(project.title or story.title)}</div>
                        <div class="studio-project-subtitle">{_safe_text(genre)} · Your story workspace</div>
                    </div>
                    <div class="studio-project-status">
                        <span class="studio-project-status-dot"></span>
                        {_safe_text(project.status or "DRAFT").upper()}
                    </div>
                </div>
                """,
                unsafe_allow_html=True,
            )

        with st.container(key="studio_workbench"):
            structure_column, scene_column, right_column = st.columns(
                [0.88, 2.05, 1.45],
                gap="small",
            )
            with structure_column:
                _render_story_structure(story, chapter, scene)
            with scene_column:
                _render_scene_workspace(
                    story=story,
                    project_creation_service=project_creation_service,
                    chapter=chapter,
                    scene=scene,
                )
            with right_column:
                _render_right_panel(story, scene)
