"""Prepare the saved story for the Reading Room book preview."""
from base64 import b64encode
from html import escape
from io import BytesIO
import json
import logging

from PIL import Image, ImageOps
import streamlit as st
import streamlit.components.v1 as components

from ._assets import read_ui_asset


def _book_image(image):
    """Resize an encoded image from storage or an already decoded Pillow image."""
    if image is None:
        return ""
    try:
        # Production storage returns encoded image bytes. Decode while the stream is open.
        if isinstance(image, (bytes, bytearray, memoryview)):
            with BytesIO(image) as stream, Image.open(stream) as decoded:
                preview = ImageOps.exif_transpose(decoded).convert("RGB")
        elif isinstance(image, Image.Image):
            preview = ImageOps.exif_transpose(image).convert("RGB")
        else:
            logging.getLogger(__name__).warning("Unsupported book illustration type: %s", type(image).__name__)
            return ""
        preview.thumbnail((1440, 1600))
        with BytesIO() as buffer:
            preview.save(buffer, format="JPEG", quality=84)
            return "data:image/jpeg;base64," + b64encode(buffer.getvalue()).decode("ascii")
    except (OSError, ValueError, Image.DecompressionBombError):
        logging.getLogger(__name__).warning("Skipping an unreadable book illustration")
        return ""


def render_book_preview(title, scenes, story, load_image, preference_key, preset_key=None):
    """Reuse the reader's saved scene order and image loader."""
    name = st.session_state.get("account_display_name") or ""
    if not name or "@" in name or name == st.session_state.get("account_email"):
        name = "Storyteller"

    chapters = []
    images = {}
    previous_id = None
    cover = ""
    for chapter, scene in scenes:
        if not chapters or chapter.id != previous_id:
            label = "Prologue" if chapter.number == 0 else f"Chapter {chapter.number}"
            chapters.append({"label": label, "title": chapter.title or label, "scenes": []})
            previous_id = chapter.id
        image_id = scene.illustration_id
        if image_id is not None and image_id not in images:
            images[image_id] = _book_image(load_image(scene))
            if not cover:
                cover = images[image_id]
        passages = []
        if scene.content:
            passages.append({"text": scene.content, "speaker": ""})
        for line in scene.dialogue or []:
            speaker = story.get_character(line.speaker_character_id)
            passages.append({"text": line.text, "speaker": speaker.name if speaker else "Unknown speaker"})
        chapters[-1]["scenes"].append({
            "title": scene.title or "Untitled scene",
            "sceneKey": f"scene-{scene.id}",
            "image": images.get(image_id, ""),
            "imageKey": f"scene-art-{image_id}" if images.get(image_id) else "",
            "passages": passages,
        })

    document = json.dumps({
        "title": title, "author": name, "cover": cover, "chapters": chapters,
        "preferenceKey": preference_key, "presetKey": preset_key,
    })
    # A saved title or dialogue cannot close the JSON script element.
    document = document.replace("<", r"\u003c")
    html = read_ui_asset("book_preview.html").replace("__BOOK_DOCUMENT__", document, 1)
    st.html(read_ui_asset("book_preview_layout.html"))
    with st.container(key="rr_book"):
        components.html(html, height=600, scrolling=False)
    return '<div class="rr-book-panels">' + _book_structure(chapters) + _cover_designer(chapters) + '</div>'


def _book_structure(chapters):
    markup = [
        '<div class="rr-book-structure rr-tree"><section class="rr-bios-channel">',
        '<h3>BOOK STRUCTURE <span>BIOS // CH_01</span></h3>',
        '<nav aria-label="Book structure"><ul>',
    ]
    for key, label in (("front", "Front cover"), ("title", "Title page")):
        markup.append(f'<li><button type="button" data-book-target="{key}">{label}</button></li>')
    for key, label in (("credits", "Copyright & credits"), ("dedication", "Dedication"),
                       ("foreword", "Foreword")):
        markup.append(f'<li hidden><button type="button" data-book-target="extra-{key}">{escape(label)}</button></li>')
    markup.append('<li><button type="button" data-book-target="contents">Contents</button></li>')
    scene_index = 0
    for index, chapter in enumerate(chapters):
        label = chapter["title"]
        if label != chapter["label"]:
            label = chapter["label"] + " · " + label
        expanded = " open" if index == 0 else ""
        markup.append(
            f'<li><details{expanded}><summary>{escape(label)}</summary><ul>'
            f'<li><button type="button" data-book-target="{index}"><span>Chapter opening</span>'
            '<span class="rr-book-chapter-page"></span></button></li>'
        )
        for scene in chapter["scenes"]:
            markup.append(
                f'<li><button type="button" data-book-target="scene-{scene_index}">'
                f'<span>{escape(scene["title"])}</span><span class="rr-book-chapter-page"></span></button></li>'
            )
            scene_index += 1
        markup.append('</ul></details></li>')
    for key, label in (("thanks", "Acknowledgments"), ("author", "About the author")):
        markup.append(f'<li hidden><button type="button" data-book-target="extra-{key}">{escape(label)}</button></li>')
    markup.append('<li><button type="button" data-book-target="back">Back cover</button></li>')
    markup.append(read_ui_asset("book_designer.html"))
    return "".join(markup)


def _cover_designer(chapters):
    choices = []
    seen = set()
    for chapter in chapters:
        for scene in chapter["scenes"]:
            key = scene["imageKey"]
            if not key or key in seen:
                continue
            seen.add(key)
            caption = chapter["label"] + " · " + scene["title"]
            choices.append(f'<option value="{escape(key)}">{escape(caption)}</option>')
    template = read_ui_asset("cover_designer.html")
    return template.replace("<!-- COVER_IMAGE_OPTIONS -->", "".join(choices), 1)


# MANUAL TESTS
# Select a cover template and image, then edit the cover title, author and back description.
# Adjust text, image and colors on both sides, then reload to check project settings.
# Preview the spine and full wrap. Export the wrap and check back–spine–front on one PDF page.
# Export the book and check its first and last pages against the cover preview.
# Switch to Book Preview, open the book, and jump to a chapter from Contents.
# At FIT, check the toolbar and book in both views and resize the window.
# Open the Book Designer, jump to a scene, adjust each design tab, and export in Book Status.
# Give two scenes different layouts, then change the book-wide illustration layout.
# Drag and zoom a Cinematic crop. Reload and verify both halves in the exported PDF.
# Add extra pages before and after the story, and verify navigation and Contents links in the PDF.
# Paste a long foreword, remove an extra page, and check pagination and numbered pages.
# Check long passages, scenes without artwork, and a narrow window.
# Return to Reading Mode and verify playback can start again.
