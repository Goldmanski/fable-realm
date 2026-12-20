"""Read the current saved story in The Reading Room."""

from base64 import b64encode
from functools import lru_cache
from hashlib import sha256
from io import BytesIO
from html import escape
from itertools import groupby
import logging
import re
from uuid import uuid4
import streamlit.components.v1 as components
from .coauthor_panel import render_coauthor_header, render_coauthor_workspace, gold_frame_corner_css
from .coauthor_theme import focus_styles
from .navigation import render_navigation

from PIL import Image
import streamlit as st

from ..application.story_reader_service import (
    load_story_for_reading,
    reading_order,
    reading_position,
)
from ._assets import read_ui_asset
from .book_preview import render_book_preview
from .coloring_book_page import render_coloring_book
from .reading_local_audio import start_local_audio
from .buttons import BUTTON_GOLD, render_button_system
from .my_stories_navigation import record_project_visit
from .navigation import navigate_to


def open_story_reader(chapter_id=None, scene_id=None):
    if chapter_id is not None and scene_id is not None:
        st.session_state["reader_location"] = (str(chapter_id), str(scene_id))
    st.session_state.pop("rr_visit", None)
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


def _chapter_step(scenes, index, direction):
    starts = [0]
    for position in range(1, len(scenes)):
        if scenes[position][0].id != scenes[position - 1][0].id:
            starts.append(position)
    current = max(i for i, start in enumerate(starts) if start <= index)
    target = current + direction
    if 0 <= target < len(starts):
        return starts[target]
    return None


def _scene_key(chapter, scene):
    # Boundaries between IDs stay unambiguous even if an ID contains punctuation.
    return sha256(repr((str(chapter.id), str(scene.id))).encode("utf-8")).hexdigest()


def _passage_signature(text, speaker_id=None):
    return sha256(repr((speaker_id, text)).encode("utf-8")).hexdigest()


def _render_toolbar(scenes, index, visit):
    chapter, scene = scenes[index]
    scene_key = _scene_key(chapter, scene)
    next_index = str(index + 1) if index + 1 < len(scenes) else ""

    def jump(label, icon, target):
        action = "disabled"
        if target is not None and 0 <= target < len(scenes):
            action = f'data-jump="{target}"'
        return (
            f'<button type="button" class="rr-jump {icon}" {action} '
            f'title="{label}" aria-label="{label}"></button>'
        )

    previous_chapter = _chapter_step(scenes, index, -1)
    next_chapter = _chapter_step(scenes, index, 1)
    st.html(
        '<div class="rr-deck"><div class="rr-seek">'
        f'<input type="range" min="0" max="0" value="0" disabled aria-label="Reading position" '
        f'data-scene="{scene_key}" data-visit="{visit}"></div>'
        '<div class="rr-controls">'
        f'<span class="rr-count" aria-label="Scene {index + 1} of {len(scenes)}">{index + 1} / {len(scenes)}</span>'
        '<div class="rr-transport">'
        + jump("Previous chapter", "rr-skip rr-backward", previous_chapter)
        + jump("Previous scene", "rr-step rr-backward", index - 1)
        + f'<button type="button" class="rr-play" data-scene="{scene_key}" '
        f'data-visit="{visit}" data-next="{next_index}" aria-label="Play narration" disabled>▶</button>'
        + jump("Next scene", "rr-step", index + 1)
        + jump("Next chapter", "rr-skip", next_chapter)
        + '</div><button type="button" class="rr-voice-toggle" aria-controls="rr-voice-panel" '
        'aria-expanded="false" disabled>VOICE</button></div>'
        '<span class="rr-seek-label" aria-hidden="true"></span>'
        '<span class="rr-play-status" role="status"></span></div>'
    )


# ============================================================
# READING PATH AND SAVED REFERENCES
# ============================================================

def _scene_references(story, scene):
    rows = []
    for identifier in scene.character_ids:
        rows.append(("Character", story.get_character(identifier)))
    for line in scene.dialogue or []:
        rows.append(("Character", story.get_character(line.speaker_character_id)))
    if scene.location_id is not None:
        rows.append(("Location", story.get_location(scene.location_id)))
    for identifier in scene.artifact_ids:
        rows.append(("Artifact", story.get_artifact(identifier)))

    references = {}
    for kind, item in rows:
        if item is not None and item.name:
            references[(kind, item.id)] = item
    return references


_PIXEL_SYMBOLS = {
    "Character": ("0011100", "0111110", "0111110", "0011100", "0001000", "0111110", "1111111"),
    "Location": ("0001000", "0011100", "0111110", "1111111", "0101010", "0101010", "1111111"),
    "Artifact": ("0001000", "0011100", "0111110", "1111111", "0111110", "0011100", "0001000"),
}


@lru_cache(maxsize=256)
def _reference_pixel(kind, identifier):
    """Draw a stable pixel emblem for each entry, using its category silhouette."""
    seed = sha256(f"{kind}:{identifier}".encode("utf-8")).digest()
    accent = (80 + seed[0] % 80, 175 + seed[1] % 70, 115 + seed[2] % 95)
    pixels = _PIXEL_SYMBOLS[kind]
    symbol = Image.new("RGB", (9, 9), "#171e24")
    for row, pattern in enumerate(pixels, start=1):
        for column, pixel in enumerate(pattern, start=1):
            if pixel == "1":
                color = accent
                if seed[row] & (1 << column):
                    color = (193, 237, 197)
                symbol.putpixel((column, row), color)
    buffer = BytesIO()
    symbol.save(buffer, format="PNG")
    return b64encode(buffer.getvalue()).decode("ascii")



def _reference_cards(references, line=None, passage_number=0):
    cards = []
    for index, ((kind, identifier), item) in enumerate(references.items()):
        speaker = False
        if line is not None:
            speaker = kind == "Character" and identifier == line.speaker_character_id
            mentioned = re.search(r"(?<!\w)" + re.escape(item.name) + r"(?!\w)", line.text, re.I)
            if not speaker and not mentioned:
                continue
        description = " ".join((item.description or "").split()) or "No description saved."
        if len(description) > 320:
            space = description.rfind(" ", 0, 320)
            description = description[:space if space > 0 else 320] + "…"
        cards.append(
            f'<details class="rr-reference" name="rr-reference-{passage_number}" data-entity="{index}"'
            + (' data-speaker open' if speaker else '')
            + '><summary>'
            f'<img class="rr-reference-pixel" alt="" src="data:image/png;base64,{_reference_pixel(kind, str(identifier))}">'
            f'<span>{escape(item.name)}</span><small>{kind}</small></summary>'
            f'<div class="rr-reference-copy"><p>{escape(description)}</p></div>'
            f'<button type="button" class="rr-reference-link" data-rr-action="reference_{index}" '
            f'aria-label="Open {escape(item.name)} in The Archives">Open in The Archives ↗</button>'
            '</details>'
        )
    return "".join(cards) or '<p class="rr-reference-empty">No linked elements.</p>'


def _navigator_tree(scenes, current_index):
    tree = ['<nav aria-label="Chapters and scenes">']
    for _, group in groupby(enumerate(scenes), key=lambda entry: entry[1][0].id):
        entries = list(group)
        chapter = entries[0][1][0]
        label = "Prologue" if chapter.number == 0 else f"Chapter {chapter.number}"
        title = chapter.title or label
        if title.casefold() == label.casefold():
            label = ""
        active_chapter = any(index == current_index for index, _ in entries)
        expanded = " open data-active-chapter" if active_chapter else ""
        tree.append(
            f'<details class="rr-chapter"{expanded}><summary>'
            f'<small>{escape(label)}</small><span>{escape(title)}</span></summary><ol>'
        )
        for number, (scene_index, (_, scene)) in enumerate(entries, start=1):
            current = ' aria-current="location"' if scene_index == current_index else ""
            tree.append(
                f'<li><button type="button" data-rr-action="scene_{scene_index}" '
                f'data-scene="{_scene_key(chapter, scene)}"{current}>'
                f'<span class="rr-scene-number" aria-hidden="true">{number:02}</span>'
                f'<span>{escape(scene.title or "Untitled scene")}</span></button></li>'
            )
        tree.append('</ol></details>')
    tree.append('</nav>')
    return "".join(tree)


def _archives(user_id, project_id, kind, identifier):
    st.session_state["creative_selection"] = (user_id, project_id)
    st.session_state["creative_active_workspace"] = "codex"
    st.session_state[f"creative_codex_project_{user_id}"] = project_id
    st.session_state["creative_archive_reference"] = (user_id, project_id, kind, identifier)
    navigate_to("creative_studio")



def _spread(studio, story, chapter, scene, project_id, user_id, scenes, widget_key, current_index, visit):
    image = _scene_image(studio, story, scene)
    label = "Prologue" if chapter.number == 0 else f"Chapter {chapter.number}"
    if chapter.title and chapter.title.casefold() != label.casefold():
        label += f" · {chapter.title}"
    title = scene.title or "Untitled scene"
    references = _scene_references(story, scene)
    with st.container(key="rr_spread"):
        if image:
            with st.container(key="rr_art"):
                st.image(image, use_container_width=True)
        preferences_key = sha256(str(user_id).encode("utf-8")).hexdigest()
        heading = read_ui_asset("reading_preferences.html").format(
            chapter=escape(label), title=escape(title)
        )
        scene_key = _scene_key(chapter, scene)
        bookmark_key = sha256(repr((str(user_id), str(project_id))).encode("utf-8")).hexdigest()
        parts = [
            f'<div class="rr-reading" data-preferences="{preferences_key}">',
            heading,
            f'<article class="rr-copy" data-scene="{scene_key}" data-visit="{visit}" '
            f'data-bookmark="{bookmark_key}" '
            'tabindex="0" aria-label="Story text">',
        ]
        if scene.content:
            signature = _passage_signature(scene.content)
            parts.append(
                f'<div class="rr-prose" tabindex="0" role="button" data-part="0" '
                f'data-signature="{signature}">{escape(scene.content)}</div>'
            )
        context = [f'<section data-ref="0"><small class="rr-context-title">Scene elements</small>{_reference_cards(references)}</section>']
        for number, line in enumerate(scene.dialogue or [], 1):
            speaker = story.get_character(line.speaker_character_id)
            name = speaker.name if speaker else "Unknown speaker"
            parts.append(
                f'<div class="rr-line" tabindex="0" role="button" data-part="{number}" '
                f'data-signature="{_passage_signature(line.text, str(line.speaker_character_id))}">'
                f'<small>{escape(name)}</small><div>{escape(line.text)}</div></div>'
            )
            context.append(
                f'<section data-ref="{number}" hidden><small class="rr-context-title">Dialogue {number:02} // {escape(name)}</small>'
                f'{_reference_cards(references, line, number)}</section>'
            )
        if not scene.content and not scene.dialogue:
            parts.append("<p>This scene has no saved text yet.</p>")
        parts.append("</article></div>")
        with st.container(key="rr_page"):
            st.html("".join(parts))
        # Native callbacks keep navigation in Streamlit's existing session state.
        with st.container(key="rr_navigator_actions"):
            for index in range(len(scenes)):
                if index != current_index:
                    st.button("Go to scene", key=f"rr_action_scene_{index}",
                              on_click=_move_reader, args=(scenes, widget_key, index))
            for index, (kind, identifier) in enumerate(references):
                st.button("Open archive entry", key=f"rr_action_reference_{index}",
                          on_click=_archives, args=(user_id, project_id, kind, identifier))
    return (
        f'<div class="rr-tree" id="rr-navigator" data-project="{escape(str(project_id))}" '
        f'data-scene="{scene_key}" data-visit="{visit}">'
        '<section class="rr-bios-channel"><h3>STORY STRUCTURE <span>BIOS // CH_01</span></h3>'
        + _navigator_tree(scenes, current_index) + '</section>'
        '<section class="rr-bios-channel"><h3>LIVE TRACKING <span>BIOS // CH_02</span></h3>'
        '<div class="rr-live-context" aria-label="Elements in the current passage">'
        + "".join(context) + "</div></section>" + _audio_monitor(visit) + "</div>"
    )


def _reading_command(command, scenes, index, visit):
    request = " ".join(command.casefold().split())
    targets = {
        "next": index + 1,
        "previous": index - 1,
        "next chapter": _chapter_step(scenes, index, 1),
        "previous chapter": _chapter_step(scenes, index, -1),
    }
    scene_number = re.fullmatch(r"scene ([0-9]{1,6})", request)
    if scene_number:
        targets[request] = int(scene_number[1]) - 1
    if request in targets:
        target = targets[request]
        if target is not None and 0 <= target < len(scenes):
            chapter, scene = scenes[target]
            st.session_state["reader_location"] = (str(chapter.id), str(scene.id))
            return ""
        return f"No scene in that direction or number. Choose SCENE 1–{len(scenes)}."

    actions = {"play": "play", "resume": "play", "pause": "pause", "voice": "voice"}
    action = actions.get(request)
    argument = ""
    if action is None:
        match = re.fullmatch(r"(passage|voice) ([0-9]{1,6})", request)
        if match:
            action, argument = match.groups()
        speed = re.fullmatch(r"speed ([0-9](?:[.,][0-9]{1,2})?)x?", request)
        if speed:
            value = float(speed[1].replace(",", "."))
            if not 0.75 <= value <= 1.5 or round(value * 100) % 5:
                return "Use SPEED 0.75 to 1.50 in steps of 0.05."
            action, argument = "speed", str(value)
    if action:
        st.session_state["rr_tars_player_command"] = (visit, uuid4().hex, action, argument)
        return "Sent to Story Player. See the player for status."
    if request == "help":
        return ""
    return "Command not recognized. Type HELP to see the available commands."


def _render_player_command(visit):
    command = st.session_state.pop("rr_tars_player_command", None)
    if command is None or command[0] != visit:
        st.html('<span hidden></span>')
        return
    _, identifier, action, argument = command
    st.html(
        f'<span hidden data-rr-command-id="{identifier}" data-visit="{visit}" '
        f'data-action="{action}" data-value="{escape(argument)}"></span>'
    )




def _audio_monitor(visit):
    bars = '<i class="rr-audio-bar"></i>' * 24
    wav_url = start_local_audio()
    return (
        f'<section class="rr-audio-monitor" data-visit="{visit}" data-wav-url="{escape(wav_url)}" data-state="ready" aria-label="Audio Monitor">'
        '<div class="rr-audio-heading"><h3>AUDIO MONITOR</h3><span>BIOS // CH_03</span></div>'
        '<div class="rr-audio-display"><div class="rr-audio-row"><span class="rr-audio-speaker"></span>'
        '<span class="rr-audio-state">STANDBY</span></div>'
        f'<div class="rr-audio-bars" aria-hidden="true">{bars}</div>'
        '<div class="rr-audio-row rr-audio-meta"><span class="rr-audio-source"></span>'
        '<span class="rr-audio-speed"></span><span class="rr-audio-level">— dBFS</span></div></div></section>'
    )



def _terminal(scenes, index, visit, navigator, book=False, coloring=False):
    chapter, scene = scenes[index]
    message = (
        f"READING ROOM // SCENE {index + 1} OF {len(scenes)}\n\n"
        f"{chapter.title or 'Chapter'}\n{scene.title or 'Untitled scene'}\n\n"
        "STORY PLAYER\n"
        "PLAY · PAUSE · RESUME · PASSAGE 3\n"
        "VOICE · VOICE 2 · SPEED 0.90\n\n"
        "NAVIGATION\n"
        "NEXT · PREVIOUS · SCENE 2\n"
        "NEXT CHAPTER · PREVIOUS CHAPTER"
    )
    tabs = [("STORY NAVIGATOR", "reading-navigator")]
    message_id = f"reader-{index}"
    if book:
        tabs = [("BOOK DESIGNER", "reading-navigator"), ("COVER DESIGNER", "reading-cover"), ("PUBLISH", "reading-publish")]
        message_id = "book-preview"
        message = "BOOK PREVIEW\n\nOpen BOOK DESIGNER to navigate chapters and adjust pages. Open COVER DESIGNER to edit the covers."
    if coloring:
        tabs = [("DESIGNER", "reading-coloring"), ("COLOR", "reading-color-tools"), ("PUBLISH", "reading-color-publish")]
        message_id = "coloring-book"
        message = "COLORING BOOK\n\nOpen PAGES to arrange the book, COLOR to paint, and PUBLISH to export."
    feedback = st.session_state.pop("rr_feedback", "")
    if feedback:
        message += "\n\n" + feedback
    with st.container(key="rr_terminal"):
        with st.container(key="rr_frame"):
            render_coauthor_header(
                wrapper_class="reading-tars-header", show_description=False,
                show_bios_tabs=True, frame_container_key="rr_frame", draw_bios_corner=False,
                compact=True, breadcrumbs=[("TARS HOME", "home")],
                home_tabs=tabs, command_key="reading-room",
            )
            command = render_coauthor_workspace(
                message=message, message_id=message_id, command_key="reading-room",
                workspace_id="reading-main", workspace_height="fill", command_height=70,
                compact=True, frame_mode="none", animate=False, immediate_command=lambda text: True,
            )
            with st.container(key="rr_path"):
                st.html(navigator)
    if command:
        if coloring:
            st.session_state["rr_feedback"] = "Open PAGES to manage your coloring book."
        elif book:
            st.session_state["rr_feedback"] = "Use BOOK DESIGNER or the controls below the book."
        else:
            st.session_state["rr_feedback"] = _reading_command(command, scenes, index, visit)
        st.rerun()


def _select_reading_mode(mode, scope):
    st.session_state.pop("rr_book_scope", None)
    st.session_state.pop("rr_coloring_scope", None)
    if mode == "book":
        st.session_state["rr_book_scope"] = scope
    elif mode == "coloring":
        st.session_state["rr_coloring_scope"] = scope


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
    for key in ("rr_edit", "rr_projects"):
        targets.append({"selector": f".st-key-{key} button", "variant": BUTTON_GOLD, "compact": True})
    for selector in (".rr-type-toggle", ".rr-type-reset"):
        targets.append({"selector": selector, "variant": BUTTON_GOLD, "compact": True})
    targets.append({"selector": ".rr-book-status .rr-book-pdf", "variant": BUTTON_GOLD, "compact": True})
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
        heading, modes, projects, edit = st.columns([5, 2.2, 1.65, 1.85], vertical_alignment="center")
        with heading:
            st.html(f'<div class="rr-title"><small>THE READING ROOM</small><div title="{escape(title)}">{escape(title)}</div></div>')
        book_scope = (user_id, project.id)
        show_book = st.session_state.get("rr_book_scope") == book_scope
        show_coloring = not show_book and st.session_state.get("rr_coloring_scope") == book_scope
        with modes:
            mode_label = "READING MODE"
            if show_book:
                mode_label = "BOOK PREVIEW"
            elif show_coloring:
                mode_label = "COLORING BOOK"
            with st.popover(mode_label, use_container_width=True):
                st.button(
                    "Reading Mode", key="rr_mode_reading", disabled=not (show_book or show_coloring),
                    on_click=_select_reading_mode, args=("read", book_scope), use_container_width=True,
                )
                st.button(
                    "Book Preview", key="rr_mode_book", disabled=show_book,
                    on_click=_select_reading_mode, args=("book", book_scope), use_container_width=True,
                )
                st.button(
                    "Coloring Book", key="rr_mode_coloring", disabled=show_coloring,
                    on_click=_select_reading_mode, args=("coloring", book_scope), use_container_width=True,
                )
                st.button("Immersive Mode", disabled=True, use_container_width=True)
        with projects:
            st.button("MY PROJECTS", key="rr_projects", on_click=navigate_to, args=("creative_studio",), use_container_width=True)
        with edit:
            st.button("EDIT IN STUDIO", key="rr_edit", on_click=edit_reader_scene, args=(chapter, scene), use_container_width=True)
    if show_coloring:
        scope = sha256(repr(book_scope).encode("utf-8")).hexdigest()
        collection = render_coloring_book(
            title, scenes, lambda item: _scene_image(studio, story, item), project.id, user_id, scope,
            provider=studio.creation.image_provider, story=story, usage_service=services["ai_usage_service"],
        )
        _terminal(scenes, index, None, collection, coloring=True)
        components.html(read_ui_asset("reading_path.html"), height=0, width=0)
        return
    if show_book:
        preference_key = sha256(repr(book_scope).encode("utf-8")).hexdigest()
        preset_key = sha256(repr(user_id).encode("utf-8")).hexdigest()
        structure = render_book_preview(
            title, scenes, story, lambda item: _scene_image(studio, story, item), preference_key, preset_key,
            project_id=project.id, user_id=user_id,
        )
        _terminal(scenes, index, None, structure, book=True)
        components.html(read_ui_asset("reading_path.html"), height=0, width=0)
        return
    widget_key = f"reader_contents_{project.id}"
    if st.session_state.get(widget_key) != index:
        st.session_state[widget_key] = index
    st.session_state["reader_location"] = (str(chapter.id), str(scene.id))
    visit = st.session_state.get("rr_visit")
    scope = (user_id, project.id)
    if visit is None or visit[:2] != scope:
        visit = (*scope, uuid4().hex)
        st.session_state["rr_visit"] = visit
    navigator = _spread(studio, story, chapter, scene, project.id, user_id, scenes, widget_key, index, visit[2])
    _terminal(scenes, index, visit[2], navigator)
    with st.container(key="rr_footer"):
        _render_toolbar(scenes, index, visit[2])
        record_project_visit(services, user_id, project.id, "final_story", chapter, scene)
    st.html(read_ui_asset("reading_voice.html"))
    _render_player_command(visit[2])
    components.html(read_ui_asset("reading_path.html"), height=0, width=0)


# MANUAL TESTS
# Toggle TARS, open the path, scroll the text and select a line with Enter.
# Verify references, scene changes, Studio return and the project in The Archives.
# Check long titles, missing artwork and keyboard navigation at 125% zoom.

# Change text size mid-dialogue, then reload to check saved preferences and reset.
# Open a different chapter, choose a scene, and open a named reference in The Archives.
# Reopen the story after selecting a passage and verify the scene, text, player and references.
# Start narration near a chapter boundary, then verify Pause, seeking, voice settings and the ending.
# Send PLAY, PAUSE, VOICE 2, SPEED 0.90 and PASSAGE 3 from TARS. Test an invalid scene and a chapter jump.
# Switch between TARS Home and Story Navigator while narration runs, then select a scene and open an archive.

# Verify the slim player at 125% zoom and test first/last chapter boundaries.
# Open Story Navigator and jump to a later chapter. Its heading should remain visible while scrolling.
# Select a dialogue and expand another reference. Only one card should stay open and the speaker remains marked.
# Play a local WAV, then pause and resume. Check the spectrum and RMS level, including a silent passage.
# Switch to TARS Home or BIOS Setup and verify their workspace and that the audio monitor is not visible.
