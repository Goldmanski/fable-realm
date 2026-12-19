"""Read the current saved story in The Reading Room."""

from html import escape
import logging
import re
import streamlit.components.v1 as components
from .coauthor_panel import render_coauthor_header, render_coauthor_workspace, gold_frame_corner_css
from .coauthor_theme import focus_styles
from .navigation import render_navigation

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
    st.session_state["rr_back"] = st.session_state.get("current_page", "creative_studio")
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


# ============================================================
# READING PATH AND SAVED REFERENCES
# ============================================================

def _references(story, scene, line=None):
    rows = []
    for identifier in scene.character_ids:
        rows.append(("Character", story.get_character(identifier)))
    if scene.location_id is not None:
        rows.append(("Location", story.get_location(scene.location_id)))
    for identifier in scene.artifact_ids:
        rows.append(("Artifact", story.get_artifact(identifier)))

    items = []
    for kind, item in rows:
        if item is None or not item.name:
            continue
        if line is not None:
            speaker = kind == "Character" and item.id == line.speaker_character_id
            mentioned = re.search(r"(?<!\w)" + re.escape(item.name) + r"(?!\w)", line.text, re.I)
            if not speaker and not mentioned:
                continue
        description = item.description or "No description saved."
        items.append(
            f'<details><summary>{escape(item.name)} <small>{kind}</small></summary>'
            f'<div>{escape(description)}</div></details>'
        )
    return "".join(items) or "<p>No linked elements.</p>"


def _archives(user_id, project_id):
    st.session_state["creative_selection"] = (user_id, project_id)
    st.session_state["creative_active_workspace"] = "codex"
    navigate_to("creative_studio")


def _spread(studio, story, chapter, scene, project_id, user_id, size):
    image = _scene_image(studio, story, scene)
    label = "Prologue" if chapter.number == 0 else f"Chapter {chapter.number}"
    if chapter.title and chapter.title.casefold() != label.casefold():
        label += f" · {chapter.title}"
    title = scene.title or "Untitled scene"
    with st.container(key="rr_spread"):
        if image:
            with st.container(key="rr_art"):
                st.image(image, use_container_width=True)
        parts = [
            f'<article class="rr-copy rr-{size}" tabindex="0" aria-label="Story text">',
            f'<small>{escape(label)}</small><h2>{escape(title)}</h2>',
        ]
        if scene.content:
            parts.append(f'<div class="rr-prose" data-part="0">{escape(scene.content)}</div>')
        context = [f'<section data-ref="0"><small>Scene elements</small>{_references(story, scene)}</section>']
        for number, line in enumerate(scene.dialogue or [], 1):
            speaker = story.get_character(line.speaker_character_id)
            name = speaker.name if speaker else "Unknown speaker"
            parts.append(
                f'<div class="rr-line" tabindex="0" role="button" data-part="{number}">'
                f'<small>{escape(name)}</small><div>{escape(line.text)}</div></div>'
            )
            context.append(
                f'<section data-ref="{number}" hidden><small>Dialogue {number} · {escape(name)}</small>'
                f'{_references(story, scene, line)}</section>'
            )
        if not scene.content and not scene.dialogue:
            parts.append("<p>This scene has no saved text yet.</p>")
        parts.append("</article>")
        with st.container(key="rr_page"):
            st.html("".join(parts))
        with st.container(key="rr_path"):
            st.html(
                '<div class="rr-tree"><small>Reading path</small>'
                f'<p>{escape(label)}<br>↳ {escape(title)}</p>'
                + "".join(context) + "</div>"
            )
            st.button("THE ARCHIVES", key="rr_archives", on_click=_archives,
                      args=(user_id, project_id), use_container_width=True)
        st.html('<button class="rr-handle" aria-expanded="false" aria-label="Reading path">›</button>')


def _terminal(scenes, index, widget_key):
    chapter, scene = scenes[index]
    message = (
        f"READING ROOM // SCENE {index + 1} OF {len(scenes)}\n\n"
        f"{chapter.title or 'Chapter'}\n{scene.title or 'Untitled scene'}\n\n"
        "Type NEXT, PREVIOUS or SCENE followed by a number."
    )
    feedback = st.session_state.pop("rr_feedback", "")
    if feedback:
        message += "\n\n" + feedback
    with st.container(key="rr_terminal"):
        with st.container(key="rr_frame"):
            render_coauthor_header(
                wrapper_class="reading-tars-header", show_description=False,
                show_bios_tabs=True, frame_container_key="rr_frame", draw_bios_corner=False,
                compact=True, breadcrumbs=[("TARS HOME", "home")], command_key="reading-room",
            )
            command = render_coauthor_workspace(
                message=message, message_id=f"reader-{index}", command_key="reading-room",
                workspace_id="reading-main", workspace_height="fill", command_height=70,
                compact=True, frame_mode="none", animate=False, immediate_command=lambda text: True,
            )
    if command:
        request = command.strip().lower()
        target = {"next": index + 1, "previous": index - 1}.get(request)
        match = re.fullmatch(r"scene\s+([0-9]{1,6})", request)
        if match:
            target = int(match.group(1)) - 1
        if target is not None and 0 <= target < len(scenes):
            st.session_state["reader_location"] = tuple(str(item.id) for item in scenes[target])
        else:
            st.session_state["rr_feedback"] = f"Choose a scene from 1 to {len(scenes)}."
        st.rerun()


def _toggle_terminal():
    st.session_state["rr_show"] = not st.session_state.get("rr_show", True)


def render_final_story(services, user_id):
    st.html(read_ui_asset("final_story.html"))
    render_navigation("final_story", back_page=st.session_state.get("rr_back", "creative_studio"))
    layout = read_ui_asset("coauthor/layout.html")
    layout = layout.replace("__HOST__", ".st-key-rr_terminal").replace("__FRAME__", ".st-key-rr_frame")
    st.html(layout.replace("__WORKSPACE__", ".st-key-fable-coauthor-workspace-reading-main"))
    st.html(focus_styles())
    corners = gold_frame_corner_css((".st-key-rr_header", ".st-key-rr_spread", ".st-key-rr_frame"), inner_radius=12)
    st.html(f"<style>{corners}</style>")
    targets = []
    for key in ("rr_edit", "rr_archives", "rr_tars", "reading_room_previous", "reading_room_next", "rr_projects"):
        targets.append({"selector": f".st-key-{key} button", "variant": BUTTON_GOLD, "compact": True})
    render_button_system(targets, helper_key="reading_room_buttons")
    project_id = st.session_state.get("concept_project_id")
    studio = services["studio_service"]
    with st.container(key="rr_header"):
        if project_id is None:
            st.info("Choose a saved story from My Projects.")
            return
        try:
            project, story = load_story_for_reading(studio, project_id, user_id)
        except Exception:
            logging.getLogger(__name__).exception("Could not load story.")
            st.error("Could not open the saved story.")
            st.button("TRY AGAIN")
            return
        scenes = reading_order(story)
        if not scenes:
            st.info("This story has no saved scenes yet.")
            st.button("EDIT IN STUDIO", on_click=navigate_to, args=("studio",))
            return
        index = reading_position(scenes, st.session_state.get("reader_location"))
        chapter, scene = scenes[index]
        title = project.title or ""
        if title.strip().casefold() in ("", "untitled story"):
            title = story.title or "Untitled Story"
        heading, modes, projects, edit, tars = st.columns([4, 2.2, 1.65, 1.85, 1.25], vertical_alignment="center")
        with heading:
            st.html(f'<div class="rr-title"><small>THE READING ROOM</small><div title="{escape(title)}">{escape(title)}</div></div>')
        with modes:
            with st.popover("READING MODE", use_container_width=True):
                st.caption("Available now")
                st.write("Reading Mode")
                st.caption("Planned modes")
                for mode in ("Immersive Mode", "Book Preview", "Coloring Book Preview"):
                    st.button(mode, disabled=True, use_container_width=True)
        with projects:
            st.button("MY PROJECTS", key="rr_projects", on_click=navigate_to, args=("creative_studio",), use_container_width=True)
        with edit:
            st.button("EDIT IN STUDIO", key="rr_edit", on_click=edit_reader_scene, args=(chapter, scene), use_container_width=True)
        with tars:
            st.button("TARS", key="rr_tars", on_click=_toggle_terminal, use_container_width=True, help="Show or hide TARS")

    widget_key = f"reader_contents_{project.id}"
    if st.session_state.get(widget_key) != index:
        st.session_state[widget_key] = index
    st.session_state["reader_location"] = (str(chapter.id), str(scene.id))
    size = st.session_state.get("reading_room_text_size", "Standard").lower()
    _spread(studio, story, chapter, scene, project.id, user_id, size)
    if st.session_state.get("rr_show", True):
        _terminal(scenes, index, widget_key)
    with st.container(key="rr_footer"):
        _render_toolbar(scenes, index, widget_key)
        record_project_visit(services, user_id, project.id, "final_story", chapter, scene)
    components.html(read_ui_asset("reading_path.html"), height=0, width=0)


# MANUAL TESTS
# Toggle TARS, open the path, scroll the text and select a line with Enter.
# Verify references, scene changes, Studio return and the project in The Archives.
# Check long titles, missing artwork and keyboard navigation at 125% zoom.
