"""Studio scene, illustration and story structure views."""

from html import escape
from ..domain.chapter import chapter_title_without_number
import base64
import hashlib
import mimetypes
import re
import streamlit as st
from src.fable_realm.ui.story_navigation import StoryNavigation
from src.fable_realm.ui.buttons import BUTTON_GOLD, BUTTON_ICON_DELETE, render_button_system
from .studio_selection import (
    _get_ordered_scene_refs,
    _id_match,
    _request_structure_action,
    _safe_text,
    _scene_element_items,
    _select_studio_chapter,
    _select_studio_scene,
    _select_studio_scene_context,
    _select_studio_scene_element,
    _structure_token,
    _studio_scene_title,
    _toggle_structure_category,
    _toggle_structure_detail,
)


# ============================================================
# STUDIO REVIEW CASCADE MARKUP
# ============================================================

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
        chapter_title = chapter_title_without_number(chapter.title)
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
                item = None
                for candidate in (category or {}).get("items", []):
                    if str(candidate.get("id")) == element_id:
                        item = candidate
                        break
                if category is not None and item is not None:
                    path_nodes.extend((("ELEMENTS", category["label"]), ("TARGET", item["title"])))
            elif context_kind == "dialogue":
                line = _id_match(selected_scene.dialogue, element_id)
                if line is not None:
                    character = story.get_character(line.speaker_character_id)
                    if character is not None:
                        speaker = character.name
                    else:
                        speaker = 'Unknown speaker'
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
    if path_nodes and path_nodes[-1][0] in {'TARGET', 'DIALOGUE', 'ILLUSTRATION'}:
        target_index = len(path_nodes) - 1
    else:
        target_index = -1
    for depth, (node_type, node_title) in enumerate(path_nodes):
        if depth == target_index:
            target_class = ' is-target'
        else:
            target_class = ''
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


# ============================================================
# RENDER STORY STRUCTURE
# ============================================================

def _render_story_structure(story, selected_chapter, selected_scene):
    navigation = StoryNavigation(
        callbacks={"chapter": _select_studio_chapter, "scene": _select_studio_scene,
                   "element": _select_studio_scene_element, "category": _toggle_structure_category,
                   "detail": _toggle_structure_detail, "action": _request_structure_action},
        scene_title=_studio_scene_title, scene_items=_scene_element_items, token=_structure_token,
    )
    chapter_count = len(story.chapters or [])
    if chapter_count == 1:
        chapter_label = 'CHAPTER'
    else:
        chapter_label = 'CHAPTERS'

    with st.container(key="studio_story_structure"):
        st.markdown(f'<div class="studio-panel-heading"><div><div class="studio-panel-kicker fable-section-label">STORY STRUCTURE</div><div class="studio-panel-description">Explore and manage your story.</div></div><div class="studio-panel-status fable-section-label">{chapter_count} {chapter_label}</div></div>', unsafe_allow_html=True)
        with st.container(key="story_nav_layout"):
            navigation.render(story, selected_chapter, selected_scene)
            with st.container(key="story_nav_review"):
                review = _studio_review_cascade_markup(story, selected_scene, selected_chapter)
                if review:
                    st.markdown(review, unsafe_allow_html=True)


# ============================================================
# RENDER SCENE TOOLBAR
# ============================================================

def _render_scene_toolbar(story, chapter, scene):
    scene_refs = _get_ordered_scene_refs(story)
    if chapter is not None and scene is not None:
        current_ref = (str(chapter.id), str(scene.id))
    else:
        current_ref = None
    try:
        current_index = scene_refs.index(current_ref)
    except ValueError:
        current_index = -1

    if current_index > 0:
        previous_ref = scene_refs[current_index - 1]
    else:
        previous_ref = None
    if current_index >= 0 and current_index + 1 < len(scene_refs):
        next_ref = scene_refs[current_index + 1]
    else:
        next_ref = None

    with st.container(key="studio_scene_toolbar"):
        if chapter is not None:
            chapter_label = f"CHAPTER {getattr(chapter, 'number', 1):02d}"
        else:
            chapter_label = 'CHAPTER'
        if chapter is not None and scene is not None:
            scene_number = 1
            for index, item in enumerate(chapter.scenes, start=1):
                if str(item.id) == str(scene.id):
                    scene_number = index
                    break
        else:
            scene_number = 1
        if scene is not None:
            scene_label = _studio_scene_title(scene, scene_number)
        else:
            scene_label = 'No scene selected'
        scene_label = re.sub(r"^Scene\s+\d+\s*[:.\-–—]\s*", "", scene_label, flags=re.IGNORECASE).strip() or "Untitled Scene"
        with st.container(key="studio_scene_toolbar_title"):
            if chapter and scene:
                scene_token = _structure_token(chapter.id, scene.id)
            else:
                scene_token = ''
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
                    args=previous_ref or ("", ""),
                    use_container_width=True,
                )
        with next_column:
            with st.container(key="studio_scene_next"):
                st.button(
                    "›",
                    key="studio_scene_next_button",
                    disabled=next_ref is None,
                    on_click=_select_studio_scene,
                    args=next_ref or ("", ""),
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


# ============================================================
# RENDER STUDIO ILLUSTRATION PREVIEW
# ============================================================

def _render_studio_illustration_preview(image_bytes):
    with st.container(key="studio_illustration_preview_overlay"):
        with st.container(key="studio_illustration_preview_image"):
            st.image(image_bytes, use_container_width=True)
        with st.container(key="studio_illustration_preview_minimize"):
            if st.button("−", key="studio_minimize_illustration_preview"):
                st.session_state["studio_illustration_preview_open"] = False
                st.rerun()


# ============================================================
# SELECTION STYLE
# ============================================================

def _selection_style(selected):
    if selected:
        return "primary"
    return "secondary"


# ============================================================
# RENDER SCENE WORKSPACE
# ============================================================

def _render_scene_workspace(story, studio, chapter, scene):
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
                        image_bytes = studio.image(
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
                                    type=_selection_style(illustration_selected),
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
                        if character is not None:
                            speaker = character.name
                        else:
                            speaker = 'Unknown speaker'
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
                                    type=_selection_style(dialogue_selected),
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

                lines = []
                for line in scene.dialogue or []:
                    lines.append(f"{line.speaker_character_id}\x1f{line.text}")
                dialogue_payload = "\n".join(lines)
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


# ============================================================
# MANUAL TESTS
# ============================================================
# 1. Visit the first and last scenes. Check the disabled navigation arrows.
#    Verify that a stored title like Chapter 2 - Orra shows only Orra under its number.
# 2. Select a line and verify its speaker and text in the review path.
