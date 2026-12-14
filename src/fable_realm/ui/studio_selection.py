"""Studio session selection and scene context."""

from html import escape
import hashlib
import re
import streamlit as st


# ============================================================
# SAFE TEXT
# ============================================================

def _safe_text(value):
    if value is None:
        return ""
    return escape(str(value))


# ============================================================
# SELECT STUDIO SCENE
# ============================================================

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


# ============================================================
# SELECT STUDIO CHAPTER
# ============================================================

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


# ============================================================
# SELECT STUDIO SCENE ELEMENT
# ============================================================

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


# ============================================================
# SELECT STUDIO SCENE CONTEXT
# ============================================================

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


# ============================================================
# TOGGLE STRUCTURE DETAIL
# ============================================================

def _toggle_structure_detail(detail_key):
    if st.session_state.get("studio_structure_detail") == detail_key:
        st.session_state.pop("studio_structure_detail", None)
    else:
        st.session_state["studio_structure_detail"] = detail_key


# ============================================================
# TOGGLE STRUCTURE CATEGORY
# ============================================================

def _toggle_structure_category(category_token):
    if st.session_state.get("studio_structure_open_category") == category_token:
        st.session_state.pop("studio_structure_open_category", None)
    else:
        st.session_state["studio_structure_open_category"] = category_token


# ============================================================
# REQUEST STRUCTURE ACTION
# ============================================================

def _request_structure_action(action):
    st.session_state["studio_structure_pending_action"] = {
        **action,
        "revision": st.session_state.get("studio_edit_revision"),
    }


# ============================================================
# ID MATCH
# ============================================================

def _id_match(items, item_id):
    for item in items or []:
        if str(item.id) == str(item_id):
            return item
    return None


# ============================================================
# STRUCTURE TOKEN
# ============================================================

def _structure_token(*parts):
    # The generator converts each part to text before join inserts separators.
    raw = "|".join(str(part) for part in parts)
    return hashlib.sha1(raw.encode("utf-8")).hexdigest()[:10]


# ============================================================
# SCENE ELEMENT ITEMS
# ============================================================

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

    if scene.location_id is not None:
        location = _id_match(story.locations, scene.location_id)
    else:
        location = None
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

    scene_character_ids = set()
    for item in scene.character_ids or []:
        scene_character_ids.add(str(item))
    explicit_relationship_ids = set()
    for item in scene.relationship_ids or []:
        explicit_relationship_ids.add(str(item))
    for relationship in story.relationships or []:
        assigned = str(relationship.id) in explicit_relationship_ids
        connected_to_scene_character = (
            str(relationship.character_id) in scene_character_ids
            or str(relationship.related_character_id) in scene_character_ids
        )
        if not (assigned or connected_to_scene_character):
            # Continue skips the rest of this loop for a pair unrelated to the scene.
            continue
        first = _id_match(story.characters, relationship.character_id)
        second = _id_match(story.characters, relationship.related_character_id)
        if first is not None:
            first_name = first.name
        else:
            first_name = 'Unknown character'
        if second is not None:
            second_name = second.name
        else:
            second_name = 'Unknown character'
        label = f"{first_name} → {relationship.relationship_type} → {second_name}"
        if not assigned:
            label += " (indirect)"
        categories["relationships"]["items"].append(
            {
                "id": relationship.id,
                "title": label,
                "assigned": assigned,
                "detail": relationship.description or "No description provided.",
            }
        )
    return categories


# ============================================================
# GET SCENE SELECTION
# ============================================================

def _get_scene_selection(story):
    chapters = story.chapters or []
    if not chapters:
        return None, None

    chapter = _id_match(chapters, st.session_state.get("studio_chapter_id"))
    if chapter is None:
        chapter = chapters[0]
        for candidate in chapters:
            if candidate.scenes:
                chapter = candidate
                break
        st.session_state["studio_chapter_id"] = str(chapter.id)

    scenes = chapter.scenes or []
    if not scenes:
        st.session_state.pop("studio_scene_id", None)
        return chapter, None

    scene = _id_match(scenes, st.session_state.get("studio_scene_id"))
    if scene is None:
        scene = scenes[0]
        st.session_state["studio_scene_id"] = str(scene.id)
    return chapter, scene


# ============================================================
# GET ORDERED SCENE REFS
# ============================================================

def _get_ordered_scene_refs(story):
    scene_refs = []
    for chapter in story.chapters or []:
        for scene in chapter.scenes or []:
            scene_refs.append((str(chapter.id), str(scene.id)))
    return scene_refs


# ============================================================
# STUDIO SCENE TITLE
# ============================================================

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


# ============================================================
# SCENE ELEMENT DATA
# ============================================================

def _scene_element_data(story, scene):
    categories = _scene_element_items(story, scene)
    result = {}
    for key, category in categories.items():
        items = category["items"]
        titles = []
        details = []
        for item in items:
            titles.append(item["title"])
            details.append(item["detail"])
        result[key] = {
            "label": category["label"],
            "value": ", ".join(titles) or "None assigned",
            "detail": "\n".join(details) or "None assigned.",
        }
    return result


# ============================================================
# MANUAL TESTS
# ============================================================
# 1. Link two characters in scene one and use one character in scene two.
# 2. Check that the indirect link in scene two cannot be detached.
