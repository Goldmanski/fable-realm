import json
"""Fable Realm — Storytelling Studio interface.

Studio uses a three-panel creative workspace: story structure, the selected
scene, and the AI Co-Author / elements panel. The shared workflow header,
project initialization, scene selection, and existing story data remain intact.
"""

from html import escape
import base64
import hashlib
import logging
import mimetypes
import re
from uuid import uuid4
from typing import Literal
from pydantic import BaseModel

import streamlit as st
import streamlit.components.v1 as components

from src.fable_realm.domain.artifact import Artifact
from src.fable_realm.domain.chapter import Chapter
from src.fable_realm.domain.character import Character
from src.fable_realm.domain.location import Location
from src.fable_realm.domain.relationship import Relationship
from src.fable_realm.domain.scene import Scene
from src.fable_realm.application.story_changes import DialogueDraft
from src.fable_realm.application.story_editing import prepare_dialogue_change
from src.fable_realm.ui.story_impact import show_dialogue_preview
from src.fable_realm.infrastructure.story_repository import StoryEditConflict

from src.fable_realm.ui.navigation import render_navigation
from src.fable_realm.ui.typography import render_typography_system
from src.fable_realm.ui.scrollbars import render_scrollbar_system
from src.fable_realm.ui.story_navigation import StoryNavigation
from src.fable_realm.ui.loading_screen import fullscreen_loading_screen
from src.fable_realm.ui.workflow_progress import (
    STUDIO_CHAPTER_TARGET,
    render_workflow_progress,
)
from src.fable_realm.ui.ai_personalities import build_coauthor_prompt
from src.fable_realm.ui.ai_coauthor import (
    gold_frame_corner_css,
    render_coauthor_header,
    render_coauthor_workspace,
    render_workflow_progress_palette,
)
from src.fable_realm.ui.buttons import (
    BUTTON_GOLD,
    BUTTON_ICON_DELETE,
    BUTTON_ICON_INFO,
    render_button_system,
)


DEFAULT_MODEL = "gpt-4o"


class DialogueEditProposal(BaseModel):
    text: str


class DialogueConversationResponse(BaseModel):
    intent: Literal["discuss", "propose", "select_version", "accept", "reject", "clarify"]
    comment: str
    proposed_text: str | None
    version_number: int | None


def _safe_text(value):
    if value is None:
        return ""
    return escape(str(value))


def _render_studio_styles():
    studio_styles = """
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

        :root {
            --fable-studio-header-height: 190px;
        }

        /* Shared fixed header: same position and dimensions as Concept/Blueprint. */
        .st-key-studio_workspace_top {
            position: fixed !important;
            z-index: 1000000 !important;
            top: 0 !important;
            left: 0 !important;
            right: 0 !important;
            width: 100vw !important;
            height: var(--fable-studio-header-height) !important;
            min-height: var(--fable-studio-header-height) !important;
            max-height: var(--fable-studio-header-height) !important;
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
            position: relative;
            width: 100%;
            max-width: 1780px;
            margin: var(--fable-workspace-content-offset, 140px) auto 0 !important;
        }

        /* Layout scripts must not add invisible height after the workbench. */
        [data-testid="stElementContainer"]:has(.st-key-studio_layout_helpers),
        .st-key-studio_layout_helpers {
            position: fixed !important;
            top: 0 !important;
            left: 0 !important;
            width: 1px !important;
            height: 0 !important;
            min-width: 0 !important;
            min-height: 0 !important;
            max-width: 1px !important;
            max-height: 0 !important;
            margin: 0 !important;
            padding: 0 !important;
            overflow: hidden !important;
            opacity: 0 !important;
            pointer-events: none !important;
            z-index: -1 !important;
        }

        .st-key-studio_layout_helpers > [data-testid="stVerticalBlock"] {
            height: 0 !important;
            min-height: 0 !important;
            gap: 0 !important;
            overflow: hidden !important;
        }

        @media (min-width: 1281px) {
            :root:not(:fullscreen) [data-testid="stMainBlockContainer"],
            :root:not(:fullscreen) .block-container {
                padding-bottom: 16px !important;
            }

            :root:not(:fullscreen) [data-testid="stMain"] {
                overflow-y: auto !important;
                overscroll-behavior-y: auto !important;
            }

            :root:not(:fullscreen) body,
            :root:not(:fullscreen) [data-testid="stAppViewContainer"],
            :root:not(:fullscreen) .st-key-studio_scene_workspace,
            :root:not(:fullscreen) .st-key-studio_story_structure,
            :root:not(:fullscreen) .st-key-studio_right_panel,
            :root:not(:fullscreen) .st-key-studio_scene_narrative,
            :root:not(:fullscreen) [class*="st-key-studio_chapter_flyout_"],
            :root:not(:fullscreen) [class*="st-key-studio_scene_flyout_"],
            :root:not(:fullscreen) [class*="st-key-studio_element_flyout_"] {
                overscroll-behavior-y: auto !important;
            }
        }

        /* In desktop fullscreen, pin Studio like Concept; windowed mode keeps page scrolling. */
        @media (min-width: 1281px) {
            :root:fullscreen,
            :root:fullscreen body,
            :root:fullscreen [data-testid="stAppViewContainer"],
            :root:fullscreen [data-testid="stMain"],
            :root:fullscreen [data-testid="stMainBlockContainer"],
            :root:fullscreen .block-container {
                height: 100vh !important;
                max-height: 100vh !important;
                max-width: none !important;
                width: 100% !important;
                padding: 0 !important;
                margin: 0 !important;
                overflow: hidden !important;
            }

            :root:fullscreen .st-key-studio_workspace {
                position: fixed !important;
                z-index: 1 !important;
                top: 0 !important;
                right: 0 !important;
                bottom: 0 !important;
                left: 0 !important;
                width: var(--fable-stage-width) !important;
                max-width: none !important;
                height: 100vh !important;
                max-height: 100vh !important;
                box-sizing: border-box !important;
                padding: var(--fable-stage-content-top) 0 var(--fable-stage-bottom-gap) !important;
                margin: 0 auto !important;
                overflow: hidden !important;
            }

            :root:fullscreen .st-key-studio_workspace > [data-testid="stVerticalBlock"] {
                display: flex !important;
                flex-direction: column !important;
                height: 100% !important;
                min-height: 0 !important;
                overflow: hidden !important;
                gap: 16px !important;
            }

            :root:fullscreen .st-key-studio_workspace > [data-testid="stVerticalBlock"] > [data-testid="stElementContainer"]:has(.st-key-studio_project_header) {
                flex: 0 0 auto !important;
                min-height: 0 !important;
            }

            :root:fullscreen .st-key-studio_workspace > [data-testid="stVerticalBlock"] > [data-testid="stElementContainer"]:has(.st-key-studio_workbench) {
                flex: 1 1 0% !important;
                min-height: 0 !important;
            }

            :root:fullscreen .st-key-studio_workbench {
                height: 100% !important;
                min-height: 0 !important;
            }

            :root:fullscreen .st-key-studio_workbench > [data-testid="stVerticalBlock"] {
                display: flex !important;
                flex-direction: column !important;
                height: 100% !important;
                min-height: 0 !important;
            }

            :root:fullscreen .st-key-studio_workbench > [data-testid="stVerticalBlock"] > [data-testid="stElementContainer"]:has([data-testid="stHorizontalBlock"]) {
                display: flex !important;
                flex: 1 1 0% !important;
                min-height: 0 !important;
            }

            :root:fullscreen .st-key-studio_workbench [data-testid="stHorizontalBlock"]:has(.st-key-studio_story_structure) {
                flex: 1 1 0% !important;
                height: 100% !important;
                min-height: 0 !important;
                align-items: stretch !important;
            }

            :root:fullscreen .st-key-studio_workbench [data-testid="stHorizontalBlock"]:has(.st-key-studio_story_structure) > [data-testid="column"] {
                display: flex !important;
                flex: 1 1 0% !important;
                height: 100% !important;
                min-height: 0 !important;
                align-items: stretch !important;
            }

            :root:fullscreen .st-key-studio_workbench [data-testid="stHorizontalBlock"]:has(.st-key-studio_story_structure) > [data-testid="column"] > [data-testid="stElementContainer"] {
                display: flex !important;
                flex: 1 1 0% !important;
                min-height: 0 !important;
            }

            :root:fullscreen .st-key-studio_story_structure,
            :root:fullscreen .st-key-studio_scene_workspace,
            :root:fullscreen .st-key-studio_right_panel {
                height: 100% !important;
                min-height: 0 !important;
                max-height: 100% !important;
                box-sizing: border-box !important;
            }

            :root:fullscreen .st-key-studio_scene_workspace {
                overflow: hidden !important;
            }

            :root:fullscreen .st-key-studio_story_structure {
                overflow: visible !important;
            }

        }

        /* Match Blueprint's 16px spacing between the project header and workbench. */
        .st-key-studio_workspace > [data-testid="stVerticalBlock"] {
            gap: 16px !important;
        }

        .st-key-studio_error_state {
            width: 100%;
            max-width: 1780px;
            /* The fixed header is out of flow, so reserve its full height here. */
            margin: calc(var(--fable-studio-header-height) + var(--fable-workflow-content-gap, 16px)) auto 0 !important;
        }

        /* Project identity: Blueprint-style framed header below workflow progress. */
        .st-key-studio_project_header {
            position: relative;
            width: 100%;
            min-height: 0;
            box-sizing: border-box;
            margin: 0 !important;
            padding: 14px 26px 22px;
            overflow: hidden;
            border: 1px solid rgba(184,154,98,.36);
            border-radius: 13px;
            background:
                linear-gradient(110deg,rgba(214,183,126,.085) 0%,rgba(214,183,126,.035) 34%,transparent 68%),
                #0c1118;
            box-shadow: inset 0 0 38px rgba(214,183,126,.025);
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



        .studio-project-title {
            margin-top: 6px;
            color: #F1E6D2;
            font: 29px/1.12 Georgia, serif;
            letter-spacing: .1px;
        }

        .studio-project-status {
            display: inline-flex;
            align-items: center;
            gap: 7px;
            padding: 8px 13px;
            border: 1px solid rgba(214,183,126,.30);
            border-radius: 999px;
            background: rgba(12,17,24,.75);
            white-space: nowrap;
        }

        .studio-project-status-dot {
            width: 6px;
            height: 6px;
            border-radius: 50%;
            background: #D6B77E;
            box-shadow: 0 0 8px rgba(214,183,126,.45);
        }

        @media (min-width: 761px) {
            .studio-project-status {
                position: absolute;
                top: calc(50% + 4px);
                right: 26px;
                transform: translateY(-50%);
            }
        }

        /* Three-panel workbench mirrors the intended Studio composition. */
        .st-key-studio_workbench {
            width: 100%;
        }

        .st-key-studio_scene_workspace {
            position: relative;
            z-index: 1 !important;
            box-sizing: border-box;
            min-width: 0;
            height: max(520px, min(760px, calc(100vh - 365px))) !important;
            min-height: 520px !important;
            padding: 15px;
            overflow-y: auto;
            border: 1px solid rgba(184,154,98,.36);
            border-radius: 12px;
            background:
                linear-gradient(110deg,rgba(214,183,126,.085) 0%,rgba(214,183,126,.035) 34%,transparent 68%),
                #0c1118;
            box-shadow: inset 0 0 38px rgba(214,183,126,.025), 0 10px 28px rgba(0,0,0,.13);
        }

        .st-key-studio_story_structure,
        .st-key-studio_right_panel {
            position: relative;
            z-index: 200 !important;
            box-sizing: border-box;
            min-width: 0;
            height: 100% !important;
            min-height: 520px;
            max-height: none;
            flex: 1 1 auto !important;
            max-height: none;
            padding: 15px 15px 17px;
            overflow-y: auto;
            scrollbar-width: thin;
            scrollbar-color: rgba(214,183,126,.26) transparent;
            border: 1px solid rgba(184,154,98,.36);
            border-radius: 12px;
            background:
                linear-gradient(110deg,rgba(214,183,126,.085) 0%,rgba(214,183,126,.035) 34%,transparent 68%),
                #0c1118;
            box-shadow: inset 0 0 38px rgba(214,183,126,.025), 0 10px 28px rgba(0,0,0,.13);
        }

        .st-key-studio_story_structure {
            display: flex !important;
            flex-direction: column !important;
            overflow: visible !important;
            z-index: 2000 !important;
        }

        .st-key-studio_story_structure > [data-testid="stVerticalBlock"] {
            display: flex !important;
            flex: 1 1 0% !important;
            flex-direction: column !important;
            min-height: 0 !important;
            height: 0 !important;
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

        .st-key-studio_scene_workspace > [data-testid="stVerticalBlock"] {
            gap: 8px !important;
        }

        .studio-panel-heading {
            display: flex;
            justify-content: space-between;
            align-items: center;
            gap: 10px;
            padding-bottom: 12px;
            border-bottom: 1px solid rgba(214,183,126,.15);
        }



        .studio-panel-description {
            margin-top: 5px;
            color: rgba(224,214,196,.55);
            font: 11px/1.4 Georgia, serif;
        }

        .studio-panel-status {
            color: rgba(224,214,196,.48) !important;
            white-space: nowrap;
        }

        /* Navigation and editing context share one panel. */
        .st-key-studio_story_structure {
            display: flex !important;
            flex-direction: column !important;
        }

        .st-key-studio_story_structure :is([data-testid="stVerticalBlock"], [data-testid="stVerticalBlockBorderWrapper"]):has(> .st-key-studio_structure_review, > :has(.st-key-studio_structure_review)):not(.st-key-studio_structure_review) {
            display: flex !important;
            flex-direction: column !important;
            flex: 1 1 auto !important;
            min-height: 0 !important;
        }

        .st-key-studio_story_structure :is([data-testid="stVerticalBlock"], [data-testid="stVerticalBlockBorderWrapper"]) > :is(.st-key-studio_structure_review, :has(.st-key-studio_structure_review)):not(:has(.st-key-studio_structure_navigation)) {
            position: relative !important;
            margin-top: auto !important;
            flex: 0 0 auto !important;
            width: 100% !important;
            min-width: 0 !important;
        }

        .st-key-studio_structure_review > [data-testid="stVerticalBlock"] {
            gap: 0 !important;
        }

        /* Cascading Story Structure navigation. */
        .st-key-studio_structure_navigation {
            position: relative !important;
            z-index: 70 !important;
            overflow: visible !important;
        }

        .st-key-studio_structure_navigation > [data-testid="stVerticalBlock"] {
            gap: 5px !important;
            overflow: visible !important;
        }

        .st-key-studio_structure_navigation,
        .st-key-studio_structure_navigation > [data-testid="stVerticalBlock"] {
            height: auto !important;
            min-height: 0 !important;
            flex: 0 0 auto !important;
        }

        .st-key-studio_story_structure [data-testid="stElementContainer"] {
            overflow: visible !important;
        }

        [class*="st-key-studio_chapter_node_"],
        [class*="st-key-studio_scene_node_"],
        [class*="st-key-studio_category_node_"] {
            position: relative !important;
            overflow: visible !important;
            min-width: 0 !important;
        }

        [class*="st-key-studio_chapter_node_"] > [data-testid="stVerticalBlock"],
        [class*="st-key-studio_scene_node_"] > [data-testid="stVerticalBlock"],
        [class*="st-key-studio_category_node_"] > [data-testid="stVerticalBlock"],
        [class*="st-key-studio_chapter_flyout_"] > [data-testid="stVerticalBlock"],
        [class*="st-key-studio_scene_flyout_"] > [data-testid="stVerticalBlock"],
        [class*="st-key-studio_element_flyout_"] > [data-testid="stVerticalBlock"] {
            gap: 4px !important;
            min-width: 0 !important;
            overflow: visible !important;
        }

        [class*="st-key-studio_chapter_node_"] { z-index: 75 !important; }
        [class*="st-key-studio_scene_node_"] { z-index: 76 !important; }
        [class*="st-key-studio_category_node_"] { z-index: 77 !important; }
        [class*="st-key-studio_chapter_node_"]:hover,
        [class*="st-key-studio_chapter_node_"]:focus-within { z-index: 2000 !important; }
        [class*="st-key-studio_scene_node_"]:hover,
        [class*="st-key-studio_scene_node_"]:focus-within { z-index: 2001 !important; }
        [class*="st-key-studio_category_node_"]:hover,
        [class*="st-key-studio_category_node_"]:focus-within { z-index: 2002 !important; }

        [class*="st-key-studio_chapter_flyout_"],
        [class*="st-key-studio_scene_flyout_"],
        [class*="st-key-studio_element_flyout_"] {
            position: absolute !important;
            display: none !important;
            top: 0 !important;
            left: calc(100% - 1px) !important;
            z-index: 3000 !important;
            min-width: 0 !important;
            overflow: visible !important;
            box-sizing: border-box !important;
            padding: 8px !important;
            border: 1px solid rgba(184,154,98,.50) !important;
            border-radius: 10px !important;
            background: linear-gradient(110deg,rgba(214,183,126,.08),transparent 74%), #0c1118 !important;
            box-shadow: 0 14px 36px rgba(0,0,0,.62), inset 0 0 22px rgba(214,183,126,.025) !important;
            scrollbar-width: thin;
            scrollbar-color: rgba(214,183,126,.42) transparent;
        }

        [class*="st-key-studio_chapter_flyout_"] {
            width: 270px !important;
            max-width: min(270px, calc(100vw - 48px)) !important;
        }
        [class*="st-key-studio_scene_flyout_"] {
            width: 258px !important;
            max-width: min(258px, calc(100vw - 48px)) !important;
        }
        [class*="st-key-studio_element_flyout_"] {
            width: 248px !important;
            max-width: min(248px, calc(100vw - 48px)) !important;
            max-height: calc(100vh - 120px) !important;
            overflow-x: hidden !important;
            overflow-y: auto !important;
        }

        [class*="st-key-studio_chapter_node_"] [data-testid="stElementContainer"]:has([class*="st-key-studio_chapter_flyout_"]),
        [class*="st-key-studio_scene_node_"] [data-testid="stElementContainer"]:has([class*="st-key-studio_scene_flyout_"]),
        [class*="st-key-studio_category_node_"] [data-testid="stElementContainer"]:has([class*="st-key-studio_element_flyout_"]) {
            display: none !important;
            margin: 0 !important;
        }

        [class*="st-key-studio_chapter_node_"]:hover [data-testid="stElementContainer"]:has([class*="st-key-studio_chapter_flyout_"]),
        [class*="st-key-studio_scene_node_"]:hover [data-testid="stElementContainer"]:has([class*="st-key-studio_scene_flyout_"]),
        [class*="st-key-studio_category_node_"]:hover [data-testid="stElementContainer"]:has([class*="st-key-studio_element_flyout_"]),
        [class*="st-key-studio_chapter_node_"]:focus-within [data-testid="stElementContainer"]:has([class*="st-key-studio_chapter_flyout_"]),
        [class*="st-key-studio_scene_node_"]:focus-within [data-testid="stElementContainer"]:has([class*="st-key-studio_scene_flyout_"]),
        [class*="st-key-studio_category_node_"]:focus-within [data-testid="stElementContainer"]:has([class*="st-key-studio_element_flyout_"]) {
            display: block !important;
        }

        [class*="st-key-studio_chapter_node_"]:hover [class*="st-key-studio_chapter_flyout_"],
        [class*="st-key-studio_scene_node_"]:hover [class*="st-key-studio_scene_flyout_"],
        [class*="st-key-studio_category_node_"]:hover [class*="st-key-studio_element_flyout_"],
        [class*="st-key-studio_chapter_node_"]:focus-within [class*="st-key-studio_chapter_flyout_"],
        [class*="st-key-studio_scene_node_"]:focus-within [class*="st-key-studio_scene_flyout_"],
        [class*="st-key-studio_category_node_"]:focus-within [class*="st-key-studio_element_flyout_"] {
            display: block !important;
        }

        .st-key-studio_structure_navigation [data-testid="stHorizontalBlock"] {
            display: grid !important;
            grid-template-columns: minmax(0, 1fr) 30px 30px !important;
            align-items: center !important;
            gap: 6px !important;
            width: 100% !important;
            min-width: 0 !important;
        }

        .st-key-studio_structure_navigation [data-testid="column"] {
            width: auto !important;
            min-width: 0 !important;
            flex: none !important;
            padding: 0 !important;
        }

        .st-key-studio_structure_navigation [data-testid="stButton"] {
            width: 100% !important;
            min-width: 0 !important;
        }

        .st-key-studio_structure_navigation [data-testid="stButton"] button:not(.fable-button--icon-info):not(.fable-button--icon-delete) {
            width: 100% !important;
            min-width: 0 !important;
            min-height: 38px !important;
            height: auto !important;
            padding: 8px 10px !important;
            border: 1px solid rgba(214,183,126,.24) !important;
            border-radius: 6px !important;
            color: #E8DDCB !important;
            background: #10151D !important;
            box-shadow: none !important;
            white-space: normal !important;
            overflow-wrap: anywhere !important;
            text-align: left !important;
            justify-content: flex-start !important;
            font: 12px/1.35 Georgia, serif !important;
            letter-spacing: 0 !important;
            transition: border-color .16s ease, color .16s ease, background .16s ease, box-shadow .16s ease !important;
        }

        .st-key-studio_structure_navigation [data-testid="stButton"] button:not(.fable-button--icon-info):not(.fable-button--icon-delete):hover {
            border-color: rgba(214,183,126,.78) !important;
            color: #F1E6D2 !important;
            background: #171C25 !important;
            box-shadow: inset 0 0 18px rgba(214,183,126,.06) !important;
        }

        .st-key-studio_structure_navigation [data-testid="stButton"] button:not(.fable-button--icon-info):not(.fable-button--icon-delete)[kind="primary"] {
            border-color: rgba(214,183,126,.88) !important;
            color: #F1E6D2 !important;
            background: linear-gradient(110deg,rgba(214,183,126,.17),rgba(214,183,126,.07)) !important;
            box-shadow: inset 0 0 18px rgba(214,183,126,.07) !important;
        }

        .st-key-studio_structure_navigation [data-testid="stButton"] button:not(.fable-button--icon-info):not(.fable-button--icon-delete):focus-visible {
            outline: 2px solid rgba(214,183,126,.72) !important;
            outline-offset: 2px !important;
        }

        .st-key-studio_structure_navigation [data-testid="stButton"] button:not(.fable-button--icon-info):not(.fable-button--icon-delete):disabled {
            border-color: rgba(214,183,126,.12) !important;
            color: rgba(224,214,196,.38) !important;
            background: #11151C !important;
            opacity: .8 !important;
        }

        [class*="st-key-studio_add_structure_"] [data-testid="stButton"] button {
            min-height: 35px !important;
            border: 1px solid rgba(214,183,126,.36) !important;
            border-radius: 8px !important;
            color: #D6B77E !important;
            background: linear-gradient(110deg,rgba(214,183,126,.055),transparent 72%), #0b1017 !important;
            font: 700 9px/1.2 Arial, sans-serif !important;
            letter-spacing: .9px !important;
            text-align: center !important;
            justify-content: center !important;
            transition: border-color .16s ease, color .16s ease, background .16s ease, box-shadow .16s ease !important;
        }

        [class*="st-key-studio_add_structure_"] [data-testid="stButton"] button:hover {
            border-color: rgba(214,183,126,.78) !important;
            color: #F1E6D2 !important;
            background: linear-gradient(110deg,rgba(214,183,126,.14),rgba(214,183,126,.035) 72%), #10151D !important;
            box-shadow: inset 0 0 16px rgba(214,183,126,.06) !important;
        }

        .st-key-studio_structure_navigation [class*="st-key-studio_chapter_row_"],
        .st-key-studio_structure_navigation [class*="st-key-studio_scene_row_"],
        .st-key-studio_structure_navigation [class*="st-key-studio_element_row_"] {
            position: relative !important;
            min-width: 0 !important;
            margin: 0 !important;
        }

        .st-key-studio_structure_navigation [class*="st-key-studio_chapter_row_"] > [data-testid="stVerticalBlock"],
        .st-key-studio_structure_navigation [class*="st-key-studio_scene_row_"] > [data-testid="stVerticalBlock"],
        .st-key-studio_structure_navigation [class*="st-key-studio_element_row_"] > [data-testid="stVerticalBlock"] {
            gap: 0 !important;
        }

        .st-key-studio_structure_navigation [class*="st-key-studio_chapter_row_"] [data-testid="stHorizontalBlock"],
        .st-key-studio_structure_navigation [class*="st-key-studio_scene_row_"] [data-testid="stHorizontalBlock"],
        .st-key-studio_structure_navigation [class*="st-key-studio_element_row_"] [data-testid="stHorizontalBlock"] {
            position: relative !important;
            display: grid !important;
            grid-template-columns: minmax(0, 1fr) 21px 21px !important;
            grid-template-rows: minmax(42px, auto) !important;
            align-items: center !important;
            column-gap: 4px !important;
            width: 100% !important;
            min-height: 42px !important;
            margin: 0 !important;
            padding: 0 !important;
        }

        .st-key-studio_structure_navigation [data-testid="stHorizontalBlock"]:has([class*="st-key-studio_nav_detail_"]) {
            position: relative !important;
            display: grid !important;
            grid-template-columns: minmax(0, 1fr) 21px 21px !important;
            grid-template-rows: minmax(42px, auto) !important;
            align-items: center !important;
            column-gap: 4px !important;
            width: 100% !important;
            min-width: 0 !important;
            margin: 0 !important;
            padding: 0 !important;
        }

        .st-key-studio_structure_navigation [class*="st-key-studio_chapter_row_"] [data-testid="stElementContainer"],
        .st-key-studio_structure_navigation [class*="st-key-studio_scene_row_"] [data-testid="stElementContainer"],
        .st-key-studio_structure_navigation [class*="st-key-studio_element_row_"] [data-testid="stElementContainer"] {
            width: 100% !important;
            margin: 0 !important;
            padding: 0 !important;
        }

        .st-key-studio_structure_navigation [class*="st-key-studio_chapter_row_"] [data-testid="stButton"],
        .st-key-studio_structure_navigation [class*="st-key-studio_scene_row_"] [data-testid="stButton"],
        .st-key-studio_structure_navigation [class*="st-key-studio_element_row_"] [data-testid="stButton"] {
            width: 100% !important;
            margin: 0 !important;
        }

        .st-key-studio_structure_navigation [class*="st-key-studio_chapter_row_"] [data-testid="column"],
        .st-key-studio_structure_navigation [class*="st-key-studio_scene_row_"] [data-testid="column"],
        .st-key-studio_structure_navigation [class*="st-key-studio_element_row_"] [data-testid="column"] {
            min-width: 0 !important;
            margin: 0 !important;
            padding: 0 !important;
        }

        .st-key-studio_structure_navigation [class*="st-key-studio_chapter_row_"] [data-testid="column"]:first-child,
        .st-key-studio_structure_navigation [class*="st-key-studio_scene_row_"] [data-testid="column"]:first-child,
        .st-key-studio_structure_navigation [class*="st-key-studio_element_row_"] [data-testid="column"]:first-child {
            display: block !important;
            width: 100% !important;
            max-width: 100% !important;
            grid-column: 1 / 4 !important;
            grid-row: 1 !important;
            z-index: 1 !important;
        }

        .st-key-studio_structure_navigation [data-testid="stHorizontalBlock"]:has([class*="st-key-studio_nav_detail_"]) [data-testid="column"]:first-child {
            display: block !important;
            width: 100% !important;
            max-width: 100% !important;
            grid-column: 1 / 4 !important;
            grid-row: 1 !important;
            z-index: 1 !important;
        }

        .st-key-studio_structure_navigation [class*="st-key-studio_chapter_row_"] [data-testid="column"]:nth-child(2),
        .st-key-studio_structure_navigation [class*="st-key-studio_scene_row_"] [data-testid="column"]:nth-child(2),
        .st-key-studio_structure_navigation [class*="st-key-studio_element_row_"] [data-testid="column"]:nth-child(2) {
            grid-column: 2 !important;
            grid-row: 1 !important;
            z-index: 4 !important;
            display: flex !important;
            width: 20px !important;
            max-width: 20px !important;
            justify-self: center !important;
            align-self: center !important;
            margin: 0 !important;
        }

        .st-key-studio_structure_navigation [data-testid="stHorizontalBlock"]:has([class*="st-key-studio_nav_detail_"]) [data-testid="column"]:nth-child(2) {
            grid-column: 2 !important;
            grid-row: 1 !important;
            z-index: 4 !important;
            display: flex !important;
            width: 20px !important;
            max-width: 20px !important;
            justify-self: center !important;
            align-self: center !important;
            margin: 0 !important;
        }

        .st-key-studio_structure_navigation [class*="st-key-studio_chapter_row_"] [data-testid="column"]:nth-child(3),
        .st-key-studio_structure_navigation [class*="st-key-studio_scene_row_"] [data-testid="column"]:nth-child(3),
        .st-key-studio_structure_navigation [class*="st-key-studio_element_row_"] [data-testid="column"]:nth-child(3) {
            grid-column: 3 !important;
            grid-row: 1 !important;
            z-index: 4 !important;
            display: flex !important;
            width: 20px !important;
            max-width: 20px !important;
            justify-self: center !important;
            align-self: center !important;
            margin: 0 !important;
        }

        .st-key-studio_structure_navigation [data-testid="stHorizontalBlock"]:has([class*="st-key-studio_nav_delete_"]) [data-testid="column"]:nth-child(3) {
            grid-column: 3 !important;
            grid-row: 1 !important;
            z-index: 4 !important;
            display: flex !important;
            width: 20px !important;
            max-width: 20px !important;
            justify-self: center !important;
            align-self: center !important;
            margin: 0 !important;
        }

        .st-key-studio_structure_navigation [class*="st-key-studio_chapter_row_"] [data-testid="column"]:first-child [data-testid="stButton"] button,
        .st-key-studio_structure_navigation [class*="st-key-studio_scene_row_"] [data-testid="column"]:first-child [data-testid="stButton"] button,
        .st-key-studio_structure_navigation [class*="st-key-studio_element_row_"] [data-testid="column"]:first-child [data-testid="stButton"] button {
            box-sizing: border-box !important;
            width: 100% !important;
            min-height: 42px !important;
            padding: 8px 64px 8px 11px !important;
            border: 1px solid rgba(214,183,126,.34) !important;
            border-radius: 8px !important;
            color: #D6B77E !important;
            background: linear-gradient(110deg,rgba(214,183,126,.045),transparent 68%), #0b1017 !important;
            box-shadow: 0 2px 8px rgba(0,0,0,.16) !important;
            font: 700 10px/1.2 Arial, sans-serif !important;
            letter-spacing: .2px !important;
            text-align: left !important;
            justify-content: flex-start !important;
            white-space: nowrap !important;
            overflow: hidden !important;
            text-overflow: clip !important;
            transition: border-color .16s ease, color .16s ease, background .16s ease, box-shadow .16s ease !important;
        }

        .st-key-studio_structure_navigation [data-testid="stHorizontalBlock"]:has([class*="st-key-studio_nav_detail_"]) [data-testid="column"]:first-child [data-testid="stButton"] button {
            box-sizing: border-box !important;
            width: 100% !important;
            min-height: 42px !important;
            padding: 8px 64px 8px 11px !important;
            border: 1px solid rgba(214,183,126,.34) !important;
            border-radius: 8px !important;
            color: #D6B77E !important;
            background: linear-gradient(110deg,rgba(214,183,126,.045),transparent 68%), #0b1017 !important;
            box-shadow: 0 2px 8px rgba(0,0,0,.16) !important;
            font: 700 10px/1.2 Arial, sans-serif !important;
            letter-spacing: .2px !important;
            text-align: left !important;
            justify-content: flex-start !important;
            white-space: nowrap !important;
            overflow: hidden !important;
            text-overflow: clip !important;
        }

        .st-key-studio_structure_navigation [class*="st-key-studio_chapter_row_"] [data-testid="column"]:first-child [data-testid="stButton"] [data-testid="stMarkdownContainer"],
        .st-key-studio_structure_navigation [class*="st-key-studio_scene_row_"] [data-testid="column"]:first-child [data-testid="stButton"] [data-testid="stMarkdownContainer"],
        .st-key-studio_structure_navigation [class*="st-key-studio_element_row_"] [data-testid="column"]:first-child [data-testid="stButton"] [data-testid="stMarkdownContainer"] {
            display: block !important;
            width: 100% !important;
            min-width: 0 !important;
            overflow: hidden !important;
            white-space: nowrap !important;
            text-overflow: clip !important;
        }

        .st-key-studio_structure_navigation [data-testid="stHorizontalBlock"]:has([class*="st-key-studio_nav_detail_"]) [data-testid="column"]:first-child [data-testid="stButton"] [data-testid="stMarkdownContainer"] {
            display: block !important;
            width: 100% !important;
            min-width: 0 !important;
            overflow: hidden !important;
            white-space: nowrap !important;
            text-overflow: clip !important;
        }

        .st-key-studio_structure_navigation [class*="st-key-studio_chapter_row_"] [data-testid="column"]:first-child [data-testid="stButton"] p,
        .st-key-studio_structure_navigation [class*="st-key-studio_scene_row_"] [data-testid="column"]:first-child [data-testid="stButton"] p,
        .st-key-studio_structure_navigation [class*="st-key-studio_element_row_"] [data-testid="column"]:first-child [data-testid="stButton"] p {
            width: max-content !important;
            max-width: none !important;
            margin: 0 !important;
            white-space: nowrap !important;
        }

        .st-key-studio_structure_navigation [data-testid="stHorizontalBlock"]:has([class*="st-key-studio_nav_detail_"]) [data-testid="column"]:first-child [data-testid="stButton"] p {
            width: max-content !important;
            max-width: none !important;
            margin: 0 !important;
            white-space: nowrap !important;
        }

        @keyframes studio-nav-title-marquee {
            from { transform: translate(0, -50%); }
            to { transform: translate(var(--studio-nav-marquee-offset, 0px), -50%); }
        }

        .st-key-studio_structure_navigation [class*="st-key-studio_chapter_toggle_"] button.studio-nav-marquee:hover [data-testid="stMarkdownContainer"] p,
        .st-key-studio_structure_navigation [class*="st-key-studio_scene_toggle_"] button.studio-nav-marquee:hover [data-testid="stMarkdownContainer"] p,
        .st-key-studio_structure_navigation [class*="st-key-studio_element_select_"] button.studio-nav-marquee:hover [data-testid="stMarkdownContainer"] p {
            animation: studio-nav-title-marquee var(--studio-nav-marquee-duration, 3.2s) ease-in-out .25s infinite alternate !important;
        }

        .st-key-studio_structure_navigation [class*="st-key-studio_chapter_row_"] [data-testid="column"]:first-child [data-testid="stButton"] button:hover,
        .st-key-studio_structure_navigation [class*="st-key-studio_scene_row_"] [data-testid="column"]:first-child [data-testid="stButton"] button:hover,
        .st-key-studio_structure_navigation [class*="st-key-studio_element_row_"] [data-testid="column"]:first-child [data-testid="stButton"] button:hover,
        .st-key-studio_structure_navigation [class*="st-key-studio_chapter_row_"]:hover [data-testid="column"]:first-child [data-testid="stButton"] button,
        .st-key-studio_structure_navigation [class*="st-key-studio_scene_row_"]:hover [data-testid="column"]:first-child [data-testid="stButton"] button,
        .st-key-studio_structure_navigation [class*="st-key-studio_element_row_"]:hover [data-testid="column"]:first-child [data-testid="stButton"] button {
            border-color: rgba(214,183,126,.74) !important;
            color: #F1E6D2 !important;
            background: linear-gradient(110deg,rgba(214,183,126,.12),rgba(214,183,126,.025) 72%), #111720 !important;
            box-shadow: inset 0 0 16px rgba(214,183,126,.045), 0 3px 10px rgba(0,0,0,.2) !important;
        }

        .st-key-studio_structure_navigation [data-testid="stHorizontalBlock"]:has([class*="st-key-studio_nav_detail_"]) [data-testid="column"]:first-child [data-testid="stButton"] button:hover {
            border-color: rgba(214,183,126,.74) !important;
            color: #F1E6D2 !important;
            background: linear-gradient(110deg,rgba(214,183,126,.12),rgba(214,183,126,.025) 72%), #111720 !important;
            box-shadow: inset 0 0 16px rgba(214,183,126,.045), 0 3px 10px rgba(0,0,0,.2) !important;
        }

        .st-key-studio_structure_navigation [class*="st-key-studio_chapter_row_"] [data-testid="column"]:first-child [data-testid="stButton"] button[kind="primary"],
        .st-key-studio_structure_navigation [class*="st-key-studio_scene_row_"] [data-testid="column"]:first-child [data-testid="stButton"] button[kind="primary"],
        .st-key-studio_structure_navigation [class*="st-key-studio_element_row_"] [data-testid="column"]:first-child [data-testid="stButton"] button[kind="primary"] {
            border-color: rgba(214,183,126,.82) !important;
            color: #F1E6D2 !important;
            background: linear-gradient(110deg,rgba(214,183,126,.14),rgba(214,183,126,.045) 72%), #111720 !important;
            box-shadow: inset 0 0 14px rgba(214,183,126,.055), 0 2px 8px rgba(0,0,0,.16) !important;
        }

        .st-key-studio_structure_navigation [data-testid="stHorizontalBlock"]:has([class*="st-key-studio_nav_detail_"]) [data-testid="column"]:first-child [data-testid="stButton"] button[kind="primary"] {
            border-color: rgba(214,183,126,.82) !important;
            color: #F1E6D2 !important;
            background: linear-gradient(110deg,rgba(214,183,126,.14),rgba(214,183,126,.045) 72%), #111720 !important;
            box-shadow: inset 0 0 14px rgba(214,183,126,.055), 0 2px 8px rgba(0,0,0,.16) !important;
        }

        /* Flatten Streamlit's three column wrappers into one row so the
           independent info/delete controls can sit inside the title button. */
        .st-key-studio_structure_navigation [data-testid="stHorizontalBlock"]:has([class*="st-key-studio_nav_detail_"]) {
            display: grid !important;
            grid-template-columns: minmax(0, 1fr) 24px 24px !important;
            grid-template-rows: minmax(40px, auto) !important;
            align-items: center !important;
            column-gap: 4px !important;
            row-gap: 0 !important;
        }

        .st-key-studio_structure_navigation [data-testid="stHorizontalBlock"]:has([class*="st-key-studio_nav_detail_"]) [data-testid="column"] {
            display: contents !important;
            width: auto !important;
            max-width: none !important;
            min-width: 0 !important;
            flex: none !important;
        }

        .st-key-studio_structure_navigation [data-testid="stHorizontalBlock"]:has([class*="st-key-studio_nav_detail_"]) [data-testid="column"] > [data-testid="stVerticalBlock"] {
            display: contents !important;
            width: auto !important;
            min-width: 0 !important;
        }

        .st-key-studio_structure_navigation [data-testid="stHorizontalBlock"]:has([class*="st-key-studio_nav_detail_"]) [class*="st-key-studio_chapter_toggle_"],
        .st-key-studio_structure_navigation [data-testid="stHorizontalBlock"]:has([class*="st-key-studio_nav_detail_"]) [class*="st-key-studio_scene_toggle_"],
        .st-key-studio_structure_navigation [data-testid="stHorizontalBlock"]:has([class*="st-key-studio_nav_detail_"]) [class*="st-key-studio_element_select_"] {
            grid-column: 1 / 4 !important;
            grid-row: 1 !important;
            z-index: 1 !important;
            width: 100% !important;
            min-width: 0 !important;
            max-width: 100% !important;
            position: relative !important;
        }

        .st-key-studio_structure_navigation [data-testid="stHorizontalBlock"]:has([class*="st-key-studio_nav_detail_"]) [class*="st-key-studio_nav_detail_"] {
            grid-column: 2 !important;
            grid-row: 1 !important;
            z-index: 4 !important;
            width: 24px !important;
            min-width: 24px !important;
            max-width: 24px !important;
            justify-self: center !important;
            align-self: center !important;
            position: relative !important;
        }

        .st-key-studio_structure_navigation [data-testid="stHorizontalBlock"]:has([class*="st-key-studio_nav_detail_"]) [class*="st-key-studio_nav_delete_"] {
            grid-column: 3 !important;
            grid-row: 1 !important;
            z-index: 4 !important;
            width: 24px !important;
            min-width: 24px !important;
            max-width: 24px !important;
            justify-self: center !important;
            align-self: center !important;
            position: relative !important;
        }

        .st-key-studio_structure_navigation [class*="st-key-studio_chapter_toggle_"] [data-testid="stButton"] button,
        .st-key-studio_structure_navigation [class*="st-key-studio_scene_toggle_"] [data-testid="stButton"] button,
        .st-key-studio_structure_navigation [class*="st-key-studio_element_select_"] [data-testid="stButton"] button {
            box-sizing: border-box !important;
            width: 100% !important;
            min-width: 0 !important;
            min-height: 40px !important;
            padding: 8px 64px 8px 11px !important;
            border: 1px solid rgba(214,183,126,.36) !important;
            border-radius: 8px !important;
            color: #D6B77E !important;
            background: linear-gradient(110deg,rgba(214,183,126,.055),transparent 72%), #0b1017 !important;
            box-shadow: 0 2px 8px rgba(0,0,0,.16) !important;
            font: 700 10px/1.2 Arial, sans-serif !important;
            letter-spacing: .4px !important;
            text-align: left !important;
            justify-content: flex-start !important;
            white-space: nowrap !important;
            overflow: hidden !important;
            text-overflow: clip !important;
        }

        .st-key-studio_structure_navigation [class*="st-key-studio_chapter_toggle_"] [data-testid="stButton"] button:hover,
        .st-key-studio_structure_navigation [class*="st-key-studio_scene_toggle_"] [data-testid="stButton"] button:hover,
        .st-key-studio_structure_navigation [class*="st-key-studio_element_select_"] [data-testid="stButton"] button:hover {
            border-color: rgba(214,183,126,.78) !important;
            color: #F1E6D2 !important;
            background: linear-gradient(110deg,rgba(214,183,126,.14),rgba(214,183,126,.035) 72%), #10151D !important;
            box-shadow: inset 0 0 16px rgba(214,183,126,.06), 0 3px 10px rgba(0,0,0,.2) !important;
        }

        .st-key-studio_structure_navigation [class*="st-key-studio_chapter_toggle_"] [data-testid="stButton"] button[kind="primary"],
        .st-key-studio_structure_navigation [class*="st-key-studio_scene_toggle_"] [data-testid="stButton"] button[kind="primary"],
        .st-key-studio_structure_navigation [class*="st-key-studio_element_select_"] [data-testid="stButton"] button[kind="primary"] {
            border-color: rgba(214,183,126,.82) !important;
            color: #F1E6D2 !important;
            background: linear-gradient(110deg,rgba(214,183,126,.14),rgba(214,183,126,.045) 72%), #111720 !important;
        }

        /* Use the row itself as the positioning context. The title becomes
           one full-width tile and both small controls sit over its right edge. */
        .st-key-studio_structure_navigation [class*="st-key-studio_chapter_row_"],
        .st-key-studio_structure_navigation [class*="st-key-studio_scene_row_"],
        .st-key-studio_structure_navigation [class*="st-key-studio_element_row_"] {
            position: static !important;
        }

        .st-key-studio_structure_navigation [data-testid="stHorizontalBlock"]:has([class*="st-key-studio_nav_detail_"]) {
            position: relative !important;
            display: block !important;
            width: 100% !important;
            height: 42px !important;
            min-height: 42px !important;
            margin: 0 !important;
            padding: 0 !important;
        }

        .st-key-studio_structure_navigation [data-testid="stHorizontalBlock"]:has([class*="st-key-studio_nav_detail_"]) [data-testid="column"],
        .st-key-studio_structure_navigation [data-testid="stHorizontalBlock"]:has([class*="st-key-studio_nav_detail_"]) [data-testid="stVerticalBlock"] {
            position: static !important;
            display: contents !important;
            width: auto !important;
            min-width: 0 !important;
            max-width: none !important;
            flex: none !important;
        }

        .st-key-studio_structure_navigation [data-testid="stHorizontalBlock"]:has([class*="st-key-studio_nav_detail_"]) [class*="st-key-studio_chapter_toggle_"],
        .st-key-studio_structure_navigation [data-testid="stHorizontalBlock"]:has([class*="st-key-studio_nav_detail_"]) [class*="st-key-studio_scene_toggle_"],
        .st-key-studio_structure_navigation [data-testid="stHorizontalBlock"]:has([class*="st-key-studio_nav_detail_"]) [class*="st-key-studio_element_select_"] {
            position: absolute !important;
            inset: 0 !important;
            z-index: 1 !important;
            display: block !important;
            width: auto !important;
            min-width: 0 !important;
            max-width: none !important;
            height: 42px !important;
            margin: 0 !important;
            padding: 0 !important;
        }

        .st-key-studio_structure_navigation [data-testid="stHorizontalBlock"]:has([class*="st-key-studio_nav_detail_"]) [class*="st-key-studio_nav_detail_"] {
            position: absolute !important;
            top: 1px !important;
            right: 25px !important;
            z-index: 4 !important;
            display: block !important;
            width: 20px !important;
            min-width: 20px !important;
            max-width: 20px !important;
            height: 20px !important;
            margin: 0 !important;
            padding: 0 !important;
            transform: none !important;
        }

        .st-key-studio_structure_navigation [data-testid="stHorizontalBlock"]:has([class*="st-key-studio_nav_detail_"]) [class*="st-key-studio_nav_delete_"] {
            position: absolute !important;
            top: 1px !important;
            right: 1px !important;
            z-index: 4 !important;
            display: block !important;
            width: 20px !important;
            min-width: 20px !important;
            max-width: 20px !important;
            height: 20px !important;
            margin: 0 !important;
            padding: 0 !important;
            transform: none !important;
        }

        .st-key-studio_structure_navigation [class*="st-key-studio_chapter_toggle_"] [data-testid="stButton"],
        .st-key-studio_structure_navigation [class*="st-key-studio_scene_toggle_"] [data-testid="stButton"],
        .st-key-studio_structure_navigation [class*="st-key-studio_element_select_"] [data-testid="stButton"] {
            width: 100% !important;
            height: 100% !important;
            margin: 0 !important;
        }

        .st-key-studio_structure_navigation [class*="st-key-studio_chapter_toggle_"] [data-testid="stButton"] button,
        .st-key-studio_structure_navigation [class*="st-key-studio_scene_toggle_"] [data-testid="stButton"] button,
        .st-key-studio_structure_navigation [class*="st-key-studio_element_select_"] [data-testid="stButton"] button {
            width: 100% !important;
            height: 42px !important;
            min-height: 42px !important;
        }

        /* Reserve a fixed icon lane and clip the title to the remaining
           space. The title itself can then marquee without passing beneath
           the info and delete controls. */
        .st-key-studio_structure_navigation [class*="st-key-studio_chapter_toggle_"] [data-testid="stButton"] button,
        .st-key-studio_structure_navigation [class*="st-key-studio_scene_toggle_"] [data-testid="stButton"] button,
        .st-key-studio_structure_navigation [class*="st-key-studio_element_select_"] [data-testid="stButton"] button {
            position: relative !important;
            display: block !important;
            padding: 0 !important;
        }

        .st-key-studio_structure_navigation [class*="st-key-studio_chapter_toggle_"] [data-testid="stButton"] button [data-testid="stMarkdownContainer"],
        .st-key-studio_structure_navigation [class*="st-key-studio_scene_toggle_"] [data-testid="stButton"] button [data-testid="stMarkdownContainer"],
        .st-key-studio_structure_navigation [class*="st-key-studio_element_select_"] [data-testid="stButton"] button [data-testid="stMarkdownContainer"] {
            position: absolute !important;
            top: 0 !important;
            right: 64px !important;
            bottom: 0 !important;
            left: 11px !important;
            display: block !important;
            box-sizing: border-box !important;
            width: auto !important;
            min-width: 0 !important;
            max-width: none !important;
            height: auto !important;
            margin: 0 !important;
            padding: 0 !important;
            overflow: hidden !important;
            white-space: nowrap !important;
        }

        .st-key-studio_structure_navigation [class*="st-key-studio_chapter_toggle_"] [data-testid="stButton"] button [data-testid="stMarkdownContainer"] p,
        .st-key-studio_structure_navigation [class*="st-key-studio_scene_toggle_"] [data-testid="stButton"] button [data-testid="stMarkdownContainer"] p,
        .st-key-studio_structure_navigation [class*="st-key-studio_element_select_"] [data-testid="stButton"] button [data-testid="stMarkdownContainer"] p {
            position: absolute !important;
            top: 50% !important;
            left: 0 !important;
            width: max-content !important;
            max-width: none !important;
            margin: 0 !important;
            white-space: nowrap !important;
            transform: translateY(-50%) !important;
        }

        .studio-structure-flyout-title {
            margin: 0 0 4px;
            color: #D6B77E;
            font: 700 8px/1.4 Arial, sans-serif;
            letter-spacing: 1.4px;
            text-transform: uppercase;
        }

        .st-key-studio_structure_navigation [class*="st-key-studio_category_row_"] [data-testid="stButton"] button {
            min-height: 36px !important;
            padding: 8px 9px !important;
            border-color: rgba(214,183,126,.25) !important;
            color: #D6B77E !important;
            background: #111720 !important;
            font: 700 9px/1.35 Arial, sans-serif !important;
            letter-spacing: .7px !important;
            text-transform: uppercase;
        }

        .st-key-studio_structure_navigation [class*="st-key-studio_category_row_"] [data-testid="stButton"] button:hover,
        .st-key-studio_structure_navigation [class*="st-key-studio_category_row_"] [data-testid="stButton"] button[kind="primary"] {
            border-color: rgba(214,183,126,.78) !important;
            color: #F1E6D2 !important;
            background: #171C25 !important;
        }

        .studio-structure-detail {
            margin: 4px 0 6px;
            padding: 8px 9px;
            border-left: 2px solid rgba(214,183,126,.48);
            border-radius: 0 6px 6px 0;
            color: rgba(232,221,203,.82);
            background: #151b25;
            font: 11px/1.5 Georgia, serif;
            white-space: pre-wrap;
            overflow-wrap: anywhere;
        }

        /* Center scene workspace. */
        .st-key-studio_scene_toolbar {
            position: relative;
            min-width: 0;
        }

        .st-key-studio_scene_toolbar [data-testid="stHorizontalBlock"] {
            display: grid !important;
            grid-template-columns: 34px minmax(0, 1fr) 34px;
            align-items: center;
            gap: 0 !important;
        }

        .st-key-studio_scene_toolbar [data-testid="column"] {
            width: auto !important;
            min-width: 0 !important;
            flex: none !important;
            padding: 0 !important;
        }

        .st-key-studio_scene_toolbar_title {
            position: absolute !important;
            z-index: 1;
            top: 50%;
            left: 50%;
            width: calc(100% - 112px);
            box-sizing: border-box;
            transform: translate(-50%, -50%);
            pointer-events: none;
        }

        .st-key-studio_scene_toolbar_title [data-testid="stMarkdownContainer"] {
            width: 100%;
        }

        .studio-scene-title-text {
            margin-top: 3px;
        }

        .studio-scene-toolbar-title {
            min-width: 0;
            display: block;
            width: 100%;
            box-sizing: border-box;
            color: #F1E6D2;
            padding: 0 8px;
            font: 700 17px/1.3 Georgia, serif;
            text-align: center;
            overflow-wrap: anywhere;
        }

        .st-key-studio_scene_previous [data-testid="stButton"] button,
        .st-key-studio_scene_next [data-testid="stButton"] button,
        .st-key-studio_image_fullscreen_control [data-testid="stButton"] button {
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
            border-radius: 8px;
            background: transparent;
        }

        .studio-scene-illustration img {
            display: block;
            width: 100%;
            max-height: 330px;
            object-fit: cover;
        }

        .st-key-studio_scene_illustration {
            position: relative !important;
            min-width: 0 !important;
            width: 100% !important;
            box-sizing: border-box !important;
            padding: 0 !important;
            overflow: visible !important;
            border-radius: 8px !important;
            background: transparent !important;
        }

        .st-key-studio_illustration_selection_control {
            width: 100% !important;
            margin: -20px 0 0 !important;
            padding: 0 !important;
        }

        .st-key-studio_illustration_selection_control [data-testid="stButton"] button,
        .st-key-studio_illustration_selection_control [data-testid="stButton"] button:hover,
        .st-key-studio_illustration_selection_control [data-testid="stButton"] button:active {
            display: block !important;
            box-sizing: border-box !important;
            width: 100% !important;
            height: auto !important;
            min-width: 0 !important;
            min-height: 0 !important;
            max-height: min(80vh, 520px) !important;
            aspect-ratio: 1 / 1 !important;
            margin: 0 !important;
            padding: 0 !important;
            border: 0 !important;
            border-radius: 8px !important;
            outline: 0 !important;
            color: transparent !important;
            -webkit-text-fill-color: transparent !important;
            background-color: transparent !important;
            background-repeat: no-repeat !important;
            background-position: center center !important;
            background-size: cover !important;
            box-shadow: none !important;
            transform: none !important;
            cursor: pointer !important;
            overflow: hidden !important;
        }

        .st-key-studio_image_fullscreen_control {
            position: absolute !important;
            z-index: 1000 !important;
            top: 8px !important;
            right: 8px !important;
            display: grid !important;
            place-items: center !important;
            width: 34px !important;
            height: 34px !important;
            min-width: 34px !important;
            min-height: 34px !important;
            max-width: 34px !important;
            max-height: 34px !important;
            margin: 0 !important;
            padding: 0 !important;
            overflow: visible !important;
        }

        .st-key-studio_image_fullscreen_control [data-testid="stButton"] button {
            display: grid !important;
            place-items: center !important;
            width: 34px !important;
            height: 34px !important;
            min-width: 34px !important;
            min-height: 34px !important;
            padding: 0 !important;
        }

        :root:has(.st-key-studio_illustration_preview_overlay),
        :root:has(.st-key-studio_illustration_preview_overlay) body,
        :root:has(.st-key-studio_illustration_preview_overlay) [data-testid="stAppViewContainer"] {
            overflow: hidden !important;
        }

        .st-key-studio_illustration_preview_overlay {
            position: fixed !important;
            inset: 0 !important;
            z-index: 2147483647 !important;
            display: grid !important;
            place-items: center !important;
            width: 100vw !important;
            height: 100vh !important;
            max-width: none !important;
            margin: 0 !important;
            padding: 28px !important;
            box-sizing: border-box !important;
            overflow: hidden !important;
            background: #080B11 !important;
        }

        .st-key-studio_illustration_preview_image,
        .st-key-studio_illustration_preview_image > [data-testid="stVerticalBlock"],
        .st-key-studio_illustration_preview_image [data-testid="stImage"] {
            display: grid !important;
            place-items: center !important;
            width: 100% !important;
            height: 100% !important;
            min-width: 0 !important;
            min-height: 0 !important;
        }

        .st-key-studio_illustration_preview_image img {
            width: auto !important;
            height: auto !important;
            max-width: calc(100vw - 56px) !important;
            max-height: calc(100vh - 56px) !important;
            object-fit: contain !important;
            border-radius: 8px !important;
            box-sizing: border-box !important;
        }

        .st-key-studio_illustration_preview_image button,
        .st-key-studio_illustration_preview_image [role="button"] {
            display: none !important;
        }

        .st-key-studio_illustration_preview_minimize {
            position: fixed !important;
            z-index: 2147483647 !important;
            top: 30px !important;
            right: 20px !important;
            width: 48px !important;
            min-width: 48px !important;
            max-width: 48px !important;
            margin: 0 !important;
            padding: 0 !important;
        }

        .st-key-studio_illustration_preview_minimize [data-testid="stButton"] button {
            display: grid !important;
            place-items: center !important;
            box-sizing: border-box !important;
            width: 42px !important;
            height: 42px !important;
            min-width: 42px !important;
            min-height: 42px !important;
            max-width: 42px !important;
            max-height: 42px !important;
            padding: 0 !important;
        }

        .st-key-studio_scene_illustration img {
            display: block !important;
            width: 100% !important;
            height: auto !important;
            max-height: min(60vh, 480px) !important;
            object-fit: cover !important;
            border-radius: 7px !important;
            cursor: pointer !important;
        }

        .st-key-studio_scene_narrative {
            display: block !important;
            box-sizing: border-box !important;
            min-width: 0 !important;
            min-height: 0 !important;
            overflow: hidden !important;
        }

        .st-key-studio_scene_narrative > [data-testid="stVerticalBlock"] {
            position: relative !important;
            display: block !important;
            box-sizing: border-box !important;
            width: 100% !important;
            height: auto !important;
            min-height: 0 !important;
            max-height: none !important;
            overflow-x: hidden !important;
            overflow-y: auto !important;
        }

        .studio-scene-narrative {
            min-width: 0;
            box-sizing: border-box;
            padding-bottom: 24px;
            color: #D9D3C8;
            font: 13px/1.72 Georgia, serif;
            white-space: pre-wrap;
            overflow-wrap: anywhere;
        }

        .st-key-studio_scene_narrative > [data-testid="stVerticalBlock"] > [data-testid="stElementContainer"] {
            margin: 0 !important;
        }

        .st-key-studio_scene_narrative .studio-section-heading {
            display: block !important;
            box-sizing: border-box !important;
            margin: 0 !important;
            padding: 0 !important;
            line-height: 1.2 !important;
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
        }


        .studio-review-cascade {
            margin: 0;
            padding: 16px 0 0;
            width: 100%;
            box-sizing: border-box;
            border: 0;
            border-top: 1px solid rgba(214,183,126,.24);
            border-radius: 0;
            background: transparent;
        }

        .studio-review-cascade-heading {
            margin: 0 0 12px;
            text-align: left;
            color: #E5DFD3;
            font: 400 16px/1.35 Georgia, serif;
            letter-spacing: normal;
            text-transform: none;
        }

        .studio-review-cascade-path {
            display: flex;
            flex-direction: column;
            gap: 5px;
            min-width: 0;
        }

        .studio-review-cascade-node {
            position: relative;
            display: grid;
            grid-template-columns: 14px minmax(0,1fr);
            align-items: start;
            column-gap: 7px;
            row-gap: 2px;
            min-width: 0;
            padding: 5px 7px;
            border: 1px solid transparent;
            border-radius: 7px;
            color: #E4DED3;
        }

        .studio-review-cascade-node.depth-1 { margin-left: 22px; }
        .studio-review-cascade-node.depth-2 { margin-left: 44px; }
        .studio-review-cascade-node.depth-3 { margin-left: 66px; }

        /* Connect each parent icon to its immediate child. */
        .studio-review-cascade-node:not(:last-child)::after {
            content: "";
            position: absolute;
            left: 14px;
            top: 21px;
            bottom: -19px;
            width: 22px;
            border-left: 1px solid rgba(214,183,126,.62);
            border-bottom: 1px solid rgba(214,183,126,.62);
            border-bottom-left-radius: 3px;
            pointer-events: none;
            z-index: 1;
        }

        .studio-review-cascade-node:has(+ .is-target)::after {
            width: 8px;
        }

        .studio-review-cascade-icon {
            grid-row: 1 / span 2;
            color: #D6B77E;
            width: 14px;
            height: 14px;
            margin-top: 1px;
        }

        .studio-review-cascade-type {
            color: #D6B77E;
            font: 700 8px/1.45 Arial, sans-serif;
            letter-spacing: .9px;
            text-transform: uppercase;
        }

        .studio-review-cascade-title {
            grid-column: 2;
            min-width: 0;
            color: #E4DED3;
            font: 12px/1.35 Georgia, serif;
            overflow-wrap: anywhere;
        }

        .studio-review-cascade-node.is-target {
            background: rgba(25,30,50,.72);
            animation: studio-illustration-blue-pulse 1.9s ease-in-out infinite;
        }

        .studio-review-cascade-node.is-target .studio-review-cascade-type,
        .studio-review-cascade-node.is-target .studio-review-cascade-icon {
            color: #8798FF;
        }

        @keyframes studio-context-blue-pulse {
            0%, 100% {
                outline-color: #1828B0;
                box-shadow: 0 0 10px rgba(24,40,176,.42);
            }
            50% {
                outline-color: #5264E8;
                box-shadow: 0 0 12px rgba(82,100,232,.66);
            }
        }

        /* Keep the animated frame on the exact image bounds. */
        .st-key-studio_illustration_selection_control [data-testid="stButton"] button {
            position: relative !important;
        }

        .st-key-studio_illustration_selection_control [data-testid="stButton"] button[kind="primary"]::after,
        .st-key-studio_illustration_selection_control [data-testid="stButton"] button:focus-visible::after {
            content: "";
            position: absolute;
            inset: 0;
            box-sizing: border-box;
            z-index: 2;
            border: 1px solid #1828B0;
            border-radius: inherit;
            pointer-events: none;
            animation: studio-illustration-blue-pulse 1.9s ease-in-out infinite;
        }

        /* Static hover feedback; selected elements retain their existing pulse. */
        .st-key-studio_illustration_selection_control [data-testid="stButton"] button:not([kind="primary"]):not(:focus-visible)::after,
        .st-key-studio_scene_narrative [class*="st-key-studio_dialogue_card_button_"] [data-testid="stButton"] button:not([kind="primary"]):not(:focus-visible)::after {
            content: "";
            position: absolute;
            inset: 0;
            box-sizing: border-box;
            z-index: 2;
            border: 1px solid rgba(82,100,232,.72);
            border-radius: inherit;
            box-shadow: inset 0 0 6px rgba(82,100,232,.22);
            pointer-events: none;
            opacity: 0;
            transition: opacity .15s ease;
        }

        .st-key-studio_scene_narrative [class*="st-key-studio_dialogue_card_button_"] [data-testid="stButton"] button:not([kind="primary"]):not(:focus-visible)::after {
            inset: 0 0 0 -2px;
        }

        .st-key-studio_illustration_selection_control [data-testid="stButton"] button:not([kind="primary"]):not(:focus-visible):hover::after,
        .st-key-studio_scene_narrative [class*="st-key-studio_dialogue_card_button_"] [data-testid="stButton"] button:not([kind="primary"]):not(:focus-visible):hover::after {
            opacity: 1;
        }

        @keyframes studio-illustration-blue-pulse {
            0%, 100% {
                border-color: #1828B0;
                box-shadow: inset 0 0 0 1px rgba(24,40,176,.85), inset 0 0 12px rgba(24,40,176,.42), inset 0 0 24px rgba(24,40,176,.20);
            }
            50% {
                border-color: #5264E8;
                box-shadow: inset 0 0 0 1px rgba(82,100,232,.95), inset 0 0 16px rgba(82,100,232,.72), inset 0 0 32px rgba(82,100,232,.38);
            }
        }

        /* Tighten space between dialogue cards without stretching the cards themselves. */
        .st-key-studio_scene_narrative [class*="st-key-studio_dialogue_item_"] {
            position: relative !important;
            margin: 0 !important;
            padding: 0 !important;
            gap: 8px !important;
        }

        .st-key-studio_scene_narrative .st-key-studio_dialogue_item_0 {
            padding-top: 20px !important;
        }

        .st-key-studio_scene_narrative .st-key-studio_dialogue_item_0 .st-key-studio_dialogue_delete_control_0 {
            top: 30px !important;
        }

        .st-key-studio_scene_narrative > [data-testid="stVerticalBlockBorderWrapper"]:has([class*="st-key-studio_dialogue_item_"]) {
            margin: 0 !important;
        }

        /* Add 4px to Streamlit's existing card spacing without changing card size. */
        .st-key-studio_scene_narrative > [data-testid="stVerticalBlockBorderWrapper"]:has([class*="st-key-studio_dialogue_item_"]) + [data-testid="stVerticalBlockBorderWrapper"]:has([class*="st-key-studio_dialogue_item_"]) {
            margin-top: 4px !important;
        }

        .st-key-studio_scene_narrative [class*="st-key-studio_dialogue_item_"] > [data-testid="stVerticalBlock"] {
            position: relative !important;
            gap: 0 !important;
        }

        .st-key-studio_scene_narrative [class*="st-key-studio_dialogue_card_button_"] [data-testid="stButton"] button[kind="primary"],
        .st-key-studio_scene_narrative [class*="st-key-studio_dialogue_card_button_"] [data-testid="stButton"] button:focus-visible {
            outline: none !important;
        }

        .st-key-studio_scene_narrative [class*="st-key-studio_dialogue_card_button_"] [data-testid="stButton"] button[kind="primary"]::after,
        .st-key-studio_scene_narrative [class*="st-key-studio_dialogue_card_button_"] [data-testid="stButton"] button:focus-visible::after {
            content: "";
            position: absolute;
            inset: 0 0 0 -2px;
            box-sizing: border-box;
            z-index: 2;
            border: 1px solid #1828B0;
            border-radius: inherit;
            pointer-events: none;
            animation: studio-illustration-blue-pulse 1.9s ease-in-out infinite;
        }

        .st-key-studio_structure_navigation [class*="st-key-studio_element_select_"] [data-testid="stButton"] button[kind="primary"] {
            outline: 1px solid #1828B0;
            outline-offset: 0;
            animation: studio-context-blue-pulse 1.9s ease-in-out infinite;
        }

        .st-key-studio_scene_narrative [class*="st-key-studio_dialogue_card_button_"] {
            width: 100% !important;
            margin: 0 !important;
            padding: 0 !important;
        }

        .st-key-studio_scene_narrative [class*="st-key-studio_dialogue_card_button_"] > [data-testid="stVerticalBlock"],
        .st-key-studio_scene_narrative [class*="st-key-studio_dialogue_card_button_"] [data-testid="stButton"] {
            width: 100% !important;
            min-width: 0 !important;
            height: auto !important;
            min-height: 0 !important;
            margin: 0 !important;
            padding: 0 !important;
        }

        .st-key-studio_scene_narrative [class*="st-key-studio_dialogue_card_button_"] [data-testid="stElementContainer"],
        .st-key-studio_scene_narrative [class*="st-key-studio_dialogue_delete_control_"] [data-testid="stElementContainer"] {
            margin: 0 !important;
        }

        .st-key-studio_scene_narrative [class*="st-key-studio_dialogue_card_button_"] [data-testid="stButton"] button {
            position: relative !important;
            display: block !important;
            box-sizing: border-box !important;
            width: 100% !important;
            height: auto !important;
            min-height: 0 !important;
            padding: 10px 38px 10px 12px !important;
            border: 0 !important;
            border-left: 2px solid rgba(214,183,126,.5) !important;
            border-radius: 0 6px 6px 0 !important;
            background: rgba(21,27,37,.72) !important;
            color: #E4DED3 !important;
            box-shadow: none !important;
            text-align: left !important;
            white-space: normal !important;
            overflow-wrap: anywhere !important;
            transform: none !important;
            transition: background .18s ease, border-color .18s ease, outline-color .18s ease !important;
        }

        .st-key-studio_scene_narrative [class*="st-key-studio_dialogue_card_button_"] [data-testid="stButton"] button:hover {
            border-left-color: rgba(214,183,126,.82) !important;
            background: rgba(27,34,46,.92) !important;
        }

        .st-key-studio_scene_narrative [class*="st-key-studio_dialogue_card_button_"] [data-testid="stMarkdownContainer"] {
            width: 100% !important;
            text-align: left !important;
        }

        .st-key-studio_scene_narrative [class*="st-key-studio_dialogue_card_button_"] [data-testid="stMarkdownContainer"] p {
            margin: 0 0 4px !important;
            color: #E4DED3 !important;
            font: 12px/1.6 Georgia, serif !important;
            text-align: left !important;
        }

        .st-key-studio_scene_narrative [class*="st-key-studio_dialogue_card_button_"] [data-testid="stMarkdownContainer"] p:first-child {
            margin-bottom: 4px !important;
            color: #D6B77E !important;
            font: 700 8px/1.4 Arial, sans-serif !important;
            letter-spacing: 1.2px !important;
            text-transform: uppercase !important;
        }

        .st-key-studio_scene_narrative [class*="st-key-studio_dialogue_card_button_"] [data-testid="stMarkdownContainer"] p:last-child {
            margin-bottom: 0 !important;
        }

        .st-key-studio_scene_narrative [class*="st-key-studio_dialogue_delete_control_"] {
            position: absolute !important;
            top: 10px !important;
            right: 10px !important;
            z-index: 10 !important;
            width: 20px !important;
            height: 20px !important;
            margin: 0 !important;
            padding: 0 !important;
        }

        .studio-dialogue-scroll-end {
            height: 0 !important;
            min-height: 0 !important;
            margin: 0 !important;
            padding: 0 !important;
            overflow: hidden !important;
        }

        .st-key-studio_scene_narrative > [data-testid="stVerticalBlock"] > [data-testid="stElementContainer"]:has(.studio-dialogue-scroll-end) {
            display: block !important;
            box-sizing: border-box !important;
            height: 0 !important;
            min-height: 0 !important;
            margin: 0 !important;
            padding: 0 !important;
            overflow: hidden !important;
        }

        .st-key-studio_scene_narrative > [data-testid="stVerticalBlock"] > [data-testid="stElementContainer"]:has([class*="st-key-studio_dialogue_item_"]):has(+ [data-testid="stElementContainer"]:has(.studio-dialogue-scroll-end)) {
            margin-bottom: 0 !important;
        }

        .st-key-studio_scene_narrative > [data-testid="stVerticalBlock"] > [data-testid="stElementContainer"]:has([class*="st-key-studio_dialogue_item_"]):has(+ [data-testid="stElementContainer"]:has(.studio-dialogue-scroll-end)) [class*="st-key-studio_dialogue_item_"] {
            padding-bottom: 0 !important;
            gap: 0 !important;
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

        [class*="st-key-studio_scene_element_button_"] [data-testid="stButton"] button {
            display: flex !important;
            align-items: flex-start !important;
            justify-content: flex-start !important;
            width: 100% !important;
            min-height: 62px !important;
            height: 100% !important;
            padding: 8px 10px !important;
            border: 1px solid rgba(214,183,126,.22) !important;
            border-radius: 7px !important;
            color: #E9D9BD !important;
            background: #0A0F16 !important;
            text-align: left !important;
            white-space: normal !important;
            transition: background-color 120ms ease, border-color 120ms ease, transform 100ms ease !important;
        }

        [class*="st-key-studio_scene_element_button_"] [data-testid="stButton"] button[kind="primary"] {
            border-color: rgba(214,183,126,.82) !important;
            background: rgba(214,183,126,.11) !important;
        }

        [class*="st-key-studio_scene_element_button_"] [data-testid="stButton"] button:hover {
            border-color: rgba(214,183,126,.68) !important;
            background: #151B25 !important;
        }

        [class*="st-key-studio_scene_element_button_"] [data-testid="stButton"] button:active {
            transform: translate(1px, 1px) !important;
        }

        [class*="st-key-studio_scene_element_button_"] [data-testid="stMarkdownContainer"] p {
            margin: 0 !important;
            color: #E9D9BD !important;
            font: 11px/1.25 Georgia, serif !important;
            text-align: left !important;
            white-space: normal !important;
            overflow-wrap: anywhere !important;
        }

        [class*="st-key-studio_scene_element_button_"] [data-testid="stMarkdownContainer"] p:first-child {
            margin-bottom: 6px !important;
            color: #D6B77E !important;
            font: 700 7px/1.3 Arial, sans-serif !important;
            letter-spacing: 1.2px !important;
        }

        [class*="st-key-studio_scene_element_button_"] [data-testid="stMarkdownContainer"] p:not(:first-child) {
            display: -webkit-box !important;
            -webkit-box-orient: vertical !important;
            -webkit-line-clamp: 2 !important;
            overflow: hidden !important;
        }

        [class*="st-key-studio_scene_element_button_"] [data-testid="stMarkdownContainer"] strong {
            color: inherit !important;
        }

        .st-key-studio_right_panel:has(.st-key-studio_coauthor_frame) {
            display: flex !important;
            flex-direction: column !important;
            margin-top: 0 !important;
            padding: 0 !important;
            border: 0 !important;
            border-radius: 0 !important;
            background: transparent !important;
            box-shadow: none !important;
            overflow: visible !important;
        }

        .st-key-studio_right_panel:has(.st-key-studio_coauthor_frame) > [data-testid="stVerticalBlock"] {
            display: flex !important;
            flex-direction: column !important;
            align-items: stretch !important;
            flex: 1 1 auto !important;
            height: 100% !important;
            min-height: 0 !important;
            gap: 0 !important;
            margin: 0 !important;
            padding: 0 !important;
            overflow: visible !important;
        }

        .st-key-studio_right_panel:has(.st-key-studio_coauthor_frame) > [data-testid="stVerticalBlock"] > [data-testid="stElementContainer"]:has(.st-key-studio_coauthor_frame) {
            display: flex !important;
            flex: 1 1 0% !important;
            width: 100% !important;
            height: 0 !important;
            min-height: 0 !important;
            margin: 0 !important;
            padding: 0 !important;
            overflow: visible !important;
        }

        .st-key-studio_right_panel:has(.st-key-studio_coauthor_frame) > [data-testid="stVerticalBlock"] > [data-testid="stElementContainer"]:not(:has(.st-key-studio_coauthor_frame)) {
            display: none !important;
        }

        .st-key-studio_coauthor_frame {
            position: relative !important;
            display: flex !important;
            flex: 1 1 auto !important;
            flex-direction: column !important;
            width: 100% !important;
            height: 100% !important;
            min-height: 0 !important;
            max-height: 100% !important;
            overflow: hidden !important;
        }

        .st-key-studio_coauthor_frame > [data-testid="stVerticalBlock"] {
            height: 100% !important;
            min-height: 0 !important;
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

        /* Story Elements open in their own dialog, independent of Co-Author. */
        .st-key-studio_story_elements_dialog details {
            border: 1px solid rgba(214,183,126,.12) !important;
            border-radius: 7px !important;
            background: #0A0F16 !important;
        }

        .st-key-studio_story_elements_dialog details summary {
            padding: 9px 10px !important;
            color: #E8DDCB !important;
            font: 11px Georgia, serif !important;
        }

        .st-key-studio_story_elements_dialog details [data-testid="stExpanderDetails"] {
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

        @media (max-width: 1280px) {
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
                height: auto !important;
                min-height: 0 !important;
                max-height: none !important;
                transform: none !important;
                overflow: visible !important;
            }
            .st-key-studio_story_structure {
                padding: 13px !important;
            }
            .st-key-studio_scene_workspace {
                padding: 13px !important;
            }
            .st-key-studio_right_panel:has(.st-key-studio_coauthor_frame) {
                min-height: 570px !important;
            }
            .st-key-studio_right_panel:has(.st-key-studio_coauthor_frame) > [data-testid="stVerticalBlock"] {
                height: auto !important;
                min-height: 570px !important;
                flex: 0 0 auto !important;
            }
            .st-key-studio_right_panel:has(.st-key-studio_coauthor_frame) > [data-testid="stVerticalBlock"] > [data-testid="stElementContainer"]:has(.st-key-studio_coauthor_frame) {
                height: auto !important;
                min-height: 570px !important;
                flex: 0 0 auto !important;
            }
            .st-key-studio_coauthor_frame {
                height: 570px !important;
                min-height: 570px !important;
                max-height: none !important;
                flex: 0 0 auto !important;
            }
            [class*="st-key-studio_chapter_flyout_"],
            [class*="st-key-studio_scene_flyout_"],
            [class*="st-key-studio_element_flyout_"] {
                position: relative !important;
                display: none !important;
                inset: auto !important;
                width: 100% !important;
                max-width: none !important;
                max-height: min(46vh, 360px) !important;
                margin: 6px 0 0 !important;
                overflow-x: hidden !important;
                overflow-y: auto !important;
                border-color: rgba(184,154,98,.32) !important;
                border-left: 2px solid rgba(214,183,126,.62) !important;
                border-radius: 7px !important;
                box-shadow: inset 0 0 18px rgba(214,183,126,.025) !important;
            }
            [class*="st-key-studio_chapter_node_"]:hover [class*="st-key-studio_chapter_flyout_"],
            [class*="st-key-studio_scene_node_"]:hover [class*="st-key-studio_scene_flyout_"],
            [class*="st-key-studio_category_node_"]:hover [class*="st-key-studio_element_flyout_"],
            [class*="st-key-studio_chapter_node_"]:focus-within [class*="st-key-studio_chapter_flyout_"],
            [class*="st-key-studio_scene_node_"]:focus-within [class*="st-key-studio_scene_flyout_"],
            [class*="st-key-studio_category_node_"]:focus-within [class*="st-key-studio_element_flyout_"] {
                display: block !important;
            }
        }

        @media (max-width: 760px) {
            .st-key-studio_structure_navigation [data-testid="stHorizontalBlock"] {
                grid-template-columns: minmax(0, 1fr) 22px 22px !important;
                gap: 5px !important;
            }
            .st-key-studio_structure_navigation [data-testid="stButton"] button:not(.fable-button--icon-info):not(.fable-button--icon-delete) {
                min-height: 40px !important;
                padding: 8px !important;
                font-size: 11px !important;
            }
            [class*="st-key-studio_chapter_flyout_"],
            [class*="st-key-studio_scene_flyout_"],
            [class*="st-key-studio_element_flyout_"] {
                max-height: min(40vh, 300px) !important;
                padding: 8px !important;
            }
            .studio-project-status {
                position: static;
                top: auto;
                right: auto;
                transform: none;
            }
            .st-key-studio_project_header {
                padding: 14px 18px 18px;
            }
            .studio-project-header-content {
                align-items: flex-start;
                flex-direction: column;
                gap: 10px;
            }
            .studio-project-title {
                font-size: 24px;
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
            .st-key-studio_story_structure {
                height: auto !important;
                min-height: 0 !important;
                overflow: visible !important;
            }
            .st-key-studio_right_panel:has(.st-key-studio_coauthor_frame) {
                height: auto !important;
                min-height: 570px !important;
            }
            .st-key-studio_coauthor_frame {
                height: 100% !important;
                min-height: 0 !important;
                max-height: 100% !important;
                flex: 1 1 auto !important;
            }
            .studio-scene-main {
                grid-template-columns: 1fr;
            }
            .studio-scene-toolbar-title {
                font-size: 15px;
            }
        }

        @media (hover: none) {
            [class*="st-key-studio_chapter_flyout_"],
            [class*="st-key-studio_scene_flyout_"],
            [class*="st-key-studio_element_flyout_"] {
                position: relative !important;
                display: none !important;
                inset: auto !important;
                width: 100% !important;
                max-width: none !important;
                max-height: min(42vh, 320px) !important;
                margin: 6px 0 0 !important;
                overflow-x: hidden !important;
                overflow-y: auto !important;
                border-left: 2px solid rgba(214,183,126,.62) !important;
                box-shadow: inset 0 0 18px rgba(214,183,126,.025) !important;
            }
            [class*="st-key-studio_chapter_node_"] [data-testid="stElementContainer"]:has([class*="st-key-studio_chapter_flyout_"]),
            [class*="st-key-studio_scene_node_"] [data-testid="stElementContainer"]:has([class*="st-key-studio_scene_flyout_"]),
            [class*="st-key-studio_category_node_"] [data-testid="stElementContainer"]:has([class*="st-key-studio_element_flyout_"]) {
                display: none !important;
            }
            [class*="st-key-studio_chapter_node_"][class*="_expanded"] [data-testid="stElementContainer"]:has([class*="st-key-studio_chapter_flyout_"]),
            [class*="st-key-studio_scene_node_"][class*="_expanded"] [data-testid="stElementContainer"]:has([class*="st-key-studio_scene_flyout_"]),
            [class*="st-key-studio_category_node_"][class*="_expanded"] [data-testid="stElementContainer"]:has([class*="st-key-studio_element_flyout_"]) {
                display: block !important;
            }
            [class*="st-key-studio_chapter_node_"][class*="_expanded"] [class*="st-key-studio_chapter_flyout_"],
            [class*="st-key-studio_scene_node_"][class*="_expanded"] [class*="st-key-studio_scene_flyout_"],
            [class*="st-key-studio_category_node_"][class*="_expanded"] [class*="st-key-studio_element_flyout_"] {
                display: block !important;
            }
        }
        </style>
        """
    studio_styles = studio_styles.replace(
        "</style>",
        gold_frame_corner_css(
            (".st-key-studio_project_header",),
            inner_radius=12,
        )
        + gold_frame_corner_css(
            (
                ".st-key-studio_story_structure",
                ".st-key-studio_scene_workspace",
                ".st-key-studio_right_panel",
            ),
            inner_radius=11,
        )
        + """
        .st-key-studio_right_panel:has(.st-key-studio_coauthor_frame)::before,
        .st-key-studio_right_panel:has(.st-key-studio_coauthor_frame)::after {
            content: none !important;
            display: none !important;
            background: none !important;
        }

        /* Windowed Studio uses content-sized panels and the page scrolls.
           Fullscreen keeps the viewport-filling workbench above. */
        @media (min-width: 1281px) {
            :root:not(:fullscreen) .st-key-studio_workbench [data-testid="stHorizontalBlock"]:has(.st-key-studio_story_structure) {
                align-items: flex-start !important;
            }

            :root:not(:fullscreen) .st-key-studio_workbench [data-testid="stHorizontalBlock"]:has(.st-key-studio_story_structure) > [data-testid="column"] {
                height: auto !important;
                min-height: 0 !important;
            }

            :root:not(:fullscreen) .st-key-studio_story_structure,
            :root:not(:fullscreen) .st-key-studio_scene_workspace,
            :root:not(:fullscreen) .st-key-studio_right_panel {
                height: auto !important;
                min-height: 0 !important;
                max-height: none !important;
                flex: 0 0 auto !important;
                align-self: stretch !important;
            }

            :root:not(:fullscreen) .st-key-studio_story_structure > [data-testid="stVerticalBlock"] {
                height: 100% !important;
                min-height: 0 !important;
                flex: 1 1 auto !important;
            }

            :root:not(:fullscreen) .st-key-studio_right_panel:has(.st-key-studio_coauthor_frame) > [data-testid="stVerticalBlock"] {
                height: 100% !important;
                min-height: 0 !important;
                flex: 1 1 auto !important;
            }

            :root:not(:fullscreen) .st-key-studio_right_panel:has(.st-key-studio_coauthor_frame) > [data-testid="stVerticalBlock"] > [data-testid="stElementContainer"]:has(.st-key-studio_coauthor_frame) {
                display: flex !important;
                height: 100% !important;
                min-height: 0 !important;
                flex: 1 1 auto !important;
            }

            :root:not(:fullscreen) .st-key-studio_coauthor_frame {
                display: flex !important;
                height: 100% !important;
                min-height: 0 !important;
                max-height: 100% !important;
                flex: 1 1 auto !important;
                overflow: hidden !important;
            }

            :root:not(:fullscreen) .st-key-studio_coauthor_frame > [data-testid="stVerticalBlock"] {
                height: 100% !important;
                min-height: 0 !important;
                max-height: 100% !important;
                flex: 1 1 auto !important;
            }

            :root:not(:fullscreen) .st-key-studio_coauthor_frame > [data-testid="stVerticalBlock"] > [data-testid="stElementContainer"]:has([class*="st-key-fable-coauthor-workspace-studio-"]) {
                display: flex !important;
                height: 0 !important;
                min-height: 0 !important;
                flex: 1 1 auto !important;
                margin-top: 16px !important;
                overflow: hidden !important;
            }

            :root:not(:fullscreen) .st-key-studio_coauthor_frame [class*="st-key-fable-coauthor-workspace-studio-"] {
                box-sizing: border-box !important;
                height: 100% !important;
                min-height: 0 !important;
                max-height: 100% !important;
            }

            :root:not(:fullscreen) .st-key-studio_coauthor_frame [class*="st-key-fable-coauthor-workspace-studio-"][data-testid="stVerticalBlock"] {
                grid-template-rows: 22px minmax(0, 2fr) 21px 22px minmax(70px, 1fr) !important;
                grid-auto-rows: 0 !important;
            }
        }


        /* Inline accordion navigation: independent scroll regions. */
        .st-key-studio_story_structure > [data-testid="stVerticalBlock"] {
            display: flex !important; flex-direction: column !important;
            min-height: 0 !important; overflow: hidden !important;
        }
        .st-key-studio_story_structure :is([data-testid="stVerticalBlock"], [data-testid="stVerticalBlockBorderWrapper"]):has(> .st-key-studio_structure_navigation, > :has(.st-key-studio_structure_navigation)):not(:has(.studio-panel-heading)) {
            min-height: 0 !important;
        }
        .st-key-studio_story_structure > [data-testid="stVerticalBlock"] > :is(.st-key-studio_structure_navigation, :has(.st-key-studio_structure_navigation)) {
            flex: 3 1 0% !important; min-height: 0 !important; overflow: hidden !important;
            display: flex !important; flex-direction: column !important;
        }
        .st-key-studio_story_structure .st-key-studio_structure_navigation {
            flex: 1 1 0% !important; height: 100% !important; min-height: 0 !important;
            overflow-y: auto !important; overflow-x: hidden !important;
            scrollbar-width: thin; scrollbar-color: rgba(214,183,126,.42) transparent;
        }
        .st-key-studio_story_structure > [data-testid="stVerticalBlock"] > :is(.st-key-studio_structure_review, :has(.st-key-studio_structure_review)) {
            flex: 2 1 0% !important; min-height: 0 !important; margin-top: 0 !important;
            overflow: auto !important;
        }
        .st-key-studio_structure_navigation :is([class*="st-key-studio_tree_chapter_"], [class*="st-key-studio_tree_scene_"], [class*="st-key-studio_tree_category_"]) {
            padding-left: 8px !important; border-left: 1px solid rgba(214,183,126,.28);
            margin-left: 3px !important; min-width: 0 !important; width: auto !important;
        }
        .st-key-studio_structure_navigation :is([class*="st-key-studio_chapter_toggle_"], [class*="st-key-studio_scene_toggle_"], [class*="st-key-studio_element_select_"]) [data-testid="stButton"] button {
            height: auto !important; min-height: 32px !important; padding: 6px 48px 6px 7px !important;
            white-space: normal !important; font: 12px/1.3 Georgia, serif !important;
        }
        .st-key-studio_structure_navigation :is([class*="st-key-studio_chapter_toggle_"], [class*="st-key-studio_scene_toggle_"], [class*="st-key-studio_element_select_"]) button [data-testid="stMarkdownContainer"],
        .st-key-studio_structure_navigation :is([class*="st-key-studio_chapter_toggle_"], [class*="st-key-studio_scene_toggle_"], [class*="st-key-studio_element_select_"]) button [data-testid="stMarkdownContainer"] p {
            position: static !important; transform: none !important; width: 100% !important;
            white-space: normal !important; overflow-wrap: anywhere !important; animation: none !important;
        }
        .st-key-studio_structure_navigation .studio-structure-flyout-title { display: none !important; }

        """
        + "\n</style>",
        1,
    )
    st.html(studio_styles)


def _restore_previous_studio_scroll_lock():
    """Remove inline viewport styles left by the earlier scroll-lock attempt."""
    script = r"""
      <script>
        (() => {
          let doc;
          try { doc = window.parent.document; }
          catch (error) { doc = document; }
          const appWindow = doc.defaultView || window;
          const state = appWindow.__fableStudioViewportLock;
          if (!state) return;
          state.observer?.disconnect();
          if (state.resizeHandler) {
            appWindow.removeEventListener('resize', state.resizeHandler);
          }
          state.restore?.();
          delete appWindow.__fableStudioViewportLock;
          [doc.scrollingElement, doc.body, doc.querySelector('[data-testid="stMain"]')]
            .filter(Boolean)
            .forEach((element) => { element.scrollTop = 0; });
          appWindow.scrollTo(0, 0);
        })();
      </script>
    """
    try:
        st.html(script, unsafe_allow_javascript=True)
    except TypeError as error:
        if "unsafe_allow_javascript" not in str(error):
            raise
        components.html(script, width=1, height=0, scrolling=False)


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
            project, _ = project_creation_service.complete_project_from_blueprint(
                project=project,
                blueprint=blueprint,
                story_id=str(uuid4()),
                world_id=str(uuid4()),
                model=DEFAULT_MODEL,
                user_id=user_id,
            )

    revision = story_repository.get_edit_revision(project.story_id)
    story = story_repository.get_by_id(project.story_id)
    if story is None or revision is None:
        raise ValueError("The story linked to this project could not be loaded.")

    return project, story, revision


def _studio_header_title(project, story, services, project_id, user_id):
    def usable_title(value):
        title = " ".join(str(value or "").split())
        if title.casefold() in {"untitled", "untitled story"}:
            return ""
        return title

    title = usable_title(getattr(project, "title", None))
    if title:
        return title

    title = usable_title(getattr(story, "title", None))
    if title:
        return title

    try:
        blueprint = services["blueprint_service"].get_blueprint(
            project_id=project_id,
            user_id=user_id,
        )
        title_section = getattr(blueprint, "title", None)
        return usable_title(getattr(title_section, "value", None)) or "Untitled Story"
    except Exception:
        logging.exception("Could not load the Blueprint title for the Studio header")
        return "Untitled Story"


def _select_studio_scene(chapter_id, scene_id):
    st.session_state["studio_chapter_id"] = str(chapter_id)
    st.session_state["studio_scene_id"] = str(scene_id)
    st.session_state["studio_structure_open_chapter"] = str(chapter_id)
    if st.session_state.get("studio_structure_open_scene") == str(scene_id):
        st.session_state.pop("studio_structure_open_scene", None)
        st.session_state.pop("studio_structure_open_category", None)
    else:
        st.session_state["studio_structure_open_scene"] = str(scene_id)
        st.session_state.pop("studio_structure_open_category", None)
    st.session_state.pop("studio_selected_scene_element", None)
    st.session_state.pop("studio_coauthor_current_output", None)


def _select_studio_chapter(chapter_id, first_scene_id=None):
    st.session_state["studio_chapter_id"] = str(chapter_id)
    if first_scene_id is None:
        st.session_state.pop("studio_scene_id", None)
    else:
        st.session_state["studio_scene_id"] = str(first_scene_id)
    if st.session_state.get("studio_structure_open_chapter") == str(chapter_id):
        st.session_state.pop("studio_structure_open_chapter", None)
        st.session_state.pop("studio_structure_open_scene", None)
        st.session_state.pop("studio_structure_open_category", None)
    else:
        st.session_state["studio_structure_open_chapter"] = str(chapter_id)
        st.session_state.pop("studio_structure_open_scene", None)
        st.session_state.pop("studio_structure_open_category", None)
    st.session_state.pop("studio_selected_scene_element", None)
    st.session_state.pop("studio_coauthor_current_output", None)


def _select_studio_scene_element(chapter_id, scene_id, element_key, element_id):
    st.session_state["studio_chapter_id"] = str(chapter_id)
    st.session_state["studio_scene_id"] = str(scene_id)
    st.session_state["studio_structure_open_chapter"] = str(chapter_id)
    st.session_state["studio_structure_open_scene"] = str(scene_id)
    st.session_state["studio_structure_open_category"] = _structure_token(scene_id, element_key)
    st.session_state["studio_selected_scene_element"] = {
        "kind": "story_element",
        "scene_id": str(scene_id),
        "key": str(element_key),
        "element_id": str(element_id),
    }
    st.session_state.pop("studio_coauthor_current_output", None)


def _select_studio_scene_context(chapter_id, scene_id, context_kind, element_id):
    st.session_state["studio_chapter_id"] = str(chapter_id)
    st.session_state["studio_scene_id"] = str(scene_id)
    st.session_state["studio_structure_open_chapter"] = str(chapter_id)
    st.session_state["studio_structure_open_scene"] = str(scene_id)
    st.session_state["studio_selected_scene_element"] = {
        "kind": str(context_kind),
        "scene_id": str(scene_id),
        "key": str(context_kind),
        "element_id": str(element_id),
    }
    st.session_state.pop("studio_coauthor_current_output", None)


def _toggle_structure_detail(detail_key):
    if st.session_state.get("studio_structure_detail") == detail_key:
        st.session_state.pop("studio_structure_detail", None)
    else:
        st.session_state["studio_structure_detail"] = detail_key


def _toggle_structure_category(category_token):
    if st.session_state.get("studio_structure_open_category") == category_token:
        st.session_state.pop("studio_structure_open_category", None)
    else:
        st.session_state["studio_structure_open_category"] = category_token


def _request_structure_action(action):
    st.session_state["studio_structure_pending_action"] = {
        **action,
        "revision": st.session_state.get("studio_edit_revision"),
    }


def _id_match(items, item_id):
    return next((item for item in (items or []) if str(item.id) == str(item_id)), None)


def _structure_token(*parts):
    raw = "|".join(str(part) for part in parts)
    return hashlib.sha1(raw.encode("utf-8")).hexdigest()[:10]


def _scene_element_items(story, scene):
    categories = {
        "characters": {"label": "CHARACTERS", "add_label": "ADD CHARACTER", "items": []},
        "location": {"label": "LOCATION", "add_label": "ADD LOCATION", "items": []},
        "artifacts": {"label": "ARTIFACTS", "add_label": "ADD ARTIFACT", "items": []},
        "relationships": {"label": "RELATIONSHIPS", "add_label": "ADD RELATIONSHIP", "items": []},
    }
    if scene is None:
        return categories

    for character_id in scene.character_ids or []:
        character = _id_match(story.characters, character_id)
        if character is not None:
            categories["characters"]["items"].append(
                {
                    "id": character.id,
                    "title": character.name or "Unnamed character",
                    "detail": f"{character.role or 'Character'}\n{character.description or 'No description provided.'}",
                }
            )

    location = _id_match(story.locations, scene.location_id) if scene.location_id is not None else None
    if location is not None:
        categories["location"]["items"].append(
            {"id": location.id, "title": location.name or "Unnamed location", "detail": location.description or "No description provided."}
        )

    for artifact_id in scene.artifact_ids or []:
        artifact = _id_match(story.artifacts, artifact_id)
        if artifact is not None:
            categories["artifacts"]["items"].append(
                {"id": artifact.id, "title": artifact.name or "Unnamed artifact", "detail": artifact.description or "No description provided."}
            )

    scene_character_ids = {str(item) for item in (scene.character_ids or [])}
    explicit_relationship_ids = {str(item) for item in (scene.relationship_ids or [])}
    for relationship in story.relationships or []:
        assigned = str(relationship.id) in explicit_relationship_ids
        connected_to_scene_character = (
            str(relationship.character_id) in scene_character_ids
            or str(relationship.related_character_id) in scene_character_ids
        )
        if not (assigned or connected_to_scene_character):
            continue
        first = _id_match(story.characters, relationship.character_id)
        second = _id_match(story.characters, relationship.related_character_id)
        first_name = first.name if first is not None else "Unknown character"
        second_name = second.name if second is not None else "Unknown character"
        categories["relationships"]["items"].append(
            {
                "id": relationship.id,
                "title": f"{first_name} ↔ {relationship.relationship_type} ↔ {second_name}",
                "detail": relationship.description or "No description provided.",
            }
        )
    return categories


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


def _studio_scene_title(scene, scene_number):
    """Keep generated scene title numbers consistent with chapter order."""
    title = str(scene.title or "Untitled Scene").strip()
    return re.sub(
        r"^Scene\s+\d+(?=\s*[:.\-–—]|\s*$)",
        f"Scene {scene_number}",
        title,
        count=1,
        flags=re.IGNORECASE,
    )


def _studio_review_cascade_markup(story, selected_scene, selected_chapter=None):
    selected = st.session_state.get("studio_selected_scene_element") or {}
    chapter = selected_chapter
    scene_index = None
    if selected_scene is not None:
        for candidate_chapter in story.chapters or []:
            for index, candidate_scene in enumerate(candidate_chapter.scenes or []):
                if str(candidate_scene.id) == str(selected_scene.id):
                    chapter = candidate_chapter
                    scene_index = index
                    break
            if scene_index is not None:
                break

    path_nodes = []
    if chapter is not None:
        chapter_number = getattr(chapter, "number", 1)
        chapter_title = str(chapter.title or "Untitled Chapter").strip()
        if chapter_title.lower() == "prologue":
            path_nodes.append(("CHAPTER", "PROLOGUE"))
        else:
            path_nodes.append((f"CHAPTER {chapter_number:02d}", chapter_title))

    if selected_scene is not None and scene_index is not None:
        scene_title = _studio_scene_title(selected_scene, scene_index + 1)
        path_nodes.append((f"SCENE {scene_index + 1:02d}", scene_title))

        if selected.get("scene_id") == str(selected_scene.id):
            context_kind = selected.get("kind", "story_element")
            element_id = str(selected.get("element_id", ""))

            if context_kind == "story_element":
                category = _scene_element_items(story, selected_scene).get(selected.get("key"))
                item = next((candidate for candidate in (category or {}).get("items", [])
                             if str(candidate.get("id")) == element_id), None)
                if category is not None and item is not None:
                    path_nodes.extend((("ELEMENTS", category["label"]), ("TARGET", item["title"])))
            elif context_kind == "dialogue":
                line = _id_match(selected_scene.dialogue, element_id)
                if line is not None:
                    character = story.get_character(line.speaker_character_id)
                    speaker = character.name if character is not None else "Unknown speaker"
                    excerpt = " ".join(str(line.text or "").split())
                    if len(excerpt) > 96:
                        excerpt = excerpt[:93].rstrip() + "…"
                    path_nodes.append(("DIALOGUE", f"{speaker} · {excerpt}"))
            elif context_kind == "illustration":
                illustration_id = getattr(selected_scene, "illustration_id", None)
                if illustration_id is not None and str(illustration_id) == element_id:
                    if story.get_illustration(illustration_id) is not None:
                        path_nodes.append(("ILLUSTRATION", "Scene illustration"))

    rendered_nodes = []
    target_index = len(path_nodes) - 1 if path_nodes and path_nodes[-1][0] in {"TARGET", "DIALOGUE", "ILLUSTRATION"} else -1
    for depth, (node_type, node_title) in enumerate(path_nodes):
        target_class = " is-target" if depth == target_index else ""
        icon_paths = {
            "CHAPTER": '<path d="M2 3h4a3 3 0 0 1 3 3v9a3 3 0 0 0-3-3H2zM16 3h-4a3 3 0 0 0-3 3v9a3 3 0 0 1 3-3h4z"/>',
            "SCENE": '<path d="m2 6 7-4 7 4-7 4zM2 9l7 4 7-4M2 12l7 4 7-4"/>',
            "ILLUSTRATION": '<rect x="2" y="2" width="14" height="14" rx="2"/><circle cx="6" cy="6" r="1.5"/><path d="m3 14 5-5 3 3 2-2 3 4"/>',
            "DIALOGUE": '<path d="M3 3h12v10H8l-4 3v-3H3zM6 7h6M6 10h4"/>',
        }
        category_icons = {
            "CHARACTERS": '<circle cx="6.5" cy="5" r="2.3"/><path d="M2 15v-2a4.5 4.5 0 0 1 9 0v2M12 3a2.3 2.3 0 0 1 0 4.6M13 10a4 4 0 0 1 3 4v1"/>',
            "LOCATION": '<path d="M15 7c0 4-6 9-6 9S3 11 3 7a6 6 0 0 1 12 0z"/><circle cx="9" cy="7" r="2"/>',
            "ARTIFACTS": '<path d="m4 3-3 5 8 8 8-8-3-5zM1 8h16M7 3 5 8l4 8 4-8-2-5"/>',
            "RELATIONSHIPS": '<circle cx="9" cy="3.5" r="2.2"/><circle cx="3.5" cy="14" r="2.2"/><circle cx="14.5" cy="14" r="2.2"/><path d="m8 5.5-3.5 6.5m5.5-6.5 3.5 6.5M6 14h6"/>',
        }
        if node_type == "ELEMENTS":
            icon_path = category_icons.get(
                str(node_title).strip().upper(),
                '<rect x="2" y="2" width="5" height="5" rx="1"/><rect x="11" y="2" width="5" height="5" rx="1"/><rect x="2" y="11" width="5" height="5" rx="1"/><rect x="11" y="11" width="5" height="5" rx="1"/>',
            )
        else:
            icon_path = icon_paths.get(node_type.split()[0], '<circle cx="9" cy="9" r="6"/><circle cx="9" cy="9" r="2"/>')
        rendered_nodes.append(
            '<div class="studio-review-cascade-node depth-{}{}">'
            '<svg class="studio-review-cascade-icon" viewBox="0 0 18 18" fill="none" stroke="currentColor" stroke-width="1.2" aria-hidden="true">{}</svg>' 
            '<span class="studio-review-cascade-type">{}</span>'
            '<span class="studio-review-cascade-title">{}</span>'
            "</div>".format(
                depth,
                target_class,
                icon_path,
                _safe_text(node_type),
                _safe_text(node_title),
            )
        )

    return (
        '<details class="studio-review-cascade studio-review-drawer" open aria-label="AI Co-Author review path">'
        '<summary class="studio-review-cascade-heading">'
        '<span class="studio-review-drawer-title"><span class="studio-panel-kicker fable-section-label" style="display:block">REVIEW PATH</span><span class="studio-panel-description" style="display:block">You&#39;re currently working on:</span></span>'
        '<span class="studio-review-drawer-chevron" aria-hidden="true"><svg width="14" height="14" viewBox="0 0 16 16" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round" style="vertical-align:middle;display:inline-block" aria-hidden="true"><path d="M4 6l4 4 4-4"/></svg></span>'
        '<span class="studio-review-drawer-handle" aria-label="Show review path"><svg width="14" height="14" viewBox="0 0 16 16" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round" style="vertical-align:middle;display:inline-block" aria-hidden="true"><path d="M4 10l4-4 4 4"/></svg></span>'
        '</summary>'
        '<div class="studio-review-cascade-path">'
        + ("".join(rendered_nodes) or '<div class="studio-review-cascade-title">Select a chapter to begin.</div>')
        + "</div></details>"
    )


def _render_story_structure(story, selected_chapter, selected_scene):
    navigation = StoryNavigation(
        callbacks={"chapter": _select_studio_chapter, "scene": _select_studio_scene,
                   "element": _select_studio_scene_element, "category": _toggle_structure_category,
                   "detail": _toggle_structure_detail, "action": _request_structure_action},
        scene_title=_studio_scene_title, scene_items=_scene_element_items, token=_structure_token,
    )
    chapter_count = len(story.chapters or [])
    chapter_label = "CHAPTER" if chapter_count == 1 else "CHAPTERS"

    with st.container(key="studio_story_structure"):
        st.markdown(f'<div class="studio-panel-heading"><div><div class="studio-panel-kicker fable-section-label">STORY STRUCTURE</div><div class="studio-panel-description">Explore and manage your story.</div></div><div class="studio-panel-status fable-section-label">{chapter_count} {chapter_label}</div></div>', unsafe_allow_html=True)
        with st.container(key="story_nav_layout"):
            navigation.render(story, selected_chapter, selected_scene)
            with st.container(key="story_nav_review"):
                review = _studio_review_cascade_markup(story, selected_scene, selected_chapter)
                if review:
                    st.markdown(review, unsafe_allow_html=True)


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

    with st.container(key="studio_scene_toolbar"):
        chapter_label = (
            f"CHAPTER {getattr(chapter, 'number', 1):02d}"
            if chapter is not None
            else "CHAPTER"
        )
        scene_number = next(
            (index for index, item in enumerate(chapter.scenes or [], start=1) if str(item.id) == str(scene.id)),
            1,
        ) if chapter is not None and scene is not None else 1
        scene_label = _studio_scene_title(scene, scene_number) if scene is not None else "No scene selected"
        scene_label = re.sub(r"^Scene\s+\d+\s*[:.\-–—]\s*", "", scene_label, flags=re.IGNORECASE).strip() or "Untitled Scene"
        with st.container(key="studio_scene_toolbar_title"):
            scene_token = _structure_token(chapter.id, scene.id) if chapter and scene else ""
            st.markdown(
                f'<div class="studio-scene-toolbar-title" data-scene-toolbar="{scene_token}" data-transition-scene="{scene_token}">'
                f'<div class="fable-section-label">{chapter_label} · SCENE {scene_number:02d}</div>'
                f'<div class="studio-scene-title-text">{_safe_text(scene_label)}</div></div>',
                unsafe_allow_html=True,
            )

        previous_column, _, next_column = st.columns([1, 8, 1])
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
                "inactive_when": ".st-key-studio_scene_previous [data-testid='stButton'] button:disabled",
                "inactive_style_selector": ".st-key-studio_scene_previous [data-testid='stButton'] button:disabled",
            },
            {
                "selector": ".st-key-studio_scene_next [data-testid='stButton'] button",
                "variant": BUTTON_GOLD,
                "moving_light": False,
                "inactive_when": ".st-key-studio_scene_next [data-testid='stButton'] button:disabled",
                "inactive_style_selector": ".st-key-studio_scene_next [data-testid='stButton'] button:disabled",
            },
            {
                "selector": ".st-key-studio_image_fullscreen_control [data-testid='stButton'] button",
                "variant": BUTTON_GOLD,
                "moving_light": False,
            },
            {
                "selector": ".st-key-studio_illustration_preview_minimize [data-testid='stButton'] button",
                "variant": BUTTON_GOLD,
                "icon": True,
                "moving_light": False,
            },
        ],
        helper_key="studio_navigation_button_system",
    )


def _scene_element_data(story, scene):
    categories = _scene_element_items(story, scene)
    result = {}
    for key, category in categories.items():
        items = category["items"]
        result[key] = {
            "label": category["label"],
            "value": ", ".join(item["title"] for item in items) or "None assigned",
            "detail": "\n".join(item["detail"] for item in items) or "None assigned.",
        }
    return result


def _render_studio_illustration_preview(image_bytes):
    with st.container(key="studio_illustration_preview_overlay"):
        with st.container(key="studio_illustration_preview_image"):
            st.image(image_bytes, use_container_width=True)
        with st.container(key="studio_illustration_preview_minimize"):
            if st.button("−", key="studio_minimize_illustration_preview"):
                st.session_state["studio_illustration_preview_open"] = False
                st.rerun()


def _render_studio_scene_transition():
    """Animate only fully rendered scene changes, keeping Streamlit's row intact."""
    script = r"""
    <script>
    (() => {
      const win = window.parent;
      const doc = win.document;
      const controllerKey = '__fableStudioSceneFadeV8Lifecycle';
      const previous = win[controllerKey];
      if (previous?.frame === window.frameElement && previous.frame?.isConnected) {
        previous.scan();
        return;
      }
      // A new component iframe after leaving Studio needs a fresh controller.
      previous?.dispose();
      const ownerFrame = window.frameElement;

      const workspaceSelector = '.st-key-studio_scene_workspace';
      const reducedMotion = win.matchMedia('(prefers-reduced-motion: reduce)');
      const fadeOut = 440;
      const fadeIn = 440;
      const easing = 'ease-in-out';
      const paintProperties = [
        'display', 'box-sizing', 'width', 'height', 'min-width', 'min-height',
        'max-width', 'max-height', 'position', 'inset', 'z-index', 'overflow',
        'top', 'right', 'bottom', 'left', 'aspect-ratio', 'visibility',
        'margin-top', 'margin-right', 'margin-bottom', 'margin-left',
        'padding-top', 'padding-right', 'padding-bottom', 'padding-left',
        'border-top-width', 'border-top-style', 'border-top-color',
        'border-right-width', 'border-right-style', 'border-right-color',
        'border-bottom-width', 'border-bottom-style', 'border-bottom-color',
        'border-left-width', 'border-left-style', 'border-left-color',
        'border-radius', 'box-shadow', 'outline-width', 'outline-style', 'outline-color',
        'background', 'background-size', 'background-position', 'background-repeat',
        'color', 'font', 'line-height', 'letter-spacing', 'text-align',
        'white-space', 'overflow-wrap', 'text-transform', 'opacity', 'visibility',
        'flex', 'flex-grow', 'flex-shrink', 'flex-basis', 'flex-direction', 'flex-wrap', 'row-gap', 'column-gap', 'justify-content',
        'align-items', 'align-self', 'grid-template-columns', 'grid-template-rows',
        'object-fit', 'object-position', 'transform', 'translate', 'filter',
        'scrollbar-width', 'scrollbar-color', 'color-scheme',
      ];

      const pendingStyle = doc.createElement('style');
      pendingStyle.textContent = `
        /* Streamlit dims stale elements during reruns; that creates a flash
           before the scene transition can start. Keep Studio visually stable. */
        body:has(.st-key-studio_scene_workspace) [data-testid="stElementContainer"][data-stale="true"] {
          opacity: 1 !important;
          transition: none !important;
        }
        .st-key-studio_scene_workspace.fable-scene-changing [data-scene-toolbar],
        .st-key-studio_scene_workspace.fable-scene-changing [data-transition-scene],
        .st-key-studio_scene_workspace.fable-scene-changing [data-testid="stHorizontalBlock"]:has(.st-key-studio_scene_narrative) {
          opacity: 0;
        }
      `;
      doc.head.append(pendingStyle);

      let workspace = null;
      let current = null;
      let snapshot = [];
      let job = null;
      let refreshTimer = 0;
      let disposed = false;

      function read(panel) {
        const title = panel?.querySelector('[data-scene-toolbar]');
        const heading = panel?.querySelector('[data-transition-scene]');
        const marker = panel?.querySelector('.studio-dialogue-scroll-end');
        const row = marker?.closest('[data-testid="stHorizontalBlock"]') ||
          panel?.querySelector('.st-key-studio_scene_narrative')?.closest('[data-testid="stHorizontalBlock"]');
        const id = title?.dataset.sceneToolbar;
        const pieces = [title, row].filter(Boolean);
        if (!id || id !== heading?.dataset.transitionScene ||
            id !== marker?.dataset.transitionSceneReady || !row) {
          return {id, pieces, ready: false};
        }
        const token = marker.dataset.transitionImage;
        const button = row.querySelector('.st-key-studio_illustration_selection_control button');
        if (!token) return {id, pieces, ready: !button};
        if (!button?.closest('.st-key-studio_select_illustration_' + token)) {
          return {id, pieces, ready: false};
        }
        return {id, pieces, ready: true, button};
      }

      function capture(element) {
        const copy = element.cloneNode(true);
        const from = [element, ...element.querySelectorAll('*')];
        const to = [copy, ...copy.querySelectorAll('*')];
        const scroll = [];
        const dialoguePositions = [];
        const bounds = element.getBoundingClientRect();
        from.forEach((node, index) => {
          const target = to[index];
          if (!target.style) return;
          const style = win.getComputedStyle(node);
          for (const property of paintProperties) {
            const value = style.getPropertyValue(property);
            if (value) target.style.setProperty(property, value);
          }
          if (node.matches('.studio-section-heading, [class*="st-key-studio_dialogue_item_"]')) {
            const rect = node.getBoundingClientRect();
            dialoguePositions.push([target, rect.top - bounds.top]);
          }
          target.removeAttribute('id');
          if (node.scrollTop || node.scrollLeft) scroll.push([target, node.scrollTop, node.scrollLeft]);
        });
        copy.querySelectorAll('style, script, iframe, link').forEach(node => node.remove());
        return {copy, scroll, dialoguePositions, bounds, panelBounds: workspace.getBoundingClientRect()};
      }

      function cancel(active = job) {
        if (!active) return;
        if (job === active) job = null;
        workspace?.classList.remove('fable-scene-changing');
        win.clearTimeout(active.timer);
        for (const animation of active.holds.values()) animation.cancel();
        for (const animation of active.animations) animation.cancel();
        active.host.remove();
      }

      function mount(old) {
        const host = doc.createElement('div');
        host.dataset.studioOutgoingScene = '';
        host.setAttribute('aria-hidden', 'true');
        host.inert = true;
        Object.assign(host.style, {
          position: 'fixed', inset: '0', pointerEvents: 'none', zIndex: '100',
        });
        const shadow = host.attachShadow({mode: 'closed'});
        const cloneStyles = doc.createElement('style');
        cloneStyles.textContent = `
          *::-webkit-scrollbar { width: 4px; height: 4px; }
          *::-webkit-scrollbar-track { background: transparent; }
          *::-webkit-scrollbar-thumb { background: #79694C; border-radius: 999px; border: 0; }
          *::-webkit-scrollbar-button { display: none; width: 0; height: 0; }
          *::-webkit-scrollbar-corner { background: transparent; }
        `;
        shadow.append(cloneStyles);
        const panelBounds = workspace.getBoundingClientRect();
        for (const {copy, bounds, panelBounds: originalPanel} of old) {
          const x = bounds.left + panelBounds.left - originalPanel.left;
          const y = bounds.top + panelBounds.top - originalPanel.top;
          Object.assign(copy.style, {
            position: 'absolute', inset: 'auto', left: x + 'px', top: y + 'px',
            width: bounds.width + 'px', height: bounds.height + 'px',
            minWidth: bounds.width + 'px', maxWidth: bounds.width + 'px',
            minHeight: bounds.height + 'px', maxHeight: bounds.height + 'px',
            boxSizing: 'border-box', margin: '0', transform: 'none', translate: 'none', opacity: '1',
          });
          shadow.append(copy);
        }
        (doc.fullscreenElement || doc.body).append(host);
        for (const {scroll} of old) {
          for (const [element, top, left] of scroll) {
            element.scrollTop = top;
            element.scrollLeft = left;
          }
        }
        // Preserve the original vertical positions inside the isolated clone.
        for (const {copy, dialoguePositions} of old) {
          const top = copy.getBoundingClientRect().top;
          for (const [element, offset] of dialoguePositions) {
            const correction = top + offset - element.getBoundingClientRect().top;
            if (Math.abs(correction) > 0.5) {
              element.style.setProperty('translate', `0 ${correction}px`);
            }
          }
        }
        return host;
      }

      function hold(active, pieces) {
        for (const piece of pieces) {
          if (active.holds.has(piece)) continue;
          active.holds.set(piece, piece.animate([{opacity: 0}, {opacity: 0}], {
            duration: Math.max(1, active.deadline - win.performance.now()),
          }));
        }
      }

      function reveal(active) {
        if (disposed || job !== active || active.playing) return;
        const ready = read(workspace);
        if (!ready.ready || ready.id !== active.id || ready.button !== active.button) {
          active.decoding = false;
          scan();
          return;
        }
        active.playing = true;
        win.clearTimeout(active.timer);
        // Start both phases on the same timeline once the next scene is ready.
        active.outgoing = active.host.animate([{opacity: 1}, {opacity: 0}], {
          duration: fadeOut, easing, fill: 'forwards',
        });
        active.animations.push(active.outgoing);
        for (const piece of ready.pieces) {
          const incoming = piece.animate([{opacity: 0}, {opacity: 1}], {
            delay: fadeOut * 0.65,
            duration: fadeIn, easing, fill: 'backwards',
          });
          active.animations.push(incoming);
        }
        workspace.classList.remove('fable-scene-changing');
        for (const animation of active.holds.values()) animation.cancel();
        active.holds.clear();
        Promise.all(active.animations.map(animation => animation.finished)).then(() => {
          if (job !== active) return;
          cancel(active);
          const latest = read(workspace);
          if (latest.ready && latest.id === current) snapshot = latest.pieces.map(capture);
        }, () => cancel(active));
      }

      function scan() {
        if (disposed) return;
        const panel = doc.querySelector(workspaceSelector);
        if (workspace !== panel) {
          win.clearTimeout(refreshTimer);
          workspace = panel;
          // Streamlit may temporarily replace the workspace during a rerun.
          // Keep the outgoing scene and pending transition alive.
          if (!panel) return;
          if (job && !job.playing) {
            workspace.classList.add('fable-scene-changing');
            job.decoding = false;
          }
        }
        const next = read(panel);
        if (!next.id) return;
        if (reducedMotion.matches || typeof panel.animate !== 'function') {
          cancel();
          current = next.id;
          snapshot = [];
          return;
        }
        if (next.id !== current) {
          if (!next.ready && job) return;
          if (job && !snapshot.length) snapshot = job.old;
          cancel();
          current = next.id;
          if (snapshot.length) {
            const old = snapshot;
            snapshot = [];
            const active = {id: current, old, host: mount(old), holds: new Map(), animations: [],
              started: win.performance.now(), deadline: win.performance.now() + 5000};
            job = active;
            workspace.classList.add('fable-scene-changing');
            // Hold the previous scene until the next illustration is ready.
            
            active.timer = win.setTimeout(() => {
              if (job !== active) return;
              cancel(active);
              scan();
            }, 5000);
          }
        }
        if (!job) {
          if (next.ready) {
            if (!snapshot.length) {
              snapshot = next.pieces.map(capture);
              return;
            }
            const id = next.id;
            win.clearTimeout(refreshTimer);
            refreshTimer = win.setTimeout(() => {
              const latest = read(workspace);
              if (!job && latest.ready && latest.id === id) snapshot = latest.pieces.map(capture);
            }, 100);
          }
          return;
        }
        if (job.playing) return;
        hold(job, next.pieces);
        if (!next.ready || job.decoding) return;
        const background = next.button && win.getComputedStyle(next.button).backgroundImage;
        if (next.button && !background.startsWith('url(')) return;
        const active = job;
        active.decoding = true;
        active.button = next.button;
        if (!next.button) {
          reveal(active);
        } else {
          const image = new win.Image();
          image.src = background.slice(4, -1).replace(/^['"]|['"]$/g, '');
          const finishDecode = () => {
            win.requestAnimationFrame(() => win.requestAnimationFrame(() => reveal(active)));
          };
          image.decode().then(finishDecode, finishDecode);
        }
      }

      const observer = new win.MutationObserver(records => {
        if (doc.querySelector(workspaceSelector) !== workspace ||
            records.some(record => workspace?.contains(record.target))) scan();
      });
      observer.observe(doc.body, {
        childList: true, subtree: true, characterData: true,
        attributes: true, attributeFilter: ['data-scene-toolbar', 'data-transition-scene', 'data-transition-scene-ready', 'data-transition-image'],
      });
      // CSS and image readiness can change without an observed DOM mutation.
      const interval = win.setInterval(() => {
        if (job || !snapshot.length || doc.querySelector(workspaceSelector) !== workspace || read(workspace).id !== current) scan();
      }, 100);
      function dispose() {
        if (disposed) return;
        disposed = true;
        observer.disconnect();
        win.clearInterval(interval);
        win.clearTimeout(refreshTimer);
        cancel();
        pendingStyle.remove();
        snapshot = [];
        if (win[controllerKey]?.dispose === dispose) delete win[controllerKey];
      }
      win[controllerKey] = {frame: ownerFrame, scan, dispose};
      window.addEventListener('pagehide', dispose, {once: true});
      scan();
    })();
    </script>
    """
    with st.container(key="studio_scene_transition_helper"):
        components.html(script, width=1, height=0, scrolling=False)


def _render_scene_workspace(story, project_creation_service, chapter, scene):
    with st.container(key="studio_scene_workspace"):
        _render_scene_toolbar(story, chapter, scene)

        if chapter is None or scene is None:
            st.markdown(
                '<div class="studio-empty-state">Choose a scene from Story Structure to begin.</div>',
                unsafe_allow_html=True,
            )
            return

        # Give the square illustration enough width to use the scene panel's
        # lower space while keeping its proportions and the row's top edge.
        image_column, narrative_column = st.columns([1.15, .85], gap="small")
        illustration_token = ""
        with image_column:
            if scene.illustration_id is not None:
                illustration = story.get_illustration(scene.illustration_id)
                if illustration is not None:
                    try:
                        image_bytes = project_creation_service.image_storage.get(
                            illustration.storage_key
                        )
                        image_mime_type = (
                            mimetypes.guess_type(str(illustration.storage_key))[0]
                            or "image/png"
                        )
                        image_data_uri = (
                            f"data:{image_mime_type};base64,"
                            f"{base64.b64encode(image_bytes).decode('ascii')}"
                        )
                        with st.container(key="studio_scene_illustration"):
                            selected_context = st.session_state.get("studio_selected_scene_element") or {}
                            illustration_selected = (
                                selected_context.get("kind") == "illustration"
                                and selected_context.get("scene_id") == str(scene.id)
                                and selected_context.get("element_id") == str(illustration.id)
                            )
                            image_token = _structure_token(chapter.id, scene.id, illustration.id)
                            with st.container(key="studio_illustration_selection_control"):
                                st.markdown(
                                    "<style>"
                                    ".st-key-studio_scene_illustration "
                                    ".st-key-studio_illustration_selection_control "
                                    f'.st-key-studio_select_illustration_{image_token} button {{'
                                    f'background-image: url("{image_data_uri}") !important;'
                                    "}"
                                    "</style>",
                                    unsafe_allow_html=True,
                                )
                                st.button(
                                    "Select illustration for AI Co-Author",
                                    key=f"studio_select_illustration_{image_token}",
                                    type="primary" if illustration_selected else "secondary",
                                    use_container_width=True,
                                    on_click=_select_studio_scene_context,
                                    args=(str(chapter.id), str(scene.id), "illustration", str(illustration.id)),
                                )
                            illustration_token = image_token
                            with st.container(key="studio_image_fullscreen_control"):
                                if st.button(
                                    "⛶",
                                    key="studio_open_illustration_preview",
                                ):
                                    st.session_state[
                                        "studio_illustration_preview_open"
                                    ] = True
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
            with st.container(key="studio_scene_narrative"):
                narrative = scene.content or ""
                if narrative.strip():
                    st.markdown(
                        '<div class="studio-section-heading fable-section-label">NARRATION</div>'
                        f'<div class="studio-scene-narrative">{_safe_text(narrative).replace(chr(10), "<br>")}</div>',
                        unsafe_allow_html=True,
                    )
                else:
                    st.markdown(
                        '<div class="studio-scene-narrative-empty">This scene is waiting for its story.</div>',
                        unsafe_allow_html=True,
                    )

                if scene.dialogue:
                    st.markdown('<div class="studio-section-heading fable-section-label" data-studio-dialogue-heading>DIALOGUE</div>', unsafe_allow_html=True)
                    selected_context = st.session_state.get("studio_selected_scene_element") or {}
                    for dialogue_index, line in enumerate(scene.dialogue):
                        character = story.get_character(line.speaker_character_id)
                        speaker = character.name if character is not None else "Unknown speaker"
                        line_id = str(line.id)
                        dialogue_selected = (
                            selected_context.get("kind") == "dialogue"
                            and selected_context.get("scene_id") == str(scene.id)
                            and selected_context.get("element_id") == line_id
                        )
                        with st.container(key=f"studio_dialogue_item_{dialogue_index}"):
                            with st.container(key=f"studio_dialogue_card_button_{dialogue_index}"):
                                st.button(
                                    f"**{speaker.upper()}**\n\n{line.text}",
                                    key=f"studio_select_dialogue_{scene.id}_{line_id}",
                                    type="primary" if dialogue_selected else "secondary",
                                    use_container_width=True,
                                    on_click=_select_studio_scene_context,
                                    args=(str(chapter.id), str(scene.id), "dialogue", line_id),
                                )
                            with st.container(key=f"studio_dialogue_delete_control_{dialogue_index}"):
                                st.button(
                                    "×",
                                    key=f"studio_delete_dialogue_{scene.id}_{line_id}",
                                    on_click=_request_structure_action,
                                    args=({
                                        "action": "delete",
                                        "kind": "dialogue",
                                        "id": line_id,
                                        "scene_id": str(scene.id),
                                        "chapter_id": str(chapter.id),
                                    },),
                                )

                dialogue_payload = "\n".join(
                    f"{line.speaker_character_id}\x1f{line.text}"
                    for line in (scene.dialogue or [])
                )
                dialogue_signature = hashlib.sha256(
                    dialogue_payload.encode("utf-8")
                ).hexdigest()
                st.markdown(
                    "<div class=\"studio-dialogue-scroll-end\" "
                    f"data-scene-id=\"{escape(str(scene.id), quote=True)}\" "
                    f'data-transition-scene-ready="{_structure_token(chapter.id, scene.id)}" '
                    f'data-transition-image="{illustration_token}" ' 
                    f"data-signature=\"{dialogue_signature}\"></div>",
                    unsafe_allow_html=True,
                )

    render_button_system(
        [
            {
                "selector": ".st-key-studio_scene_narrative [class*='st-key-studio_dialogue_delete_control_'] [data-testid='stButton'] button",
                "variant": BUTTON_ICON_DELETE,
                "moving_light": False,
            },
        ],
        helper_key="studio_dialogue_delete_button_system",
    )

def _generate_studio_coauthor_response(
    story_ai_service,
    project_id,
    story,
    scene,
    selected_element,
    author_message=None,
    draft=None,
):
    """Review one scene element or answer an author within the scene context."""
    if story_ai_service is None:
        raise RuntimeError("The AI Co-Author service is not configured.")

    scene_title = scene.title if scene is not None else "No scene selected"
    scene_text = (scene.content or "").strip() if scene is not None else ""
    dialogue = []
    if scene is not None:
        for line in scene.dialogue or []:
            speaker = story.get_character(line.speaker_character_id)
            speaker_name = speaker.name if speaker is not None else "Unknown speaker"
            dialogue.append(f"{speaker_name}: {line.text}")

    element_label = selected_element["label"] if selected_element is not None else "SCENE"
    element_detail = selected_element["detail"] if selected_element is not None else "No specific element selected."
    context_kind = selected_element.get("kind", "story_element") if selected_element else None
    if selected_element is None:
        review_instruction = "Review the entire scene and respond directly to the author's message."
    elif context_kind == "dialogue":
        review_instruction = (
            "Focus on the exact selected dialogue line: consider the speaker's voice, intention, "
            "and continuity with the scene. When no author message is supplied, recommend keeping "
            "it or making one targeted story-level improvement to that line."
        )
    elif context_kind == "illustration":
        review_instruction = (
            "Focus on the selected scene illustration and its available text brief. The image itself "
            "is not provided to you, so do not claim to see or describe its pixels. Every scene must "
            "retain an illustration; never suggest deleting or omitting it. When no author message is "
            "supplied, recommend keeping its brief or making one targeted story-level improvement."
        )
    else:
        review_instruction = (
            "Focus the response on the selected story element and address whether it works as-is "
            "or suggest one specific story-level change."
        )
    system_message = """
You are Fable Realm's AI Co-Author, a thoughtful creative writing partner.
Use the supplied scene and selected context as story context. Focus on meaningful narrative choices:
character motivation, relationships, continuity, stakes, setting, objects, dialogue intent, and consequences.
Do not save or apply changes automatically.
{review_instruction}
When reviewing a selected element without an author message, clearly recommend either keeping it as
it is or making one specific story-level change. Preserve established story facts and avoid inventing
contradictions.
Respond conversationally and adapt the length to the complexity of the request.
For direct author messages, answer the actual question; provide requested examples or proposed revisions without claiming to save them.
""".format(review_instruction=review_instruction).strip()
    if draft is not None:
        system_message += (
            "\nUse the supplied conversation and current proposal to discuss the selected line. "
            "Classify intent as discuss, propose, select_version, accept, reject or clarify. "
            "For a new or revised line use propose and return it in proposed_text. "
            "For an explicit request to use an earlier version, use select_version and give "
            "its one-based version_number from previous_versions. "
            "Simply showing or discussing a previous version is discuss. "
            "Use accept for an unambiguous instruction to apply the active proposal or open its preview, "
            "including 'display preview' and 'show me the preview'. "
            "A question about accepting is discuss. 'Yes, but shorter' is propose. "
            "Use clarify if the requested action or version is unclear. "
            "Only propose may include proposed_text. Only select_version may include version_number. "
            "Use null for the other fields. Do not select or accept a nonexistent proposal. "
            "The application will display the proposed text separately. "
            "When proposing a line, do not ask for approval in the comment: "
            "the application will add a follow-up question after the proposal. "
            "Never promise that a preview will open unless the intent is accept. "
            "Do not claim that a change was saved or applied."
        )

    user_message = (
        f"STORY: {story.title or 'Untitled Story'}\n"
        f"SCENE: {scene_title}\n"
        f"SCENE NARRATIVE: {scene_text[:5000] or 'No narrative has been drafted.'}\n"
        f"SCENE DIALOGUE: {' | '.join(dialogue)[:2500] or 'No dialogue has been drafted.'}\n"
        f"SELECTED CONTEXT TYPE: {context_kind or 'scene-wide'}\n"
        f"SELECTED ELEMENT: {element_label}\n"
        f"CURRENT ELEMENT DETAILS: {element_detail[:2500]}\n"
    )
    if author_message:
        if draft is not None:
            user_message += "EDITING CONTEXT (JSON): " + json.dumps(
                draft.context(), ensure_ascii=False
            ) + "\n"
        user_message += f"AUTHOR'S MESSAGE: {author_message.strip()}\n"
    elif context_kind == "dialogue":
        user_message += (
            "Review this exact dialogue line in context; recommend keeping it or making one "
            "targeted improvement to the line."
        )
    elif context_kind == "illustration":
        user_message += (
            "Review the available illustration brief against the scene. If no brief is available, "
            "give a grounded suggestion based on story context without claiming to see the image. "
            "Never recommend removing the illustration."
        )
    else:
        user_message += (
            "Review the selected element in context and recommend keeping it or making one "
            "specific story-level change."
        )

    response = story_ai_service.generate_text(
        user_message=user_message,
        system_message=build_coauthor_prompt(system_message),
        model=DEFAULT_MODEL,
        temperature=0.8,
        max_tokens=1200,
        operation="studio_scene_element_suggestion" if not author_message else "studio_coauthor_message",
        project_id=project_id,
        response_model=DialogueConversationResponse if draft is not None else None,
    )
    text = getattr(response, "content", "")
    if draft is not None:
        if not isinstance(text, DialogueConversationResponse) or not text.comment.strip():
            raise ValueError("The AI Co-Author returned an invalid response.")
        proposed = text.proposed_text
        # Explicit preview requests have one clear meaning and should not depend
        # on how the model classifies the request. Longer messages still use AI
        # classification so that qualifiers such as 'but shorter' are respected.
        preview_requests = {
            "display preview", "show preview", "show the preview",
            "show me the preview", "open preview", "open the preview",
            "pokaż podgląd", "pokaz podglad", "otwórz podgląd", "otworz podglad",
            "i accept this proposal", "i accept the proposal", "i accept this version",
            "akceptuję tę propozycję", "akceptuje te propozycje",
        }
        if author_message.strip().casefold().rstrip(".! ") in preview_requests:
            text.intent = "accept"
            text.proposed_text = None
            text.version_number = None
            proposed = None
        if proposed is not None and not proposed.strip():
            raise ValueError("The AI Co-Author returned an empty proposal.")
        comment = text.comment.strip()
        if text.intent in {"accept", "reject"} and draft.current_proposal() is None:
            comment = "There is no active proposal yet. Tell me what you would like to change."
            text.intent = "clarify"
        elif text.intent == "accept":
            comment = "The proposal is ready for preview."
        elif text.intent == "select_version" and (
            text.version_number is None or not 1 <= text.version_number <= len(draft.versions)
        ):
            comment = "Which available proposal would you like to use?"
            text.intent = "clarify"
            text.version_number = None
        displayed = comment + (f"\n\n{proposed}" if proposed is not None else "")
        if text.intent == "select_version":
            displayed += f"\n\n{draft.versions[text.version_number - 1]}"
        # Keep the question outside the proposed text so it cannot enter the story.
        if text.intent in {"propose", "select_version"}:
            displayed += "\n\nWould you like to accept this version or refine it further?"
        draft.add_exchange(author_message, displayed, text.intent, proposed, text.version_number)
        if text.intent == "accept":
            st.session_state["studio_accepted_draft"] = True
        return displayed
    if not isinstance(text, str) or not text.strip():
        raise ValueError("The AI Co-Author returned an empty suggestion.")

    text = text.strip()
    return text


def _get_studio_selected_element(story, selected_scene):
    selected_state = st.session_state.get("studio_selected_scene_element") or {}
    if (
        selected_scene is None
        or selected_state.get("scene_id") != str(selected_scene.id)
    ):
        if selected_state:
            st.session_state.pop("studio_selected_scene_element", None)
            st.session_state.pop("studio_coauthor_current_output", None)
        return None, None

    selected_key = selected_state.get("key")
    element_id = selected_state.get("element_id")
    context_kind = selected_state.get("kind", "story_element")

    if context_kind == "illustration":
        illustration_id = getattr(selected_scene, "illustration_id", None)
        illustration = (
            story.get_illustration(illustration_id)
            if illustration_id is not None
            else None
        )
        if illustration is None or str(illustration_id) != str(element_id):
            st.session_state.pop("studio_selected_scene_element", None)
            st.session_state.pop("studio_coauthor_current_output", None)
            return None, None

        description_parts = []
        for attribute in (
            "prompt",
            "prompt_text",
            "image_prompt",
            "generation_prompt",
            "visual_prompt",
            "visual_description",
            "image_description",
            "description",
            "alt_text",
            "caption",
        ):
            try:
                value = getattr(illustration, attribute, None)
            except Exception:
                value = None
            if isinstance(value, str) and value.strip():
                description_parts.append(f"{attribute.replace('_', ' ').title()}: {value.strip()}")
        detail = "\n".join(description_parts) or (
            "No text prompt or description is available for this illustration. "
            "Use the scene narrative and related story elements as context; the image pixels are not available for inspection."
        )
        return (
            "SCENE ILLUSTRATION",
            {"kind": "illustration", "label": "SCENE ILLUSTRATION", "detail": detail},
        )

    if context_kind == "dialogue":
        line = _id_match(selected_scene.dialogue, element_id)
        if line is None:
            st.session_state.pop("studio_selected_scene_element", None)
            st.session_state.pop("studio_coauthor_current_output", None)
            return None, None
        character = story.get_character(line.speaker_character_id)
        speaker = character.name if character is not None else "Unknown speaker"
        label = f"DIALOGUE · {speaker}"
        detail = f"Speaker: {speaker}\nSelected line: {line.text}"
        return label, {"kind": "dialogue", "label": label, "detail": detail}

    category = _scene_element_items(story, selected_scene).get(selected_key, {})
    item = next(
        (
            candidate
            for candidate in category.get("items", [])
            if str(candidate["id"]) == str(element_id)
        ),
        None,
    )
    if item is not None:
        return (
            f"{category.get('label', selected_key)}: {item['title']}",
            {
                "kind": "story_element",
                "label": f"{category.get('label', selected_key)}: {item['title']}",
                "detail": item["detail"],
            },
        )

    # Restore a category-level focus created by an earlier Studio session.
    category_summary = _scene_element_data(story, selected_scene).get(selected_key)
    if category_summary is not None:
        category_summary = {**category_summary, "kind": "story_element"}
    return selected_key, category_summary


def _render_right_ai_panel(story, selected_scene, story_ai_service, project_id):
    selected_element_key, selected_element = _get_studio_selected_element(
        story, selected_scene
    )
    scene_id = str(selected_scene.id) if selected_scene is not None else "no-scene"
    context_signature = hashlib.sha256(
        repr(
            (
                str(project_id),
                scene_id,
                selected_element_key,
                selected_element,
                getattr(selected_scene, "title", ""),
                getattr(selected_scene, "content", ""),
                tuple(
                    (line.speaker_character_id, line.text)
                    for line in (getattr(selected_scene, "dialogue", None) or [])
                ),
            )
        ).encode("utf-8")
    ).hexdigest()

    suggestion_cache = st.session_state.setdefault("studio_coauthor_suggestions", {})
    suggestion = suggestion_cache.get(context_signature)
    needs_review = suggestion is None and selected_element is not None
    if suggestion is None and not needs_review:
        suggestion = (
            "Choose a story element, the illustration, or a dialogue line for a focused review, or send me a message about the whole scene."
        )
        suggestion_cache[context_signature] = suggestion

    current_output = st.session_state.get("studio_coauthor_current_output") or {}
    message = (
        current_output.get("text")
        if current_output.get("context_signature") == context_signature
        else suggestion
    )
    message_signature = hashlib.sha256(
        f"{context_signature}:{message}".encode("utf-8")
    ).hexdigest()
    animated_signatures = st.session_state.setdefault(
        "studio_coauthor_animated_signatures", set()
    )
    should_animate = message_signature not in animated_signatures

    with st.container(key="studio_coauthor_frame"):
        render_coauthor_header(
            wrapper_class="studio-coauthor-header",
            show_description=False,
            show_bios_tabs=True,
            frame_container_key="studio_coauthor_frame",
            draw_bios_corner=False,
            compact=True,
        )
        instruction = render_coauthor_workspace(
            message=message,
            message_id=f"studio-{message_signature[:12]}",
            command_key=f"studio-{hashlib.sha1(f'{project_id}:{scene_id}'.encode('utf-8')).hexdigest()[:16]}",
            command_placeholder="message input >_",
            command_label="USER INPUT TERMINAL · STUDIO",
            submit_label="SEND  ↵",
            animate=should_animate,
            thinking=needs_review,
            min_height=0,
            workspace_height="fill",
            workspace_id="studio-main",
            command_height=70,
            compact=True,
            frame_mode="none",
        )

    if should_animate and not needs_review:
        animated_signatures.add(message_signature)

    # Render the terminal before starting the automatic review.
    if needs_review and instruction is None:
        try:
            suggestion = _generate_studio_coauthor_response(
                story_ai_service=story_ai_service,
                project_id=project_id,
                story=story,
                scene=selected_scene,
                selected_element=selected_element,
            )
        except Exception:
            logging.exception("Studio Co-Author suggestion failed")
            suggestion = "I couldn't review this scene element just now; please try again."
        suggestion_cache[context_signature] = suggestion
        st.rerun()

    if instruction is not None:
        if not instruction.strip():
            st.warning("Add a message for your Co-Author first.")
            return
        try:
            draft = None
            selected_state = st.session_state.get("studio_selected_scene_element") or {}
            if selected_element and selected_element.get("kind") == "dialogue":
                line = _id_match(selected_scene.dialogue, selected_state.get("element_id"))
                if line is None:
                    raise ValueError("The selected dialogue is no longer available.")
                key = (str(project_id), str(story.id), scene_id, str(line.id))
                drafts = st.session_state.setdefault("studio_dialogue_drafts", {})
                draft = drafts.get(key)
                if draft is None:
                    draft = DialogueDraft(
                        project_id=str(project_id),
                        story_id=str(story.id),
                        scene_id=scene_id,
                        line_id=str(line.id),
                        speaker_id=str(line.speaker_character_id),
                        original=line.text,
                        base_revision=st.session_state["studio_edit_revision"],
                    )
                    drafts[key] = draft
                elif draft.original != line.text or draft.base_revision != st.session_state["studio_edit_revision"]:
                    raise ValueError("The story changed. Reopen this edit after reviewing the latest story.")
            response_text = _generate_studio_coauthor_response(
                story_ai_service=story_ai_service,
                project_id=project_id,
                story=story,
                scene=selected_scene,
                selected_element=selected_element,
                author_message=instruction,
                draft=draft,
            )
            if st.session_state.pop("studio_accepted_draft", False):
                st.session_state["studio_pending_dialogue_preview"] = prepare_dialogue_change(story, draft)
            if needs_review:
                suggestion_cache[context_signature] = response_text
            st.session_state["studio_coauthor_current_output"] = {
                "context_signature": context_signature,
                "text": response_text,
                "instruction": instruction.strip(),
            }
            st.rerun()
        except ValueError as error:
            logging.warning("Studio Co-Author message rejected: %s", error)
            st.session_state["studio_coauthor_current_output"] = {
                "context_signature": context_signature,
                "text": str(error),
            }
            st.rerun()
        except Exception:
            logging.exception("Studio Co-Author message failed")
            if needs_review:
                suggestion_cache[context_signature] = "I couldn't review this scene element just now; please try again."
            st.session_state["studio_coauthor_current_output"] = {
                "context_signature": context_signature,
                "text": "I couldn't prepare a response just now; please try again.",
            }
            st.rerun()

def _persist_structure_story(story, save_edit):
    try:
        save_edit(story)
        return True
    except StoryEditConflict:
        message = "The story changed while this form was open. Reopen it to try again."
    except PermissionError:
        message = "This story is unavailable for editing."
    except Exception:
        logging.exception("Could not save Story Structure changes")
        message = "Could not save this change. Reopen the form to try again."

    st.session_state["studio_structure_feedback"] = message
    st.session_state.pop("studio_structure_pending_action", None)
    st.rerun()
    return False


def _finish_structure_add(story, save_edit, kind, chapter_id=None, scene_id=None, item_id=None):
    if not _persist_structure_story(story, save_edit):
        return False

    st.session_state.pop("studio_structure_pending_action", None)
    st.session_state["studio_structure_detail"] = None
    if chapter_id is not None:
        st.session_state["studio_chapter_id"] = str(chapter_id)
        st.session_state["studio_structure_open_chapter"] = str(chapter_id)
    if scene_id is not None:
        st.session_state["studio_scene_id"] = str(scene_id)
        st.session_state["studio_structure_open_scene"] = str(scene_id)
    if kind in {"characters", "location", "artifacts", "relationships"} and item_id is not None and scene_id is not None:
        st.session_state["studio_structure_open_category"] = _structure_token(scene_id, kind)
        st.session_state["studio_selected_scene_element"] = {
            "kind": "story_element",
            "scene_id": str(scene_id),
            "key": kind,
            "element_id": str(item_id),
        }
    else:
        st.session_state.pop("studio_selected_scene_element", None)
    st.session_state.pop("studio_coauthor_current_output", None)
    st.rerun()
    return True


@st.dialog("Add to Story", width="small")
def _show_structure_add_dialog(story, save_edit, action):
    kind = action.get("kind")
    chapter_id = action.get("chapter_id")
    scene_id = action.get("scene_id")
    target_chapter = _id_match(story.chapters, chapter_id) if chapter_id else None
    target_scene = next(
        (scene for chapter in (story.chapters or []) for scene in (chapter.scenes or []) if str(scene.id) == str(scene_id)),
        None,
    ) if scene_id else None

    if kind == "chapter":
        title = st.text_input("Chapter title", key="studio_add_chapter_title")
        submitted = st.button("CREATE CHAPTER", key="studio_add_chapter_submit", type="primary", use_container_width=True)
        if submitted:
            title = title.strip()
            if not title:
                st.error("Enter a chapter title first.")
            else:
                chapter = Chapter(
                    id=str(uuid4()),
                    number=max((getattr(item, "number", 0) for item in (story.chapters or [])), default=0) + 1,
                    title=title,
                )
                if story.add_chapter(chapter):
                    _finish_structure_add(story, save_edit, kind, chapter_id=chapter.id)
                else:
                    st.error("That chapter could not be added.")
    elif kind == "scene":
        if target_chapter is None:
            st.error("The chapter for this scene is no longer available.")
        else:
            title = st.text_input("Scene title", key="studio_add_scene_title")
            content = st.text_area("Scene description", key="studio_add_scene_description", height=120)
            submitted = st.button("CREATE SCENE", key="studio_add_scene_submit", type="primary", use_container_width=True)
            if submitted:
                title = title.strip()
                if not title:
                    st.error("Enter a scene title first.")
                else:
                    scene = Scene(id=str(uuid4()), title=title, content=content.strip())
                    if target_chapter.add_scene(scene):
                        _finish_structure_add(story, save_edit, kind, chapter_id=target_chapter.id, scene_id=scene.id)
                    else:
                        st.error("That scene could not be added.")
    elif kind in {"characters", "location", "artifacts", "relationships"}:
        if target_scene is None or target_chapter is None:
            st.error("The scene for this element is no longer available.")
            return

        if kind == "relationships":
            characters = story.characters or []
            if len(characters) < 2:
                st.info("Add at least two characters to the story before defining a relationship.")
            else:
                names_by_id = {str(item.id): item.name for item in characters}
                with st.form("studio_add_relationship_form"):
                    first_id = st.selectbox("First character", list(names_by_id), format_func=lambda value: names_by_id[value])
                    other_ids = [value for value in names_by_id if value != first_id]
                    second_id = st.selectbox("Related character", other_ids, format_func=lambda value: names_by_id[value])
                    relation_type = st.text_input("Relationship", placeholder="e.g. Allies")
                    description = st.text_area("Description", height=100)
                    submitted = st.form_submit_button("ADD RELATIONSHIP", type="primary", use_container_width=True)
                if submitted:
                    relation_type = relation_type.strip()
                    if not relation_type:
                        st.error("Describe the relationship in a few words.")
                    else:
                        relationship = Relationship(
                            id=str(uuid4()),
                            character_id=_id_match(characters, first_id).id,
                            related_character_id=_id_match(characters, second_id).id,
                            relationship_type=relation_type,
                            description=description.strip(),
                        )
                        if story.add_relationship(relationship):
                            if all(str(value) != str(relationship.id) for value in target_scene.relationship_ids):
                                target_scene.relationship_ids.append(relationship.id)
                            _finish_structure_add(story, save_edit, kind, chapter_id=target_chapter.id, scene_id=target_scene.id, item_id=relationship.id)
                        else:
                            st.error("That relationship could not be added.")
        else:
            current_location = (
                _id_match(story.locations, target_scene.location_id)
                if kind == "location" and target_scene.location_id is not None
                else None
            )
            if current_location is not None:
                st.write(f"Current location: {current_location.name}")
                st.caption("Saving will replace this scene's location. Review the narrative, dialogue and illustration afterward.")
            with st.form(f"studio_add_{kind}_form"):
                name = st.text_input("Name", key=f"studio_add_{kind}_name")
                description = st.text_area("Description", key=f"studio_add_{kind}_description", height=110)
                role = st.text_input("Role", key="studio_add_character_role") if kind == "characters" else None
                label = (
                    "REPLACE LOCATION" if current_location is not None
                    else f"ADD {kind[:-1].upper() if kind != 'location' else 'LOCATION'}"
                )
                submitted = st.form_submit_button(label, type="primary", use_container_width=True)
            if submitted:
                name = name.strip()
                if not name:
                    st.error("Enter a name first.")
                else:
                    item_id = str(uuid4())
                    if kind == "characters":
                        item = Character(id=item_id, name=name, description=description.strip(), role=role.strip())
                        added = story.add_character(item)
                        if added and all(str(value) != str(item.id) for value in target_scene.character_ids):
                            target_scene.character_ids.append(item.id)
                    elif kind == "location":
                        item = Location(id=item_id, name=name, description=description.strip())
                        added = story.add_location(item)
                        if added:
                            target_scene.location_id = item.id
                    else:
                        item = Artifact(id=item_id, name=name, description=description.strip())
                        added = story.add_artifact(item)
                        if added and all(str(value) != str(item.id) for value in target_scene.artifact_ids):
                            target_scene.artifact_ids.append(item.id)
                    if added:
                        _finish_structure_add(story, save_edit, kind, chapter_id=target_chapter.id, scene_id=target_scene.id, item_id=item.id)
                    else:
                        st.error("That element could not be added.")

    if st.button("CANCEL", key="studio_add_structure_cancel", use_container_width=True):
        st.session_state.pop("studio_structure_pending_action", None)
        st.rerun()



def _action_scene(story, action):
    chapter = _id_match(story.chapters, action.get("chapter_id"))
    scene_id = action.get("scene_id")
    if action.get("chapter_id") is None and scene_id is not None:
        # Tree actions for shared elements carry only the scene ID.
        for candidate in story.chapters:
            scene = _id_match(candidate.scenes, scene_id)
            if scene is not None:
                return candidate, scene
    scene = _id_match(chapter.scenes, action.get("scene_id")) if chapter else None
    return chapter, scene


def _close_studio_action():
    st.session_state.pop("studio_structure_pending_action", None)
    st.rerun()


@st.dialog("Review dialogue proposal", width="small")
def _show_dialogue_edit_dialog(story, save_edit, action):
    _, scene = _action_scene(story, action)
    line = _id_match(scene.dialogue, action.get("id")) if scene else None
    if line is None or line.text != action.get("original"):
        st.error("This dialogue line is no longer available.")
    else:
        speaker = _id_match(story.characters, line.speaker_character_id)
        if speaker is not None:
            st.caption(speaker.name)
        st.caption("CURRENT")
        st.write(line.text)
        st.caption("TARS PROPOSES")
        st.write(action["proposal"])
        if st.button("ACCEPT", type="primary", key="studio_accept_dialogue_proposal"):
            if action["proposal"] == line.text:
                _close_studio_action()
            elif scene.update_dialogue_line(line.id, action["proposal"]) and _persist_structure_story(story, save_edit):
                st.session_state.pop("studio_coauthor_current_output", None)
                _close_studio_action()

    if st.button("REJECT", key="studio_cancel_dialogue_edit"):
        _close_studio_action()


@st.dialog("Remove", width="small")
def _show_structure_delete_dialog(story, save_edit, action):
    kind = action.get("kind")
    chapter, scene = _action_scene(story, action)
    item_id = action.get("id")
    collection = {
        "characters": "characters",
        "location": "locations",
        "artifacts": "artifacts",
        "relationships": "relationships",
    }.get(kind)
    item = None
    blocked = False
    if kind == "chapter":
        item = _id_match(story.chapters, item_id)
        blocked = len(story.chapters) <= 1
        detail = "This removes the chapter and all of its scenes from the story."
        if item and blocked:
            st.warning("The story must keep at least one chapter.")
    elif kind == "scene":
        item = _id_match(chapter.scenes, item_id) if chapter else None
        blocked = chapter is not None and len(chapter.scenes) <= 1
        scene = item
        detail = "This removes the scene from its chapter."
        if item and blocked:
            st.warning("The chapter must keep at least one scene.")
    elif kind == "dialogue" and scene:
        item = _id_match(scene.dialogue, item_id)
        detail = "This removes one dialogue line from this scene."
    elif collection and scene:
        item = _id_match(getattr(story, collection), item_id)
        attachment_field = {
            "characters": "character_ids",
            "artifacts": "artifact_ids",
            "relationships": "relationship_ids",
        }.get(kind)
        if item is not None:
            if kind == "location":
                attached = scene.location_id == item.id
            else:
                attached = item.id in getattr(scene, attachment_field)
            if not attached:
                item = None
        detail = "This detaches the element from this scene. It stays in the story."
        if item and kind == "characters":
            dialogue, relationships = scene.character_detach_blockers(item.id, story.relationships)
            blocked = bool(dialogue or relationships)
            if blocked:
                st.warning("Resolve these dependencies in this scene before removing this character.")
                for line in dialogue:
                    st.write(f"Dialogue · {line.text}")
                for relationship in relationships:
                    first = _id_match(story.characters, relationship.character_id)
                    second = _id_match(story.characters, relationship.related_character_id)
                    first_name = first.name if first else "Unknown character"
                    second_name = second.name if second else "Unknown character"
                    st.write(f"Relationship · {first_name} · {relationship.relationship_type} · {second_name}")

    if item is None:
        st.error("This item is no longer available here.")
    else:
        label = getattr(item, "name", None) or getattr(item, "title", None)
        if kind == "dialogue":
            label = " ".join(str(item.text).split())
        elif kind == "relationships":
            label = item.relationship_type
        st.write(label or "Selected element")
        st.caption(detail)
        confirmed = st.button(
            "REMOVE FROM THIS SCENE" if collection else "REMOVE",
            key="studio_confirm_structure_delete",
            type="primary",
            disabled=blocked,
        )
        if confirmed and not blocked:
            if kind == "chapter":
                changed = story.remove_chapter(item.id)
            elif kind == "scene":
                changed = chapter.remove_scene(item.id)
            elif kind == "dialogue":
                changed = scene.remove_dialogue_line(item.id)
            elif kind == "location":
                scene.location_id = None
                changed = True
            else:
                getattr(scene, attachment_field).remove(item.id)
                changed = True

            if changed and _persist_structure_story(story, save_edit):
                selected = st.session_state.get("studio_selected_scene_element") or {}
                if (
                    (kind == "chapter" and selected.get("chapter_id") == str(item.id))
                    or (kind == "scene" and selected.get("scene_id") == str(item.id))
                    or (
                        scene is not None
                        and selected.get("scene_id") == str(scene.id)
                        and selected.get("element_id") == str(item.id)
                    )
                ):
                    st.session_state.pop("studio_selected_scene_element", None)
                st.session_state.pop("studio_coauthor_current_output", None)
                st.session_state.pop("studio_structure_detail", None)
                _close_studio_action()

    if st.button("CANCEL", key="studio_cancel_structure_delete"):
        _close_studio_action()


def _render_right_panel(story, selected_scene, story_ai_service, project_id):
    with st.container(key="studio_right_panel"):
        _render_right_ai_panel(
            story=story,
            selected_scene=selected_scene,
            story_ai_service=story_ai_service,
            project_id=project_id,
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
            render_workflow_progress_palette()


def _sync_studio_side_panel_heights():
    """Match the Co-Author panel to the scene height in window mode."""
    script = r"""
      <script>
        (() => {
          let doc;
          try { doc = window.parent.document; }
          catch (error) { doc = document; }

          const scene = doc.querySelector('.st-key-studio_scene_workspace');
          const rightPanel = doc.querySelector('.st-key-studio_right_panel');
          if (!scene || !rightPanel) return;

          const sync = () => {
            if (doc.defaultView.matchMedia('(max-width: 1280px)').matches) {
              rightPanel.style.removeProperty('height');
              rightPanel.style.removeProperty('min-height');
              rightPanel.style.removeProperty('box-sizing');
              return;
            }
            if (doc.fullscreenElement || doc.documentElement.matches(':fullscreen') || doc.defaultView.matchMedia('(min-width: 1281px) and (min-height: 740px)').matches) {
              // Fullscreen dimensions are measured by the workbench synchronizer.
              return;
            }
            const height = scene.getBoundingClientRect().height;
            if (!height) return;
            rightPanel.style.setProperty('box-sizing', 'border-box', 'important');
            rightPanel.style.setProperty('height', `${height}px`, 'important');
            rightPanel.style.setProperty('min-height', `${height}px`, 'important');
          };

          requestAnimationFrame(sync);
          if (doc.defaultView?.ResizeObserver) {
            const observerKey = '__studioSidePanelHeightObserver';
            doc.defaultView[observerKey]?.disconnect();
            doc.defaultView[observerKey] = new doc.defaultView.ResizeObserver(sync);
            doc.defaultView[observerKey].observe(scene);
          }
          const resizeKey = '__studioSidePanelHeightResizeHandler';
          if (doc.defaultView[resizeKey]) {
            doc.defaultView.removeEventListener('resize', doc.defaultView[resizeKey]);
          }
          doc.defaultView[resizeKey] = sync;
          doc.defaultView.addEventListener('resize', sync);
        })();
      </script>
    """
    try:
        st.html(script, unsafe_allow_javascript=True)
    except TypeError:
        components.html(script, height=0)


def _sync_studio_coauthor_workspace_layout():
    """Size Studio's existing Co-Author frame, then use Blueprint's grid."""
    script = r"""
      <script>
        (() => {
          const doc = window.parent.document;
          const win = doc.defaultView;
          const previous = win.__studioCoauthorLayout;
          previous?.observer.disconnect();
          previous?.mutations.disconnect();
          if (previous) win.removeEventListener('resize', previous.schedule);
          let pending = false;
          let observed = [];
          const set = (node, key, value) => {
            if (node.style.getPropertyValue(key) !== value ||
                node.style.getPropertyPriority(key) !== 'important') {
              node.style.setProperty(key, value, 'important');
            }
          };
          const nodes = () => [
            doc.querySelector('.st-key-studio_scene_workspace'),
            doc.querySelector('.st-key-studio_coauthor_frame'),
            doc.querySelector('.st-key-fable-coauthor-workspace-studio-main')
          ];
          const sync = () => {
            pending = false;
            const [scene, frame, workspace] = nodes();
            if (!scene || !frame || !workspace || !frame.contains(workspace)) return;
            const header = frame.querySelector('.fable-coauthor-heading--bios');
            if (!header) return;
            if (observed.some((node, i) => node !== [scene, frame, workspace, header][i]) || !observed.length) {
              observer.disconnect();
              observed = [scene, frame, workspace, header];
              observed.forEach(node => observer.observe(node));
            }
            const narrow = win.matchMedia('(max-width: 1280px)').matches;
            const height = narrow ? 570 : Math.round(scene.getBoundingClientRect().height);
            if (height < 240) return;
            // Scene is the height reference; never measure a collapsed Co-Author.
            set(frame, 'position', 'relative');
            set(frame, 'height', `${height}px`);
            set(frame, 'min-height', `${height}px`);
            set(frame, 'max-height', `${height}px`);
            set(frame, 'flex', `0 0 ${height}px`);
            for (let parent = workspace.parentElement; parent && parent !== frame; parent = parent.parentElement) {
              set(parent, 'position', 'static');
              set(parent, 'overflow', 'visible');
            }
            const top = Math.round(header.getBoundingClientRect().bottom - frame.getBoundingClientRect().top - frame.clientTop + 16);
            set(workspace, 'position', 'absolute');
            set(workspace, 'top', `${Math.max(0, top)}px`);
            set(workspace, 'left', '0');
            set(workspace, 'right', '0');
            set(workspace, 'bottom', '0');
            set(workspace, 'height', 'auto');
            set(workspace, 'min-height', '0');
            set(workspace, 'max-height', 'none');
            set(workspace, 'width', 'auto');
          };
          const schedule = () => {
            if (pending) return;
            pending = true;
            win.requestAnimationFrame(sync);
          };
          const observer = new win.ResizeObserver(schedule);
          const mutations = new win.MutationObserver(() => {
            const current = nodes();
            if (current.some((node, i) => node !== observed[i])) schedule();
          });
          mutations.observe(doc.body, {childList: true, subtree: true});
          win.addEventListener('resize', schedule, {passive: true});
          win.__studioCoauthorLayout = {observer, mutations, schedule};
          schedule();
        })();
      </script>
    """
    try:
        st.html(script, unsafe_allow_javascript=True)
    except TypeError as error:
        if "unsafe_allow_javascript" not in str(error):
            raise
        components.html(script, width=1, height=0, scrolling=False)


def _sync_studio_scene_panel_to_coauthor():
    """Shorten the scene workspace to the Co-Author frame's measured bounds."""
    script = r"""
      <script>
        (() => {
          let doc;
          try { doc = window.parent.document; }
          catch (error) { doc = document; }
          const appWindow = doc.defaultView || window;
          const coauthor = doc.querySelector('.st-key-studio_coauthor_frame');
          const scene = doc.querySelector('.st-key-studio_scene_workspace');
          if (!coauthor || !scene) return;

          const clearSizing = () => {
            ['box-sizing', 'height', 'min-height', 'max-height', 'transform'].forEach(
              (property) => scene.style.removeProperty(property)
            );
            delete scene.dataset.studioCoauthorBottomShift;
          };
          const sync = () => {
            if (!coauthor.isConnected || !scene.isConnected) return;
            if (
              appWindow.matchMedia('(max-width: 1280px)').matches
              || doc.fullscreenElement
              || doc.documentElement.matches(':fullscreen')
              || appWindow.matchMedia('(min-width: 1281px) and (min-height: 740px)').matches
            ) {
              clearSizing();
              return;
            }
            const coauthorRect = coauthor.getBoundingClientRect();
            const previousShift = Number(scene.dataset.studioCoauthorBottomShift || 0);
            const sceneTop = scene.getBoundingClientRect().top - previousShift;
            const targetTop = coauthorRect.top;
            const targetBottom = coauthorRect.bottom;
            const targetHeight = Math.round(targetBottom - targetTop);
            if (!targetHeight) return;
            const nextShift = Math.round(targetTop - sceneTop);
            scene.style.setProperty('box-sizing', 'border-box', 'important');
            scene.style.setProperty('height', `${targetHeight}px`, 'important');
            scene.style.setProperty('min-height', `${targetHeight}px`, 'important');
            if (nextShift) {
              scene.style.setProperty('transform', `translateY(${nextShift}px)`, 'important');
            } else {
              scene.style.removeProperty('transform');
            }
            scene.dataset.studioCoauthorBottomShift = String(nextShift);
          };

          let scheduledFrame = null;
          const scheduleSync = () => {
            if (scheduledFrame !== null) appWindow.cancelAnimationFrame(scheduledFrame);
            scheduledFrame = appWindow.requestAnimationFrame(() => {
              scheduledFrame = null;
              sync();
            });
          };
          appWindow.__studioPanelBottomObserver?.disconnect();
          if (appWindow.ResizeObserver) {
            const observer = new appWindow.ResizeObserver(scheduleSync);
            appWindow.__studioPanelBottomObserver = observer;
            [coauthor, scene].forEach((element) => observer.observe(element));
          }
          if (appWindow.__studioPanelBottomResize) {
            appWindow.removeEventListener('resize', appWindow.__studioPanelBottomResize);
          }
          appWindow.__studioPanelBottomResize = scheduleSync;
          appWindow.addEventListener('resize', scheduleSync, { passive: true });
          appWindow.requestAnimationFrame(() => appWindow.requestAnimationFrame(scheduleSync));
          appWindow.setTimeout(scheduleSync, 160);
          appWindow.setTimeout(scheduleSync, 480);
        })();
      </script>
    """
    try:
        st.html(script, unsafe_allow_javascript=True)
    except TypeError as error:
        if "unsafe_allow_javascript" not in str(error):
            raise
        components.html(script, width=1, height=0, scrolling=False)


def _sync_studio_scene_panel_to_image():
    """Size the scene card from its image and auto-scroll when dialogue grows."""
    script = r"""
      <script>
        (() => {
          let doc;
          try { doc = window.parent.document; }
          catch (error) { doc = document; }
          const appWindow = doc.defaultView || window;
          let scene;
          let sceneHeadingContainer;
          let sceneToolbarControls;
          let coauthor;
          let image;
          let sceneContentRow;
          let narrative;
          let narrativeViewport;
          let narrativeColumn;
          const resolveElements = () => {
            // Streamlit may replace the scene row on every widget interaction.
            // Always bind measurements to the currently rendered nodes.
            scene = doc.querySelector('.st-key-studio_scene_workspace');
            // The scene heading is now inside the toolbar. Never use the
            // DIALOGUE heading as the scene spacing anchor.
            sceneHeadingContainer = scene?.querySelector(
              '.studio-section-heading:not(.st-key-studio_scene_narrative *)'
            )?.closest('[data-testid="stElementContainer"]') || null;
            const dialogueHeading = scene?.querySelector(
              '.st-key-studio_scene_narrative [data-studio-dialogue-heading]'
            )?.closest('[data-testid="stElementContainer"]');
            dialogueHeading?.style.removeProperty('margin-top');
            sceneToolbarControls = scene?.querySelector(
              '.st-key-studio_scene_toolbar [data-testid="stHorizontalBlock"]'
            );
            coauthor = doc.querySelector('.st-key-studio_coauthor_frame');
            image = scene?.querySelector(
              '.st-key-studio_illustration_selection_control [data-testid="stButton"] button'
            );
            sceneContentRow = image?.closest('[data-testid="stHorizontalBlock"]');
            narrative = scene?.querySelector('.st-key-studio_scene_narrative');
            narrativeViewport = narrative?.querySelector(
              ':scope > [data-testid="stVerticalBlock"]'
            ) || narrative;
            // Streamlit renders this parent with the `.stColumn` class; the
            // `data-testid="column"` selector does not match the live DOM.
            narrativeColumn = narrative?.closest(
              '[data-testid="column"], [data-testid="stColumn"], .stColumn'
            );
            return Boolean(scene && narrative && narrativeViewport);
          };
          const clearLegacySceneContentRowShift = () => {
            if (!sceneContentRow?.isConnected) return;
            if (sceneContentRow.dataset.studioBottomAlignCaptured === 'true') {
              const originalTranslate =
                sceneContentRow.dataset.studioBottomAlignTranslateValue || '';
              const originalPriority =
                sceneContentRow.dataset.studioBottomAlignTranslatePriority || '';
              if (originalTranslate) {
                sceneContentRow.style.setProperty(
                  'translate',
                  originalTranslate,
                  originalPriority
                );
              } else {
                sceneContentRow.style.removeProperty('translate');
              }
              delete sceneContentRow.dataset.studioBottomAlignCaptured;
              delete sceneContentRow.dataset.studioBottomAlignTranslateValue;
              delete sceneContentRow.dataset.studioBottomAlignTranslatePriority;
            }
            delete sceneContentRow.dataset.studioBottomAlignShift;
          };

          const clearSceneSizing = () => {
            clearLegacySceneContentRowShift();
            ['box-sizing', 'height', 'min-height', 'max-height', 'transform', 'overflow']
              .forEach((property) => scene.style.removeProperty(property));
            delete scene.dataset.studioImagePanelShift;
            delete scene.dataset.studioCoauthorBottomShift;
          };
          const updateNarrativeScrollMode = () => {
            // Let the browser determine whether the bounded viewport overflows.
            narrativeViewport.style.setProperty('overflow-y', 'auto', 'important');
            narrativeViewport.style.setProperty('overflow-anchor', 'none', 'important');
          };
          const setNarrativeFallback = () => {
            if (narrativeColumn?.isConnected) {
              [
                'box-sizing', 'height', 'min-height', 'max-height',
                'overflow', 'position', 'clip-path'
              ].forEach((property) => narrativeColumn.style.removeProperty(property));
            }
            [
              'box-sizing', 'height', 'min-height', 'max-height', 'overflow-x',
              'overflow-y', 'flex', 'position', 'top', 'right', 'bottom',
              'left', 'width', 'transform'
            ]
              .forEach((property) => narrative.style.removeProperty(property));
            const fallbackHeight = 'min(65vh, 520px)';
            narrative.style.setProperty('height', fallbackHeight, 'important');
            narrative.style.setProperty('max-height', fallbackHeight, 'important');
            narrative.style.setProperty('overflow', 'hidden', 'important');
            narrativeViewport.style.setProperty('box-sizing', 'border-box', 'important');
            narrativeViewport.style.setProperty('position', 'relative', 'important');
            ['top', 'right', 'bottom', 'left'].forEach((property) =>
              narrativeViewport.style.removeProperty(property)
            );
            narrativeViewport.style.setProperty('height', '100%', 'important');
            narrativeViewport.style.setProperty('min-height', '0', 'important');
            narrativeViewport.style.setProperty('max-height', '100%', 'important');
            narrativeViewport.style.setProperty('overflow-x', 'hidden', 'important');
            updateNarrativeScrollMode();
            narrativeViewport.style.removeProperty('clip-path');
          };
          const setNarrativeBounds = (imageRect) => {
            if (!narrativeColumn?.isConnected) return;
            // Restore the column's natural layout; only the dialogue viewport
            // itself is bounded to the illustration.
            [
              'box-sizing', 'height', 'min-height', 'max-height', 'overflow'
            ].forEach((property) => narrativeColumn.style.removeProperty(property));
            narrativeColumn.style.setProperty('position', 'relative', 'important');
            narrativeColumn.style.setProperty('overflow', 'visible', 'important');
            const columnRect = narrativeColumn.getBoundingClientRect();
            if (imageRect.bottom <= columnRect.top) {
              setNarrativeFallback();
              return;
            }
            const bottomClip = columnRect.bottom - imageRect.bottom;
            narrativeColumn.style.setProperty(
              'clip-path',
              `inset(0px 0px ${bottomClip}px 0px)`,
              'important'
            );
            const top = imageRect.top - columnRect.top;
            let narrativeHeight = Math.max(1, imageRect.height);
            narrative.style.setProperty('position', 'absolute', 'important');
            narrative.style.setProperty('top', `${top}px`, 'important');
            narrative.style.setProperty('right', '0', 'important');
            narrative.style.setProperty('bottom', 'auto', 'important');
            narrative.style.setProperty('left', '0', 'important');
            narrative.style.setProperty('width', 'auto', 'important');
            narrative.style.setProperty('margin', '0', 'important');
            narrative.style.setProperty('box-sizing', 'border-box', 'important');
            narrative.style.removeProperty('transform');
            narrative.style.setProperty('height', `${narrativeHeight}px`, 'important');
            narrative.style.setProperty('min-height', '0', 'important');
            narrative.style.setProperty('max-height', 'none', 'important');
            narrative.style.setProperty('flex', 'none', 'important');
            narrative.style.setProperty('padding', '0', 'important');
            narrative.style.setProperty('overflow', 'hidden', 'important');
            narrativeViewport.style.setProperty('box-sizing', 'border-box', 'important');
            narrativeViewport.style.setProperty('position', 'relative', 'important');
            ['top', 'right', 'bottom', 'left'].forEach((property) =>
              narrativeViewport.style.removeProperty(property)
            );
            narrativeViewport.style.setProperty('width', '100%', 'important');
            narrativeViewport.style.setProperty('height', '100%', 'important');
            narrativeViewport.style.setProperty('min-height', '0', 'important');
            narrativeViewport.style.setProperty('max-height', '100%', 'important');
            narrativeViewport.style.setProperty('flex', 'none', 'important');
            narrativeViewport.style.setProperty('overflow-x', 'hidden', 'important');
            narrativeViewport.style.removeProperty('clip-path');

            // Keep the measured top fixed and correct only the lower edge.
            for (let pass = 0; pass < 2; pass += 1) {
              const bottomCorrection = imageRect.bottom
                - narrative.getBoundingClientRect().bottom;
              if (Math.abs(bottomCorrection) < 0.25) break;
              narrativeHeight = Math.max(
                1,
                narrativeHeight + bottomCorrection
              );
              narrative.style.setProperty(
                'height',
                `${narrativeHeight}px`,
                'important'
              );
            }
            updateNarrativeScrollMode();
          };

          // Retire the earlier co-author-height synchronizer if this page hot-reloads.
          appWindow.__studioPanelBottomObserver?.disconnect();
          if (appWindow.__studioPanelBottomResize) {
            appWindow.removeEventListener('resize', appWindow.__studioPanelBottomResize);
            delete appWindow.__studioPanelBottomResize;
          }

          // Manual scrolling must not compete with layout synchronization.
          // Reset only when the user actually switches to another scene.
          const updateDialogueScrollState = () => {
            const marker = narrative?.querySelector('.studio-dialogue-scroll-end');
            if (!marker) return;
            const sceneId = marker.dataset.sceneId || '';
            if (!sceneId) return;
            const previousSceneId = appWindow.__studioActiveDialogueScene;
            appWindow.__studioActiveDialogueScene = sceneId;
            if (previousSceneId && previousSceneId !== sceneId) {
              narrativeViewport.scrollTop = 0;
            }
          };

          let resizeObserver = null;
          let observedImage = null;
          let observedCoauthor = null;
          const refreshResizeTargets = () => {
            if (!resizeObserver
                || (observedImage === image && observedCoauthor === coauthor)) return;
            resizeObserver.disconnect();
            observedImage = image;
            observedCoauthor = coauthor;
            [image, coauthor].filter(Boolean).forEach((element) => {
              if (element.isConnected) resizeObserver.observe(element);
            });
          };

          const sync = () => {
            if (!resolveElements()) return;
            refreshResizeTargets();
            updateDialogueScrollState();
            // Clear any translate left by the previous bottom-align script.
            clearLegacySceneContentRowShift();
            if (sceneHeadingContainer?.isConnected) {
              const canBalanceSceneSpacing = appWindow.matchMedia('(min-width: 761px)').matches
                && sceneToolbarControls?.isConnected
                && image?.isConnected
                && sceneContentRow?.isConnected;
              if (!canBalanceSceneSpacing) {
                sceneHeadingContainer.style.removeProperty('margin-top');
              } else {
                const panelRect = scene.getBoundingClientRect();
                const toolbarRect = sceneToolbarControls.getBoundingClientRect();
                let contentRowTop = sceneContentRow.getBoundingClientRect().top;
                const panelStyle = appWindow.getComputedStyle(scene);
                const borderTop = Number.parseFloat(panelStyle.borderTopWidth || '0') || 0;
                const borderBottom = Number.parseFloat(panelStyle.borderBottomWidth || '0') || 0;
                // Balance against the entire navigation strip (both arrows),
                // not only the centered chapter title. Then use at most half
                // of the extra bottom clearance, capped at 10px, to lower the
                // section heading and the two content columns together.
                const topGap = toolbarRect.top - panelRect.top - borderTop;
                const bottomGap = panelRect.bottom - borderBottom
                  - sceneContentRow.getBoundingClientRect().bottom;
                const lowerBias = Math.max(
                  0,
                  Math.min(10, Math.round((bottomGap - topGap) / 2))
                );
                const desiredContentGap = topGap + lowerBias;
                let currentMargin = Number.parseFloat(
                  appWindow.getComputedStyle(sceneHeadingContainer).marginTop || '0'
                ) || 0;
                for (let pass = 0; pass < 2; pass += 1) {
                  const contentGap = contentRowTop - toolbarRect.bottom;
                  const correction = desiredContentGap - contentGap;
                  if (Math.abs(correction) <= 0.5) break;
                  const nextMargin = Math.max(
                    -96,
                    Math.min(48, currentMargin + correction)
                  );
                  if (Math.abs(nextMargin - currentMargin) <= 0.5) break;
                  sceneHeadingContainer.style.setProperty(
                    'margin-top',
                    `${Math.round(nextMargin)}px`,
                    'important'
                  );
                  currentMargin = nextMargin;
                  contentRowTop = sceneContentRow.getBoundingClientRect().top;
                }
              }
            }
            if (appWindow.matchMedia('(max-width: 1280px)').matches) {
              clearSceneSizing();
              const imageRect = image?.isConnected
                ? image.getBoundingClientRect()
                : null;
              if (imageRect?.height > 0) {
                setNarrativeBounds(image.getBoundingClientRect());
              }
              else setNarrativeFallback();
              return;
            }
            if (doc.fullscreenElement || doc.documentElement.matches(':fullscreen') || doc.defaultView.matchMedia('(min-width: 1281px) and (min-height: 740px)').matches) {
              // The fullscreen workbench owns the outer panel bounds. Keep this
              // helper focused on sizing the narrative scroll area to the image.
              if (!image || !image.isConnected) {
                setNarrativeFallback();
                  return;
              }
              const imageRect = image.getBoundingClientRect();
              if (imageRect.height > 0) setNarrativeBounds(imageRect);
              return;
            }
            if (!image || !image.isConnected) {
              clearSceneSizing();
              setNarrativeFallback();
              return;
            }

            const sceneRect = scene.getBoundingClientRect();
            const imageRect = image.getBoundingClientRect();
            if (!sceneRect.height || !imageRect.height) return;

            const sceneStyle = appWindow.getComputedStyle(scene);
            const paddingBottom = Number.parseFloat(sceneStyle.paddingBottom || '0') || 0;
            const borderBottom = Number.parseFloat(sceneStyle.borderBottomWidth || '0') || 0;
            const imageBasedHeight = Math.round(
              imageRect.bottom - sceneRect.top + paddingBottom + borderBottom
            );

            const previousShift = Number(scene.dataset.studioImagePanelShift || 0);
            const sceneBaseTop = sceneRect.top - previousShift;
            const coauthorRect = coauthor && coauthor.isConnected
              ? coauthor.getBoundingClientRect()
              : null;
            const targetTop = coauthorRect && coauthorRect.height
              ? coauthorRect.top
              : sceneRect.top;
            // In windowed mode the illustration defines the scene card's
            // height. The page itself scrolls instead of stretching panels
            // down to the viewport's bottom edge.
            const panelHeight = imageBasedHeight;
            if (panelHeight <= 0) return;

            const nextShift = Math.round(targetTop - sceneBaseTop);

            scene.style.setProperty('box-sizing', 'border-box', 'important');
            scene.style.setProperty('height', String(panelHeight) + 'px', 'important');
            scene.style.setProperty('min-height', String(panelHeight) + 'px', 'important');
            scene.style.setProperty('max-height', String(panelHeight) + 'px', 'important');
            scene.style.setProperty('overflow', 'hidden', 'important');
            if (nextShift) {
              scene.style.setProperty(
                'transform',
                'translateY(' + nextShift + 'px)',
                'important'
              );
            } else {
              scene.style.removeProperty('transform');
            }
            scene.dataset.studioImagePanelShift = String(nextShift);

            // Keep the content row at its natural top position. Only adjust
            // the dialogue viewport to the illustration's measured bounds.
            setNarrativeBounds(image.getBoundingClientRect());
          };

          let scheduledFrame = null;
          const scheduleSync = () => {
            if (scheduledFrame !== null) appWindow.cancelAnimationFrame(scheduledFrame);
            scheduledFrame = appWindow.requestAnimationFrame(() => {
              scheduledFrame = null;
              sync();
            });
          };
          const scheduleResizeSync = () => {
            scheduleSync();
          };

          appWindow.__studioSceneImageLayoutObserver?.disconnect();
          if (appWindow.ResizeObserver) {
            resizeObserver = new appWindow.ResizeObserver(scheduleSync);
            appWindow.__studioSceneImageLayoutObserver = resizeObserver;
            refreshResizeTargets();
          }
          appWindow.__studioSceneImageMutationObserver?.disconnect();
          if (appWindow.MutationObserver && doc.body) {
            const mutationObserver = new appWindow.MutationObserver(() => {
              const previous = [scene, sceneHeadingContainer, sceneToolbarControls,
                coauthor, image, sceneContentRow, narrative, narrativeViewport,
                narrativeColumn];
              if (!resolveElements()) return;
              const current = [scene, sceneHeadingContainer, sceneToolbarControls,
                coauthor, image, sceneContentRow, narrative, narrativeViewport,
                narrativeColumn];
              // Text animation and dialogue selection must not resize the scroll area.
              if (!current.some((element, index) => element !== previous[index])) return;
              refreshResizeTargets();
              scheduleSync();
            });
            appWindow.__studioSceneImageMutationObserver = mutationObserver;
            mutationObserver.observe(doc.body, {
              childList: true,
              subtree: true
            });
          }
          if (appWindow.__studioSceneImageLayoutResize) {
            appWindow.removeEventListener('resize', appWindow.__studioSceneImageLayoutResize);
          }
          appWindow.__studioSceneImageLayoutResize = scheduleResizeSync;
          appWindow.addEventListener('resize', scheduleResizeSync, { passive: true });
          image?.addEventListener('load', scheduleSync, { once: true });
          appWindow.requestAnimationFrame(() =>
            appWindow.requestAnimationFrame(scheduleSync)
          );
          appWindow.setTimeout(scheduleSync, 120);
          appWindow.setTimeout(scheduleSync, 400);
        })();
      </script>
    """
    try:
        st.html(script, unsafe_allow_javascript=True)
    except TypeError as error:
        if "unsafe_allow_javascript" not in str(error):
            raise
        components.html(script, width=1, height=0, scrolling=False)


def _sync_studio_structure_panel_to_scene():
    """Match Story Structure's height to the content-sized scene in window mode."""
    script = r"""
      <script>
        (() => {
          let doc;
          try { doc = window.parent.document; }
          catch (error) { doc = document; }
          const appWindow = doc.defaultView || window;
          const structure = doc.querySelector('.st-key-studio_story_structure');
          const scene = doc.querySelector('.st-key-studio_scene_workspace');
          if (!structure || !scene) return;

          const sync = () => {
            if (!structure.isConnected || !scene.isConnected) return;
            if (doc.fullscreenElement || doc.documentElement.matches(':fullscreen') || doc.defaultView.matchMedia('(min-width: 1281px) and (min-height: 740px)').matches) return;
            const height = Math.round(scene.getBoundingClientRect().height);
            if (!height) return;
            structure.style.removeProperty('transform');
            structure.style.setProperty('box-sizing', 'border-box', 'important');
            structure.style.setProperty('height', `${height}px`, 'important');
            structure.style.setProperty('min-height', `${height}px`, 'important');
            structure.style.setProperty('max-height', `${height}px`, 'important');
            delete structure.dataset.studioScenePanelShift;
            delete structure.dataset.studioCoauthorBottomShift;
          };

          let scheduledFrame = null;
          const scheduleSync = () => {
            if (scheduledFrame !== null) appWindow.cancelAnimationFrame(scheduledFrame);
            scheduledFrame = appWindow.requestAnimationFrame(() => {
              scheduledFrame = null;
              sync();
            });
          };
          appWindow.__studioStructurePanelObserver?.disconnect();
          if (appWindow.ResizeObserver) {
            const observer = new appWindow.ResizeObserver(scheduleSync);
            appWindow.__studioStructurePanelObserver = observer;
            [structure, scene].forEach((element) => observer.observe(element));
          }
          if (appWindow.__studioStructurePanelResize) {
            appWindow.removeEventListener('resize', appWindow.__studioStructurePanelResize);
          }
          appWindow.__studioStructurePanelResize = scheduleSync;
          appWindow.addEventListener('resize', scheduleSync, { passive: true });
          appWindow.requestAnimationFrame(() => appWindow.requestAnimationFrame(scheduleSync));
          appWindow.setTimeout(scheduleSync, 220);
          appWindow.setTimeout(scheduleSync, 620);
        })();
      </script>
    """
    try:
        st.html(script, unsafe_allow_javascript=True)
    except TypeError as error:
        if "unsafe_allow_javascript" not in str(error):
            raise
        components.html(script, width=1, height=0, scrolling=False)


def _sync_studio_viewport_workbench_height():
    """Size the desktop Studio panels to the shared viewport bottom margin."""
    script = r"""
      <script>
        (() => {
          let doc;
          try { doc = window.parent.document; }
          catch (error) { doc = document; }
          const appWindow = doc.defaultView || window;
          const selectors = {
            workspace: '.st-key-studio_workspace',
            workbench: '.st-key-studio_workbench',
            panels: [
              '.st-key-studio_story_structure',
              '.st-key-studio_scene_workspace',
              '.st-key-studio_right_panel'
            ]
          };
          const stateKey = '__studioFullscreenWorkbenchState';
          const state = appWindow[stateKey] || (appWindow[stateKey] = {
            snapshots: new Map(),
            targets: new Set(),
            observer: null,
            resizeHandler: null,
            fullscreenHandler: null,
            frame: null
          });
          state.observer?.disconnect();
          if (state.resizeHandler) {
            appWindow.removeEventListener('resize', state.resizeHandler);
          }
          if (state.fullscreenHandler) {
            doc.removeEventListener('fullscreenchange', state.fullscreenHandler);
          }

          const properties = [
            'height', 'min-height', 'max-height', 'box-sizing', 'display',
            'flex', 'flex-direction', 'align-items', 'overflow'
          ];
          const capture = (element) => {
            if (!state.snapshots.has(element)) {
              const original = {};
              properties.forEach((property) => {
                original[property] = {
                  value: element.style.getPropertyValue(property),
                  priority: element.style.getPropertyPriority(property)
                };
              });
              state.snapshots.set(element, original);
            }
            state.targets.add(element);
          };
          const setStyles = (element, values) => {
            if (!element) return;
            capture(element);
            Object.entries(values).forEach(([property, value]) => {
              if (element.style.getPropertyValue(property) !== value
                  || element.style.getPropertyPriority(property) !== 'important') {
                element.style.setProperty(property, value, 'important');
              }
            });
          };
          const restore = () => {
            state.snapshots.forEach((original, element) => {
              properties.forEach((property) => {
                const saved = original[property];
                if (saved.value) {
                  element.style.setProperty(property, saved.value, saved.priority);
                } else {
                  element.style.removeProperty(property);
                }
              });
            });
            state.snapshots.clear();
            state.targets.clear();
          };
          const fitInViewport = () => appWindow.matchMedia('(min-width: 1281px)').matches && (
            doc.fullscreenElement
            || doc.documentElement.matches(':fullscreen')
            || appWindow.matchMedia('(min-height: 740px)').matches
          );

          const sync = () => {
            state.frame = null;
            if (!fitInViewport()) {
              restore();
              return;
            }
            const workspace = doc.querySelector(selectors.workspace);
            const workbench = doc.querySelector(selectors.workbench);
            const row = workbench && Array.from(
              workbench.querySelectorAll('[data-testid="stHorizontalBlock"]')
            ).find((element) => element.querySelector('.st-key-studio_story_structure'));
            const panels = selectors.panels
              .map((selector) => doc.querySelector(selector))
              .filter(Boolean);
            if (!workspace || !workbench || !row || panels.length !== 3) return;
            const rightPanel = panels.find((panel) =>
              panel.matches('.st-key-studio_right_panel')
            );
            const coauthorFrame = rightPanel?.querySelector(
              '.st-key-studio_coauthor_frame'
            );

            const rowTop = row.getBoundingClientRect().top;
            if (!Number.isFinite(rowTop) || rowTop <= 0) return;
            const workspaceStyle = appWindow.getComputedStyle(workspace);
            const bottomGap = Number.parseFloat(workspaceStyle.getPropertyValue('--fable-stage-bottom-gap'));
            const viewportHeight = appWindow.innerHeight - rowTop - bottomGap;
            const panelHeight = viewportHeight;
            if (panelHeight < 240) return;
            const height = `${panelHeight}px`;
            const fillHeight = {
              height,
              'min-height': '0px',
              'max-height': height,
              'box-sizing': 'border-box'
            };

            // Fit the outer cards to the viewport's safe bottom margin.
            setStyles(workbench, { ...fillHeight, overflow: 'visible' });
            setStyles(row, { ...fillHeight, display: 'flex', 'align-items': 'stretch' });

            panels.forEach((panel) => {
              const column = panel.closest('[data-testid="stColumn"], [data-testid="column"]');
              if (column) {
                setStyles(column, {
                  ...fillHeight,
                  display: 'flex',
                  'flex-direction': 'column',
                  'align-items': 'stretch'
                });
                let ancestor = panel.parentElement;
                while (ancestor && ancestor !== column) {
                  setStyles(ancestor, {
                    ...fillHeight,
                    display: 'flex',
                    'flex-direction': 'column',
                    flex: '1 1 0%',
                    overflow: 'visible'
                  });
                  ancestor = ancestor.parentElement;
                }
              }
              const panelOverflow = panel.matches('.st-key-studio_story_structure')
                ? 'visible'
                : 'hidden';
              setStyles(panel, {
                ...fillHeight,
                display: 'flex',
                'flex-direction': 'column',
                flex: `0 0 ${height}`,
                overflow: panelOverflow
              });
              const innerBlock = panel.querySelector(
                ':scope > [data-testid="stVerticalBlock"]'
              );
              if (innerBlock) {
                setStyles(innerBlock, {
                  ...fillHeight,
                  display: 'flex',
                  'flex-direction': 'column',
                  flex: '1 1 0%',
                  overflow: panelOverflow
                });
              }
            });

            if (rightPanel && coauthorFrame) {
              const frameTop = coauthorFrame.getBoundingClientRect().top;
              const targetBottom = rowTop + panelHeight;
              const frameHeight = Math.max(0, Math.floor(targetBottom - frameTop));
              if (frameHeight > 0) {
                const frameSize = `${frameHeight}px`;
                setStyles(coauthorFrame, {
                  height: frameSize,
                  'min-height': '0px',
                  'max-height': frameSize,
                  'box-sizing': 'border-box',
                  display: 'flex',
                  'flex-direction': 'column',
                  flex: `0 0 ${frameSize}`,
                  overflow: 'hidden'
                });
                const coauthorInnerBlock = coauthorFrame.querySelector(
                  ':scope > [data-testid="stVerticalBlock"]'
                );
                if (coauthorInnerBlock) {
                  setStyles(coauthorInnerBlock, {
                    height: '100%',
                    'min-height': '0px',
                    'max-height': '100%',
                    'box-sizing': 'border-box',
                    display: 'flex',
                    'flex-direction': 'column',
                    flex: '1 1 0%',
                    overflow: 'hidden'
                  });
                }
              }
            }
          };
          const schedule = () => {
            if (state.frame !== null) appWindow.cancelAnimationFrame(state.frame);
            state.frame = appWindow.requestAnimationFrame(sync);
          };

          state.resizeHandler = schedule;
          state.fullscreenHandler = schedule;
          appWindow.addEventListener('resize', schedule, { passive: true });
          doc.addEventListener('fullscreenchange', schedule);
          state.observer = new appWindow.ResizeObserver(schedule);
          [
            doc.querySelector(selectors.workspace),
            doc.querySelector(selectors.workbench),
            ...Array.from(
              (doc.querySelector(selectors.workbench) || doc).querySelectorAll(
                '[data-testid="stHorizontalBlock"]'
              )
            ).filter((element) => element.querySelector('.st-key-studio_story_structure')),
            ...selectors.panels.map((selector) => doc.querySelector(selector)),
            doc.querySelector('.st-key-studio_coauthor_frame')
          ].filter(Boolean).forEach((element) => state.observer.observe(element));
          appWindow.requestAnimationFrame(() => appWindow.requestAnimationFrame(sync));
          appWindow.setTimeout(schedule, 180);
          appWindow.setTimeout(schedule, 520);
        })();
      </script>
    """
    try:
        st.html(script, unsafe_allow_javascript=True)
    except TypeError as error:
        if "unsafe_allow_javascript" not in str(error):
            raise
        components.html(script, width=1, height=0, scrolling=False)


def _sync_studio_structure_navigation_labels():
    """Enable delayed marquee scrolling only for labels that do not fit."""
    script = r"""
      <script>
        (() => {
          let doc;
          try { doc = window.parent.document; }
          catch (error) { doc = document; }
          const appWindow = doc.defaultView || window;
          const navigation = doc.querySelector('.st-key-studio_structure_navigation');
          if (!navigation || !appWindow.ResizeObserver || !appWindow.MutationObserver) return;

          const selector = [
            '[class*="st-key-studio_chapter_toggle_"] [data-testid="stButton"] button',
            '[class*="st-key-studio_scene_toggle_"] [data-testid="stButton"] button',
            '[class*="st-key-studio_element_select_"] [data-testid="stButton"] button'
          ].join(',');
          const observedLabels = new WeakSet();
          const pendingMarqueeTimers = new WeakMap();
          let scheduledFrame = null;

          const updateButton = (button) => {
            const label = button.querySelector('[data-testid="stMarkdownContainer"]');
            if (!label) return;
            const text = label.querySelector('p') || label;
            const availableWidth = label.clientWidth;
            const overflow = Math.ceil(Math.max(
              text.scrollWidth - availableWidth,
              label.scrollWidth - availableWidth,
              text.getBoundingClientRect().width - availableWidth
            ));
            if (overflow > 8) {
              button.classList.add('studio-nav-marquee');
              button.style.setProperty('--studio-nav-marquee-offset', `${-overflow}px`);
              button.style.setProperty(
                '--studio-nav-marquee-duration',
                `${Math.min(8, Math.max(2.8, overflow / 24))}s`
              );
            } else {
              button.classList.remove('studio-nav-marquee');
              button.style.removeProperty('--studio-nav-marquee-offset');
              button.style.removeProperty('--studio-nav-marquee-duration');
            }
            if (!observedLabels.has(label)) {
              resizeObserver.observe(label);
              observedLabels.add(label);
            }
          };

          const updateLabels = () => {
            navigation.querySelectorAll(selector).forEach((button) => {
              updateButton(button);
            });
          };

          const handlePointerOver = (event) => {
            const button = event.target instanceof appWindow.Element
              ? event.target.closest(selector)
              : null;
            if (!button || pendingMarqueeTimers.has(button)) return;
            if (event.relatedTarget instanceof appWindow.Node && button.contains(event.relatedTarget)) return;
            const timer = appWindow.setTimeout(() => {
              pendingMarqueeTimers.delete(button);
              updateButton(button);
            }, 500);
            pendingMarqueeTimers.set(button, timer);
          };

          const handlePointerOut = (event) => {
            const button = event.target instanceof appWindow.Element
              ? event.target.closest(selector)
              : null;
            if (!button || (event.relatedTarget instanceof appWindow.Node && button.contains(event.relatedTarget))) return;
            const timer = pendingMarqueeTimers.get(button);
            if (timer !== undefined) {
              appWindow.clearTimeout(timer);
              pendingMarqueeTimers.delete(button);
            }
          };

          const scheduleUpdate = () => {
            if (scheduledFrame !== null) appWindow.cancelAnimationFrame(scheduledFrame);
            scheduledFrame = appWindow.requestAnimationFrame(() => {
              scheduledFrame = null;
              updateLabels();
            });
          };

          appWindow.__studioNavigationMutationObserver?.disconnect();
          appWindow.__studioNavigationResizeObserver?.disconnect();
          if (appWindow.__studioNavigationResize) {
            appWindow.removeEventListener('resize', appWindow.__studioNavigationResize);
          }
          const resizeObserver = new appWindow.ResizeObserver(scheduleUpdate);
          appWindow.__studioNavigationResizeObserver = resizeObserver;
          resizeObserver.observe(navigation);

          const mutationObserver = new appWindow.MutationObserver(scheduleUpdate);
          appWindow.__studioNavigationMutationObserver = mutationObserver;
          mutationObserver.observe(navigation, {
            childList: true,
            subtree: true,
            characterData: true
          });

          if (appWindow.__studioNavigationPointerOver) {
            navigation.removeEventListener('pointerover', appWindow.__studioNavigationPointerOver);
          }
          if (appWindow.__studioNavigationPointerOut) {
            navigation.removeEventListener('pointerout', appWindow.__studioNavigationPointerOut);
          }
          appWindow.__studioNavigationPointerOver = handlePointerOver;
          appWindow.__studioNavigationPointerOut = handlePointerOut;
          navigation.addEventListener('pointerover', handlePointerOver);
          navigation.addEventListener('pointerout', handlePointerOut);

          appWindow.__studioNavigationResize = scheduleUpdate;
          appWindow.addEventListener('resize', scheduleUpdate, { passive: true });
          scheduleUpdate();
          appWindow.setTimeout(scheduleUpdate, 180);
          appWindow.setTimeout(scheduleUpdate, 500);
        })();
      </script>
    """
    try:
        st.html(script, unsafe_allow_javascript=True)
    except TypeError as error:
        if "unsafe_allow_javascript" not in str(error):
            raise
        components.html(script, width=1, height=0, scrolling=False)


def render_studio(services, user_id):
    """Render the three-panel Studio and initialize its story on first entry."""
    render_typography_system()
    _render_studio_styles()
    render_scrollbar_system(
        '.st-key-studio_scene_workspace',
        '.st-key-studio_scene_narrative',
        '.st-key-studio_scene_narrative > [data-testid="stVerticalBlock"]',
        '.st-key-studio_right_panel .fable-coauthor-bubble',
        '.st-key-studio_right_panel textarea',
    )

    project_id = st.session_state.get("concept_project_id")
    if project_id is None:
        _render_studio_header()
        with st.container(key="studio_error_state"):
            st.error("No active project was found. Return to Home and open a project first.")
        return

    try:
        project, story, revision = _initialize_or_load_story(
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
        st.session_state.pop("studio_illustration_preview_open", None)
        st.session_state.pop("studio_chapter_id", None)
        st.session_state.pop("studio_scene_id", None)
        st.session_state.pop("studio_chapter_picker", None)
        st.session_state.pop("studio_scene_picker", None)
        st.session_state.pop("_studio_active_chapter_id", None)
        st.session_state.pop("studio_structure_detail", None)
        st.session_state.pop("studio_structure_pending_action", None)
        st.session_state.pop("studio_selected_scene_element", None)
        st.session_state.pop("studio_coauthor_current_output", None)

    project_creation_service = services["project_creation_service"]
    story_repository = project_creation_service.story_repository
    st.session_state["studio_edit_revision"] = revision
    pending = st.session_state.get("studio_pending_dialogue_preview")
    if pending is not None:
        if pending.project_id != str(project_id) or pending.story_id != str(story.id) or pending.base_revision != revision:
            st.session_state.pop("studio_pending_dialogue_preview", None)
            st.warning("The story changed. Reopen the dialogue edit to create a new preview.")
        else:
            show_dialogue_preview(pending)
    chapters = story.chapters or []
    chapter, scene = _get_scene_selection(story)
    chapter_count = len(chapters)
    project_title = _studio_header_title(
        project=project,
        story=story,
        services=services,
        project_id=project_id,
        user_id=user_id,
    )

    _render_studio_header(chapter_count=chapter_count)

    with st.container(key="studio_workspace"):
        with st.container(key="studio_project_header"):
            st.markdown(
                f"""
                <div class="studio-project-header-content">
                    <div>
                        <div class="studio-eyebrow fable-section-label">STORYTELLING STUDIO · STEP THREE</div>
                        <div class="studio-project-title" style="position: relative;">{_safe_text(project_title)}<span class="fable-stage-subtitle" style="position: absolute; top: calc(100% + 6px); left: 0; display: block; font: 400 11px/1.4 Georgia, serif; color: rgba(224,214,196,.55); letter-spacing: normal; margin: 0; white-space: nowrap; pointer-events: none;">Bring your story to life.</span></div>
                    </div>
                    <div class="studio-project-status fable-section-label">
                        <span class="studio-project-status-dot"></span>
                        {_safe_text(project.status or "DRAFT").upper()}
                    </div>
                </div>
                """,
                unsafe_allow_html=True,
            )

        with st.container(key="studio_workbench"):
            structure_column, scene_column, right_column = st.columns(
                [0.88, 2.34, 1.16],
                gap="small",
            )
            with structure_column:
                _render_story_structure(
                    story,
                    chapter,
                    scene,
                )
            with scene_column:
                _render_scene_workspace(
                    story=story,
                    project_creation_service=project_creation_service,
                    chapter=chapter,
                    scene=scene,
                )
            with right_column:
                _render_right_panel(
                    story=story,
                    selected_scene=scene,
                    story_ai_service=services["blueprint_service"].story_ai_service,
                    project_id=project_id,
                )

    # Keep nonvisual layout helpers out of the document's scrollable flow.
    with st.container(key="studio_layout_helpers"):
        _render_studio_scene_transition()
        StoryNavigation.styles()
        _restore_previous_studio_scroll_lock()
        _sync_studio_side_panel_heights()
        _sync_studio_coauthor_workspace_layout()
        _sync_studio_scene_panel_to_image()
        _sync_studio_structure_panel_to_scene()
        # Navigation labels wrap naturally; no marquee observer is needed.
        _sync_studio_viewport_workbench_height()

    structure_feedback = st.session_state.pop("studio_structure_feedback", None)
    if structure_feedback:
        st.error(structure_feedback)

    pending_action = st.session_state.get("studio_structure_pending_action")
    if pending_action:
        if pending_action.get("revision") != revision:
            st.session_state.pop("studio_structure_pending_action", None)
            st.error("The story changed. Select the item again to reopen the form.")
        else:
            def save_edit(edited_story):
                story_repository.save_studio_edit(
                    edited_story, project.id, user_id, pending_action["revision"]
                )

            if pending_action.get("action") == "add":
                _show_structure_add_dialog(story, save_edit, pending_action)
            elif pending_action.get("action") == "delete":
                _show_structure_delete_dialog(story, save_edit, pending_action)
            elif pending_action.get("action") == "edit_dialogue":
                _show_dialogue_edit_dialog(story, save_edit, pending_action)
    elif st.session_state.get("studio_illustration_preview_open"):
        illustration = (
            story.get_illustration(scene.illustration_id)
            if scene is not None and scene.illustration_id is not None
            else None
        )
        if illustration is not None:
            preview_image = project_creation_service.image_storage.get(
                illustration.storage_key
            )
            _render_studio_illustration_preview(preview_image)
        else:
            st.session_state.pop("studio_illustration_preview_open", None)
