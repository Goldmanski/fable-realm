"""Read the current saved story in The Reading Room."""

from html import escape
import logging

import streamlit as st

from ..application.story_reader_service import (
    load_story_for_reading,
    reading_order,
    reading_position,
)
from ._assets import read_ui_asset
from .buttons import BUTTON_GOLD, render_button_system
from .my_stories_navigation import record_project_visit
from .navigation import navigate_to


def open_story_reader(chapter_id=None, scene_id=None):
    if chapter_id is not None and scene_id is not None:
        st.session_state["reader_location"] = (str(chapter_id), str(scene_id))
    navigate_to("final_story")


def edit_reader_scene(chapter, scene):
    st.session_state["studio_restored_location"] = (str(chapter.id), str(scene.id))
    st.session_state.pop("studio_selected_scene_element", None)
    navigate_to("studio")
    st.session_state["saved_project_entry"] = "studio"


def _move_reader(scenes, widget_key, index):
    chapter, scene = scenes[index]
    st.session_state["reader_location"] = (str(chapter.id), str(scene.id))
    st.session_state[widget_key] = index


def _scene_image(studio, story, scene):
    if scene.illustration_id is None:
        return None
    illustration = story.get_illustration(scene.illustration_id)
    if illustration is None:
        return None
    try:
        return studio.image(illustration.storage_key)
    except Exception:
        logging.getLogger(__name__).exception("Saved reader illustration could not be loaded.")
        return None


def _render_saved_scene(studio, story, chapter, scene, text_size):
    image = _scene_image(studio, story, scene)
    with st.container(key="reading_room_spread"):
        if image:
            art, text = st.columns([11, 9], gap="medium")
            with art:
                with st.container(key="reading_room_art"):
                    st.image(image, use_container_width=True)
        else:
            text = st.container(key="reading_room_text_only")

        with text:
            with st.container(key=f"reading_room_text_{chapter.id}_{scene.id}"):
                chapter_label = "Prologue" if chapter.number == 0 else f"Chapter {chapter.number}"
                if chapter.title and chapter.title.casefold() != chapter_label.casefold():
                    chapter_label += f" · {chapter.title}"
                title = scene.title or "Untitled scene"
                parts = [
                    f'<article class="reading-room-copy reading-room-size-{text_size}">',
                    f'<p class="reading-room-chapter">{escape(chapter_label)}</p>',
                    f'<h2>{escape(title)}</h2>',
                ]
                if scene.content:
                    parts.append(f'<div class="final-story-prose">{escape(scene.content)}</div>')
                for line in scene.dialogue or []:
                    speaker = story.get_character(line.speaker_character_id)
                    name = speaker.name if speaker is not None else "Unknown speaker"
                    parts.append(
                        f'<p class="final-story-dialogue"><strong>{escape(name)}</strong>'
                        f'<br>{escape(line.text)}</p>'
                    )
                if not scene.content and not scene.dialogue:
                    parts.append('<p>This scene has no saved text yet.</p>')
                parts.append("</article>")
                st.html("".join(parts))


def _render_toolbar(scenes, index, widget_key):
    labels = []
    for chapter, scene in scenes:
        chapter_title = chapter.title or f"Chapter {chapter.number}"
        labels.append(f"{chapter_title} · {scene.title or 'Untitled scene'}")

    contents, typography, previous, progress, following = st.columns([2, 1, 2, 4, 2])
    with contents:
        with st.popover("CONTENTS", use_container_width=True):
            st.selectbox("Chapter and scene", range(len(scenes)), format_func=labels.__getitem__,
                         key=widget_key, on_change=lambda: _move_reader(
                             scenes, widget_key, st.session_state[widget_key]
                         ))
    with typography:
        with st.popover("Aa", help="Text size", use_container_width=True):
            st.radio("Text size", ("Small", "Standard", "Large"), index=1,
                     key="reading_room_text_size")
    with previous:
        st.button("← PREVIOUS", key="reading_room_previous", use_container_width=True,
                  disabled=index == 0, on_click=_move_reader, args=(scenes, widget_key, index - 1))
    with progress:
        st.progress((index + 1) / len(scenes), text=f"Scene {index + 1} of {len(scenes)}")
    with following:
        st.button("NEXT →", key="reading_room_next", use_container_width=True,
                  disabled=index == len(scenes) - 1, on_click=_move_reader,
                  args=(scenes, widget_key, index + 1))


def render_final_story(services, user_id):
    st.html(read_ui_asset("final_story.html"))
    with st.container(key="final_story_reader"):
        targets = []
        for action in ("home", "projects", "edit", "previous", "next", "retry"):
            targets.append({
                "selector": f".st-key-reading_room_{action} button",
                "variant": BUTTON_GOLD,
                "compact": True,
            })
        render_button_system(targets, helper_key="reading_room_buttons")

        project_id = st.session_state.get("concept_project_id")
        studio = services["studio_service"]
        project = story = None
        if project_id is not None:
            try:
                project, story = load_story_for_reading(studio, project_id, user_id)
            except Exception:
                logging.getLogger(__name__).exception("Saved story reader could not open the project.")

        scenes = reading_order(story) if story is not None else []
        index = reading_position(scenes, st.session_state.get("reader_location"))
        with st.container(key="reading_room_header"):
            home, projects, heading, edit = st.columns([1, 1.5, 6, 2], vertical_alignment="center")
            with home:
                st.button("HOME", key="reading_room_home", on_click=navigate_to, args=("home",))
            with projects:
                st.button("MY PROJECTS", key="reading_room_projects",
                          on_click=navigate_to, args=("creative_studio",))
            with heading:
                title = "The Reading Room"
                if project is not None:
                    title = project.title or story.title or "Untitled Story"
                label = '<p class="reading-room-label">THE READING ROOM</p>'
                if project is None:
                    label = ""
                st.html(f'{label}<h1 class="reading-room-title">{escape(title)}</h1>')
            with edit:
                if scenes:
                    st.button("EDIT IN STUDIO", key="reading_room_edit",
                              on_click=edit_reader_scene, args=scenes[index])
                elif story is not None:
                    st.button("EDIT IN STUDIO", key="reading_room_edit",
                              on_click=navigate_to, args=("studio",))

        if project_id is None:
            st.info("Choose a saved story from My Projects.")
            return
        if story is None:
            st.error("Could not open the saved story. Please try again.")
            st.button("TRY AGAIN", key="reading_room_retry")
            return
        if not scenes:
            st.info("This story has no saved scenes yet.")
            return

        widget_key = f"reader_contents_{project.id}"
        if st.session_state.get(widget_key) != index:
            st.session_state[widget_key] = index
        chapter, scene = scenes[index]
        st.session_state["reader_location"] = (str(chapter.id), str(scene.id))
        record_project_visit(services, user_id, project.id, "final_story", chapter, scene)
        text_size = st.session_state.get("reading_room_text_size", "Standard").lower()
        _render_saved_scene(studio, story, chapter, scene, text_size)
        with st.container(key="reading_room_toolbar"):
            _render_toolbar(scenes, index, widget_key)


# ============================================================
# MANUAL TESTS
# ============================================================
# Open a saved story, change scenes and select Edit in Studio.
# Studio opens at the same scene. Reload and verify Continue resumes reading.
# Check Contents, all text sizes and a scene without an illustration.
# At narrow widths read the full text and check both scene navigation buttons.
