"""Studio structure dialogs and persistence."""

import logging
from uuid import uuid4
import streamlit as st
from src.fable_realm.domain.artifact import Artifact
from src.fable_realm.domain.chapter import Chapter
from src.fable_realm.domain.character import Character
from src.fable_realm.domain.location import Location
from src.fable_realm.domain.relationship import Relationship
from src.fable_realm.domain.scene import Scene
from src.fable_realm.domain.story import StoryEditConflict
from .studio_selection import (
    _id_match,
    _structure_token,
)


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


# ============================================================
# SCENE ELEMENT FORMS
# ============================================================

def _add_relationship(story, save_edit, target_chapter, target_scene):
    kind = "relationships"
    characters = []
    for character in story.characters:
        if character.id in target_scene.character_ids:
            characters.append(character)
    if len(characters) < 2:
        st.info("Add at least two characters to this scene before defining a relationship.")
    else:
        names_by_id = {}
        for item in characters:
            names_by_id[str(item.id)] = item.name
        first_id = st.selectbox("First character", list(names_by_id), format_func=lambda value: names_by_id[value])
        with st.form("studio_add_relationship_form"):
            other_ids = []
            for value in names_by_id:
                if value != first_id:
                    other_ids.append(value)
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
                    if relationship.id not in target_scene.relationship_ids:
                        target_scene.relationship_ids.append(relationship.id)
                    _finish_structure_add(story, save_edit, kind, chapter_id=target_chapter.id, scene_id=target_scene.id, item_id=relationship.id)
                else:
                    st.error("That relationship could not be added.")



def _add_scene_element(story, save_edit, target_chapter, target_scene, kind):
    if kind == 'location' and target_scene.location_id is not None:
        current_location = _id_match(story.locations, target_scene.location_id)
    else:
        current_location = None
    if current_location is not None:
        st.write(f"Current location: {current_location.name}")
        st.caption("Saving will replace this scene's location. Review the narrative, dialogue and illustration afterward.")
    with st.form(f"studio_add_{kind}_form"):
        name = st.text_input("Name", key=f"studio_add_{kind}_name")
        description = st.text_area("Description", key=f"studio_add_{kind}_description", height=110)
        if kind == 'characters':
            role = st.text_input('Role', key='studio_add_character_role')
        else:
            role = None
        if current_location is not None:
            label = "REPLACE LOCATION"
        elif kind == "location":
            label = "ADD LOCATION"
        else:
            label = "ADD " + kind[:-1].upper()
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
                if added and item.id not in target_scene.character_ids:
                    target_scene.character_ids.append(item.id)
            elif kind == "location":
                item = Location(id=item_id, name=name, description=description.strip())
                added = story.add_location(item)
                if added:
                    target_scene.location_id = item.id
            else:
                item = Artifact(id=item_id, name=name, description=description.strip())
                added = story.add_artifact(item)
                if added and item.id not in target_scene.artifact_ids:
                    target_scene.artifact_ids.append(item.id)
            if added:
                _finish_structure_add(story, save_edit, kind, chapter_id=target_chapter.id, scene_id=target_scene.id, item_id=item.id)
            else:
                st.error("That element could not be added.")

@st.dialog("Add to Story", width="small")
def _show_structure_add_dialog(story, save_edit, action):
    kind = action.get("kind")
    target_chapter, target_scene = _action_scene(story, action)

    if kind == "chapter":
        title = st.text_input("Chapter title", key="studio_add_chapter_title")
        submitted = st.button("CREATE CHAPTER", key="studio_add_chapter_submit", type="primary", use_container_width=True)
        if submitted:
            title = title.strip()
            if not title:
                st.error("Enter a chapter title first.")
            else:
                last_number = 0
                for existing in story.chapters:
                    last_number = max(last_number, existing.number)
                chapter = Chapter(
                    id=str(uuid4()),
                    number=last_number + 1,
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
            _add_relationship(story, save_edit, target_chapter, target_scene)
        else:
            _add_scene_element(story, save_edit, target_chapter, target_scene, kind)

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
    if chapter:
        scene = _id_match(chapter.scenes, action.get('scene_id'))
    else:
        scene = None
    return chapter, scene


def _close_studio_action():
    st.session_state.pop("studio_structure_pending_action", None)
    st.rerun()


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
        if chapter:
            item = _id_match(chapter.scenes, item_id)
        else:
            item = None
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
                    if first:
                        first_name = first.name
                    else:
                        first_name = 'Unknown character'
                    if second:
                        second_name = second.name
                    else:
                        second_name = 'Unknown character'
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
        if kind in ("chapter", "scene"):
            st.caption("Illustrations will remain in the story assets.")
        remove_label = "REMOVE"
        if collection:
            remove_label = "REMOVE FROM THIS SCENE"
        confirmed = st.button(
            remove_label,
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


# ============================================================
# MANUAL TESTS
# ============================================================
# 1. Try to add a relationship with a single scene character. Check that creation is blocked.
# 2. Add a second character and a relationship. Verify both participants belong to the scene.
