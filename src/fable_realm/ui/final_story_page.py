"""A book-like, read-only view of the current saved story."""

from html import escape
import logging

import streamlit as st

from ..application.story_reader_service import (
    load_story_for_reading,
    reading_order,
    reading_position,
)
from ._assets import read_ui_asset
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


def _render_saved_scene(studio, story, chapter, scene):
    st.subheader(chapter.title or f"Chapter {chapter.number}")
    st.markdown(f"<h3>{escape(scene.title or 'Untitled scene')}</h3>", unsafe_allow_html=True)

    if scene.illustration_id is not None:
        illustration = story.get_illustration(scene.illustration_id)
        if illustration is not None:
            try:
                image = studio.image(illustration.storage_key)
                if image:
                    st.image(image, use_container_width=True)
            except Exception:
                logging.getLogger(__name__).exception("Saved reader illustration could not be loaded.")
                st.caption("Illustration unavailable.")

    if scene.content:
        st.html(f'<div class="final-story-prose">{escape(scene.content)}</div>')
    if scene.dialogue:
        st.markdown("#### Dialogue")
        for line in scene.dialogue:
            speaker = story.get_character(line.speaker_character_id)
            name = speaker.name if speaker is not None else "Unknown speaker"
            st.html(
                f'<p class="final-story-dialogue"><strong>{escape(name)}</strong>'
                f'<br>{escape(line.text)}</p>'
            )
    if not scene.content and not scene.dialogue:
        st.info("This scene has no saved text yet.")


def render_final_story(services, user_id):
    st.html(read_ui_asset("final_story.html"))
    with st.container(key="final_story_reader"):
        home, library = st.columns(2)
        with home:
            st.button("← HOME", on_click=navigate_to, args=("home",))
        with library:
            st.button("MY STORIES", on_click=navigate_to, args=("creative_studio",))

        project_id = st.session_state.get("concept_project_id")
        if project_id is None:
            st.info("Choose a saved story from My Stories.")
            return

        studio = services["studio_service"]
        try:
            project, story = load_story_for_reading(studio, project_id, user_id)
        except Exception:
            logging.getLogger(__name__).exception("Saved story reader could not open the project.")
            st.error("Could not open the saved story. Please try again.")
            st.button("TRY AGAIN", key="final_story_retry")
            return

        st.title(project.title or story.title or "Untitled Story")
        scenes = reading_order(story)
        if not scenes:
            st.info("This story has no saved scenes yet.")
            st.button("EDIT IN STUDIO", on_click=navigate_to, args=("studio",))
            return

        widget_key = f"reader_contents_{project.id}"
        index = reading_position(scenes, st.session_state.get("reader_location"))
        if st.session_state.get(widget_key) != index:
            st.session_state[widget_key] = index

        labels = []
        for chapter, scene in scenes:
            chapter_title = chapter.title or f"Chapter {chapter.number}"
            labels.append(f"{chapter_title} · {scene.title or 'Untitled scene'}")

        def select_scene():
            _move_reader(scenes, widget_key, st.session_state[widget_key])

        st.selectbox("Contents", range(len(scenes)), format_func=labels.__getitem__,
                     key=widget_key, on_change=select_scene)
        chapter, scene = scenes[index]
        st.session_state["reader_location"] = (str(chapter.id), str(scene.id))
        record_project_visit(services, user_id, project.id, "final_story", chapter, scene)
        _render_saved_scene(studio, story, chapter, scene)

        previous, edit, following = st.columns(3)
        with previous:
            st.button("← PREVIOUS", disabled=index == 0, on_click=_move_reader,
                      args=(scenes, widget_key, index - 1))
        with edit:
            st.button("EDIT IN STUDIO", on_click=edit_reader_scene, args=(chapter, scene))
        with following:
            st.button("NEXT →", disabled=index == len(scenes) - 1, on_click=_move_reader,
                      args=(scenes, widget_key, index + 1))


# ============================================================
# MANUAL TESTS
# ============================================================
# Open a saved story, change scenes and select Edit in Studio.
# Studio opens at the same scene. Reload and verify Continue resumes reading.
