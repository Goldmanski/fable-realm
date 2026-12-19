"""Prepare the saved story for the Reading Room book preview."""
from base64 import b64encode
from html import escape
from io import BytesIO
import json
import logging
from pathlib import Path

from PIL import Image, ImageOps
import streamlit as st
import streamlit.components.v1 as components

from ._assets import read_ui_asset


_edition_bridge = components.declare_component(
    "fable_book_editions", path=str(Path(__file__).parent / "book_edition_frontend")
)


def _book_image(image, max_size=(3600, 3600)):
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
        preview.thumbnail(max_size)
        with BytesIO() as buffer:
            preview.save(buffer, format="JPEG", quality=93)
            return "data:image/jpeg;base64," + b64encode(buffer.getvalue()).decode("ascii")
    except (OSError, ValueError, Image.DecompressionBombError):
        logging.getLogger(__name__).warning("Skipping an unreadable book illustration")
        return ""


def render_book_preview(title, scenes, story, load_image, preference_key, preset_key=None,
                        *, project_id=None, user_id=None):
    """Reuse the reader's saved scene order and image loader."""
    name = st.session_state.get("account_display_name") or ""
    if not name or "@" in name or name == st.session_state.get("account_email"):
        name = "Storyteller"

    colored_works, omitted = {}, 0
    if project_id is not None and user_id is not None:
        try:
            from ..infrastructure.coloring_book_repository import coloring_book_drafts
            from ..application.coloring_work_library import project_colored_works
            _, coloring_state = coloring_book_drafts(project_id, user_id)
            colored_works, omitted = project_colored_works(coloring_state)
        except Exception:
            logging.getLogger(__name__).exception("Could not load colored works for this project")
            st.warning("Colored works could not be loaded. Reopen Book Preview to try again.")

    all_colored_works = []
    for items in colored_works.values():
        all_colored_works.extend(items)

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
            "coloredWorks": [],
            "image": images.get(image_id, ""),
            "imageMissing": image_id is not None and not images.get(image_id),
            "imageKey": f"scene-art-{image_id}" if images.get(image_id) else "",
            "passages": passages,
        })

    live_book = {"title": title, "author": name, "cover": cover, "chapters": chapters, "coloredWorksOmitted": omitted, "coloredLibrary": all_colored_works}
    frozen = st.session_state.get(f"book_frozen_{preference_key}")
    if frozen:
        snapshot = frozen["snapshot"]
        book_data = dict(snapshot["frozenBook"])
        book_data["frozen"] = {
            "id": frozen["id"], "name": frozen["name"], "savedAt": frozen["savedAt"],
            "snapshot": {key: snapshot[key] for key in ("design", "cover", "art", "matter", "production")},
        }
        book_data.update(preferenceKey="", presetKey="", storageScope=preference_key)
    else:
        book_data = dict(live_book, preferenceKey=preference_key, presetKey=preset_key, storageScope=preference_key)
    document = json.dumps(book_data)
    # A saved title or dialogue cannot close the JSON script element.
    document = document.replace("<", r"\u003c")
    html = read_ui_asset("book_preview.html").replace("__BOOK_DOCUMENT__", document, 1)
    st.html(read_ui_asset("book_preview_layout.html"))
    with st.container(key="rr_book"):
        components.html(html, height=600, scrolling=False)
    _render_book_editions(preference_key, project_id, user_id, live_book)
    active_chapters = book_data["chapters"]
    flag = " data-frozen-edition" if frozen else ""
    return (f'<div class="rr-book-panels"{flag}>' + _book_structure(active_chapters)
            + _cover_designer(active_chapters, book_data.get("coloredLibrary", [])) + read_ui_asset("book_publishing.html") + '</div>')


def _render_book_editions(scope, project_id, user_id, live_book):
    """Exchange explicit save and restore requests with the book iframe."""
    if project_id is None or user_id is None:
        return

    from ..infrastructure.book_edition_repository import book_editions

    state_key = f"book_edition_state_{scope}"
    state = st.session_state.get(state_key)
    if state is None:
        try:
            revisions, _ = book_editions(project_id, user_id)
            state = {"scope": scope, "revisions": revisions}
        except Exception:
            logging.getLogger(__name__).exception("Could not read book editions")
            state = {"scope": scope, "revisions": [], "error": "Could not read project editions. Try Refresh."}
        st.session_state[state_key] = state

    with st.container(key="rr_book_edition_bridge"):
        action = _edition_bridge(state=state, key=f"book_edition_bridge_{scope}")
    if not isinstance(action, dict) or action.get("scope") != scope:
        return
    identifier = action.get("id")
    if not isinstance(identifier, str) or len(identifier) != 36 or identifier == state.get("ack"):
        return

    updated = {"scope": scope, "revisions": state["revisions"], "ack": identifier}
    try:
        operation = action.get("op")
        if operation == "compare":
            updated["op"] = operation
            revisions, comparison = _compare_book_revisions(book_editions, project_id, user_id, action)
            updated.update(revisions=revisions, comparison=comparison)
            st.session_state[state_key] = updated
            st.rerun()
        if operation in {"save", "freeze"}:
            name = action.get("name")
            note = action.get("note")
            snapshot = action.get("snapshot")
            if not isinstance(name, str) or not name.strip() or len(name) > 80:
                raise ValueError("Enter an edition name of 1–80 characters.")
            if not isinstance(note, str) or len(note) > 240:
                raise ValueError("A revision note can contain up to 240 characters.")
            if not isinstance(snapshot, dict) or snapshot.get("schema") != 1:
                raise ValueError("Invalid book snapshot.")
            for key in ("design", "cover", "art", "matter"):
                if not isinstance(snapshot.get(key), dict):
                    raise ValueError("Invalid book snapshot.")
            if len(json.dumps(snapshot, ensure_ascii=False).encode("utf-8")) > 512_000:
                raise ValueError("This book snapshot exceeds 512 KB.")
            snapshot = {key: snapshot[key] for key in ("schema", "design", "cover", "art", "matter")}
            if operation == "freeze":
                settings = action["snapshot"].get("production")
                if not isinstance(settings, dict):
                    raise ValueError("Invalid publication settings.")
                import re
                language = settings.get("language")
                bleed = settings.get("bleed")
                dpi = settings.get("dpi")
                marks = settings.get("marks")
                if not isinstance(language, str) or not re.fullmatch(r"[a-zA-Z]{2,8}(?:-[a-zA-Z0-9]{1,8})*", language):
                    raise ValueError("Enter a language tag such as en or pl.")
                if not isinstance(bleed, (float, int)) or not 0 <= bleed <= 10:
                    raise ValueError("Cover bleed must be between 0 and 10 mm.")
                if not isinstance(dpi, (float, int)) or not 72 <= dpi <= 600 or not isinstance(marks, bool):
                    raise ValueError("Invalid print settings.")
                if len(json.dumps(live_book).encode("utf-8")) > 64 * 1024 * 1024:
                    raise ValueError("Freezing this book would exceed 64 MB of publication content.")
                snapshot["frozenBook"] = live_book
                snapshot["production"] = {"language": language, "bleed": bleed, "dpi": dpi, "marks": marks}
            action = {**action, "op": "save", "name": name.strip(), "note": note.strip(), "snapshot": snapshot}
        elif operation == "live":
            action = {"op": "refresh"}
        elif operation not in {"load", "refresh"}:
            raise ValueError("Invalid edition action.")

        revisions, loaded = book_editions(project_id, user_id, action)
        frozen_key = f"book_frozen_{scope}"
        if operation == "freeze":
            metadata = next((item for item in revisions if item["id"] == identifier), None)
            if metadata is None:
                raise ValueError("Could not confirm the frozen revision.")
            st.session_state[frozen_key] = {
                "id": identifier, "name": metadata["name"], "savedAt": metadata["at"], "snapshot": action["snapshot"],
            }
        elif operation == "load" and loaded and "frozenBook" in loaded["snapshot"]:
            metadata = next(item for item in revisions if item["id"] == action["revision"])
            st.session_state[frozen_key] = {
                "id": metadata["id"], "name": loaded["name"], "savedAt": metadata["at"], "snapshot": loaded["snapshot"],
            }
            loaded = None
        elif operation in {"live", "load"}:
            st.session_state.pop(frozen_key, None)
        updated.update(revisions=revisions, loaded=loaded, op=operation)
    except ValueError as error:
        updated["error"] = str(error)
    except Exception:
        logging.getLogger(__name__).exception("Could not update book editions")
        updated["error"] = "Could not update project editions. Try again."
    st.session_state[state_key] = updated
    st.rerun()


def _compare_book_revisions(repository, project_id, user_id, action):
    """Compare saved values without sending archived images or changing the open book."""
    from hashlib import sha256
    from uuid import UUID

    identifiers = [str(UUID(action.get(key, ""))) for key in ("left", "right")]
    if identifiers[0] == identifiers[1]:
        raise ValueError("Select two different revisions.")
    records = []
    for identifier in identifiers:
        revisions, record = repository(project_id, user_id, {"op": "load", "revision": identifier})
        records.append(record)

    def comparison_fields(snapshot):
        fields = {}
        for label, key in (("Page design", "design"), ("Cover", "cover"),
                           ("Illustrations", "art"), ("Extra pages", "matter"),
                           ("Export", "production")):
            fields[label] = snapshot.get(key, {})
        archived = snapshot.get("frozenBook")
        if archived:
            scenes = {}
            for chapter in archived["chapters"]:
                for scene in chapter["scenes"]:
                    digest_source = json.dumps(scene, ensure_ascii=False, sort_keys=True).encode("utf-8")
                    scenes[scene["sceneKey"]] = {
                        "Name": chapter["title"] + " · " + scene["title"],
                        "Content fingerprint": sha256(digest_source).hexdigest(),
                    }
            fields["Archived story"] = {"Title": archived["title"], "Author": archived["author"], "Scenes": scenes}
        return fields

    def display(value):
        if value is None:
            return "—"
        if isinstance(value, bool):
            return "On" if value else "Off"
        text = str(value).strip()
        if len(text) > 160:
            return text[:157] + "…"
        return text or "—"

    rows = []
    total = 0

    def walk(prefix, left, right):
        nonlocal total
        if isinstance(left, dict) or isinstance(right, dict):
            left = left if isinstance(left, dict) else {}
            right = right if isinstance(right, dict) else {}
            for key in dict.fromkeys([*left, *right]):
                walk(prefix + [key], left.get(key), right.get(key))
        elif left != right:
            total += 1
            if len(rows) < 160:
                rows.append([" · ".join(prefix), display(left), display(right)])

    walk([], *(comparison_fields(record["snapshot"]) for record in records))
    if total > len(rows):
        rows.append(["Additional differences", str(total - len(rows)), ""])
    names = []
    for identifier, record in zip(identifiers, records):
        item = next(entry for entry in revisions if entry["id"] == identifier)
        label = record["name"] + " · " + item["at"][:19].replace("T", " ") + " UTC"
        if item["note"]:
            label += " · " + item["note"]
        names.append(label)
    return revisions, {"names": names, "rows": rows}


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


def _cover_designer(chapters, colored_library=None):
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
    for work in colored_library or []:
        key = 'colored:' + work['id']
        choices.append(f'<option value="{escape(key)}">{escape("Colored · " + work["label"])}</option>')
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
# Save a named edition twice. Load the older revision and check cover, crop, layout and matter.
# Open the same project in another browser and load a revision from its history.
# Run preflight on low-resolution art and export the interior and a cover wrap with crop marks.
# Freeze a book from PUBLISH, change its live story, and reopen the saved edition.
# Check the archived text and images, then return to the live book without overwriting its design.
# Download an EPUB and ZIP, open the EPUB contents and check each PDF in the package.
# Edit the paper, cover and dedication. Undo and redo, then reopen the browser draft.
# Navigate to a page using thumbnails and compare two revisions without opening either.
# Return to Reading Mode and verify playback can start again.
