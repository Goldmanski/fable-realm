"""Coloring book workspace embedded beside the Reading Room TARS panel."""
import base64
import logging
from uuid import uuid4
from datetime import datetime, timezone
from pathlib import Path
from types import SimpleNamespace

import streamlit as st
import streamlit.components.v1 as components

from ._assets import read_ui_asset
from .book_preview import _book_image
from ..application.coloring_book_state import DIFFICULTIES, new_coloring_state
from ..application.coloring_art_settings import STYLES, DEFAULTS, DIFFICULTY_VALUES, normalized_art_settings
from ..application.coloring_page_design import DEFAULTS as LAYOUT_DEFAULTS
from ..application.coloring_outline import local_outline, normalized_png, ai_outline
from ..application.coloring_queue_runner import queue_step
from ..infrastructure.coloring_book_repository import coloring_book_drafts

_workspace = components.declare_component(
    "fable_coloring_book", path=str(Path(__file__).parent / "coloring_book_frontend")
)


def render_coloring_book(title, scenes, load_image, project_id, user_id, scope, provider=None, story=None, usage_service=None):
    scene_items = []
    scene_titles = {}
    scene_objects = {}
    for chapter, scene in scenes:
        identifier = str(scene.id)
        caption = scene.title or "Untitled scene"
        scene_titles[identifier] = caption
        scene_objects[identifier] = scene
        scene_items.append({
            "id": identifier, "title": caption, "chapter": chapter.title or f"Chapter {chapter.number}",
            "illustrated": scene.illustration_id is not None, "imageKey": f"scene-art-{scene.illustration_id}" if scene.illustration_id is not None else "",
        })

    archives = []
    for kind, field in (("character", "characters"), ("location", "locations"), ("artifact", "artifacts")):
        for element in getattr(story, field, []) or []:
            identifier = str(element.id)
            key = kind + ":" + identifier
            caption = element.name or "Untitled " + kind
            description = element.description or ""
            archives.append({"key": key, "kind": kind, "id": identifier, "name": caption})
            scene_titles[key] = caption
            # Reuse the image prompt pipeline with a trusted description from this story.
            scene_objects[key] = SimpleNamespace(
                id=identifier, title=kind.capitalize() + ": " + caption,
                content=description, dialogue=[], illustration_id=None,
            )

    storage_key = f"coloring_workspace_{scope}"
    session = st.session_state.get(storage_key)
    if session is None:
        session = _load_coloring_state(project_id, user_id)
        st.session_state[storage_key] = session

    state = session["state"]
    book = next((entry for entry in state["books"] if entry["id"] == state["active"]), None)
    image = ""
    outline_image = ""
    current_page = None
    cover_image = ""
    cover_sources = {}
    following = None
    source_text = ""
    if book:
        page = next((item for item in book["pages"] if item["id"] == book["selected"]), None)
        current_page = page
        if page:
            active_outline = page.get("active_outline")
            variant = next((item for item in page.get("outline_variants", []) if item.get("id") == active_outline), None)
            if variant:
                outline_image = variant.get("image", "")
        if page:
            source = page["source"]
            key = source["id"] if source["kind"] == "scene" else source["kind"] + ":" + str(source["id"])
            entity = scene_objects.get(key)
            if entity:
                source_text = (entity.content or "")[:2000]
                if source["kind"] == "scene" and entity.illustration_id is not None:
                    image = _book_image(load_image(entity), max_size=(1100, 1100))
            index = book["pages"].index(page)
            subsequent = next((entry for entry in book["pages"][index + 1:] if entry.get("included", True)), None)
            if subsequent:
                following = {"title": subsequent["title"], "outline": "", "image": ""}
                variant_id = subsequent.get("active_outline")
                variant = next((entry for entry in subsequent.get("outline_variants", []) if entry.get("id") == variant_id), None)
                if variant:
                    following["outline"] = variant.get("image", "")
                elif subsequent["source"]["kind"] == "scene":
                    following_scene = scene_objects.get(subsequent["source"]["id"])
                    if following_scene and following_scene.illustration_id is not None:
                        following["image"] = _book_image(load_image(following_scene), max_size=(1100, 1100))

    if book:
        cover = book.get("cover", {})
        cover_scene = scene_objects.get(cover.get("art", ""))
        if cover_scene and cover_scene.illustration_id is not None:
            if cover.get("art_mode") == "outline":
                selected = next((entry for entry in book["pages"] if entry["source"]["kind"] == "scene"
                                 and entry["source"]["id"] == str(cover_scene.id) and entry.get("active_outline")), None)
                if selected:
                    variant = next((entry for entry in selected.get("outline_variants", [])
                                    if entry.get("id") == selected["active_outline"]), None)
                    if variant:
                        cover_image = variant.get("image", "")
            else:
                cover_image = _book_image(load_image(cover_scene), max_size=(1100, 1100))

    # Reload session previews when a scene points to a different illustration.
    cover_cache = st.session_state.setdefault(f"coloring_cover_thumbnails_{scope}", {})
    for scene_id, scene in scene_objects.items():
        if getattr(scene, "illustration_id", None) is not None:
            try:
                cache_key = (scene_id, str(scene.illustration_id))
                if cache_key not in cover_cache:
                    cover_cache[cache_key] = _book_image(load_image(scene), max_size=(700, 700))
                cover_sources[scene_id] = cover_cache[cache_key]
            except Exception:
                logging.getLogger(__name__).exception("Could not load a cover thumbnail")

    difficulty = current_page.get("difficulty") or book["difficulty"] if book and current_page else "Standard"
    project_difficulty = book["difficulty"] if book else "Standard"
    def presets(level):
        line, detail, background = DIFFICULTY_VALUES.get(level, DIFFICULTY_VALUES["Standard"])
        return dict(DEFAULTS, line=line, detail=detail, background=background)

    st.html(read_ui_asset("book_preview_layout.html"))
    st.html(read_ui_asset("coloring_book_layout.html"))
    with st.container(key="rr_book"):
        action = _workspace(
            scope=scope, revision=session["revision"], state=state, ack=session.get("ack"),
            message=session.get("message", ""), unavailable=session.get("unavailable", False),
            title=title, scenes=scene_items, archives=archives, image=image, outlineImage=outline_image, coverImage=cover_image,
            sourceText=source_text, following=following, layoutDefaults=LAYOUT_DEFAULTS, coverSources=cover_sources,
            publication=session.get("publication"),
            outlineCandidate=session.get("candidate"), difficulties=DIFFICULTIES,
            artStyles=[{"key": key, "label": label} for key, label in STYLES.items()],
            artDefaults=presets(difficulty), projectArtDefaults=presets(project_difficulty),
            key=f"coloring_workspace_widget_{scope}", default=None,
        )
    if isinstance(action, dict) and action.get("scope") == scope:
        identifier = action.get("id")
        if isinstance(identifier, str) and len(identifier) == 36 and identifier != session.get("ack"):
            if action.get("op") == "publication_prepare":
                result = _prepare_coloring_publication(
                    project_id, user_id, action, session, scene_objects, load_image,
                )
            elif action.get("op") == "queue_step":
                result = _process_queue_step(
                    project_id, user_id, action, scene_titles, session, scene_objects, load_image, provider, usage_service,
                )
            elif action.get("op") in ("queue_begin", "queue_finish"):
                result = dict(session, ack=action["id"], message="Invalid queue request.")
            elif action.get("op") in ("outline_preview", "outline_save", "outline_discard", "outline_repair"):
                result = _outline_request(
                    project_id, user_id, action, scene_titles, session, book, current_page,
                    scene_objects, load_image, provider, usage_service,
                )
            else:
                result = _apply_coloring_request(project_id, user_id, action, scene_titles, session)
                if action.get("op") not in ("select", "open", "activate_outline"):
                    result["candidate"] = session.get("candidate")
            st.session_state[storage_key] = result
            st.rerun()

    return (
        f'<div class="rr-coloring-workspace" data-coloring-scope="{scope}">'
        f'<div class="rr-coloring-panel" data-coloring-scope="{scope}" data-color-view="pages" aria-label="Coloring Book page collection"></div>'
        f'<div class="rr-coloring-panel rr-coloring-tools" data-coloring-scope="{scope}" data-color-view="color" aria-label="Coloring studio" hidden></div>'
        f'<div class="rr-coloring-panel rr-coloring-publish" data-coloring-scope="{scope}" data-color-view="colorpublish" aria-label="Coloring book publishing" hidden></div>'
        '</div>'
    )




def _prepare_coloring_publication(project_id, user_id, action, previous, sources, load_image):
    """Prepare source art once without persisting copies in the project."""
    try:
        revision, state = coloring_book_drafts(project_id, user_id)
        if revision != action.get("revision"):
            return {"revision": revision, "state": state, "ack": action["id"],
                    "message": "The project changed. Prepare the publication again."}
        book = next((entry for entry in state["books"] if entry["id"] == action.get("book")), None)
        if book is None:
            raise ValueError("This coloring book is unavailable.")
        keys = set()
        for page in book["pages"]:
            if page.get("included", True):
                source = page["source"]
                key = source["id"] if source["kind"] == "scene" else source["kind"] + ":" + str(source["id"])
                keys.add(key)
        cover_art = book.get("cover", {}).get("art")
        if cover_art:
            keys.add(cover_art)
        images = {}
        texts = {}
        size = 0
        for key in keys:
            source = sources.get(key)
            if source is None:
                continue
            texts[key] = (source.content or "")[:2000]
            if hasattr(source, "illustration_id") and source.illustration_id is not None:
                image = _book_image(load_image(source), max_size=(3600, 3600))
                size += len(image)
                if size > 96_000_000:
                    raise ValueError("The reference images exceed 96 MB. Exclude some pages and try again.")
                images[key] = image
        result = dict(previous)
        result.update(
            revision=revision, state=state, ack=action["id"],
            publication={"revision": revision, "book": book["id"], "images": images, "texts": texts},
        )
        result.pop("message", None)
        return result
    except ValueError as error:
        result = _load_coloring_state(project_id, user_id)
        result.update(ack=action["id"], message=str(error))
        return result
    except Exception:
        logging.getLogger(__name__).exception("Could not prepare coloring publication.")
        result = dict(previous, ack=action["id"], message="Could not prepare the publication.")
        return result


def _process_queue_step(project_id, user_id, action, scene_titles, previous, sources, load_image, provider, usage_service):
    try:
        revision, state = queue_step(
            coloring_book_drafts, project_id, user_id, action, scene_titles, sources, load_image, provider, usage_service,
        )
        return {"revision": revision, "state": state, "ack": action["id"]}
    except ValueError as error:
        result = _load_coloring_state(project_id, user_id)
        result.update(ack=action["id"], message=str(error))
        return result
    except Exception:
        logging.getLogger(__name__).exception("Could not save a queue result.")
        result = _load_coloring_state(project_id, user_id)
        result.update(ack=action["id"], message="Queue interrupted. Check provider billing before resolving the request.")
        return result


def _outline_request(project_id, user_id, action, scene_titles, previous, book, page,
                     scene_objects, load_image, provider, usage_service):
    result = dict(previous)
    result["ack"] = action["id"]
    result.pop("message", None)
    if not book or not page or page["id"] != action.get("page"):
        result["message"] = "Select the page again."
        return result
    try:
        # Re-read ownership and revision before generating a potentially paid result.
        revision, latest = coloring_book_drafts(project_id, user_id)
        if revision != action.get("revision"):
            return {"revision": revision, "state": latest, "ack": action["id"],
                    "message": "The project changed in another tab. The latest version is open."}
        operation = action["op"]
        if operation == "outline_discard":
            result.pop("candidate", None)
            return result
        if operation == "outline_save":
            candidate = previous.get("candidate")
            if not candidate or candidate["book"] != book["id"] or candidate["page"] != page["id"]:
                raise ValueError("Generate a preview for this page first.")
            variant = {key: candidate[key] for key in ("id", "method", "image", "settings", "difficulty", "created_at")}
            revision, state = coloring_book_drafts(project_id, user_id, {
                "revision": revision, "op": "save_outline", "page": page["id"], "variant": variant,
            }, scene_titles)
            result.update(revision=revision, state=state, message="Outline saved.")
            result.pop("candidate", None)
            return result

        if operation == "outline_repair":
            encoded = action.get("image")
            if not isinstance(encoded, str) or not encoded.startswith("data:image/png;base64,") or len(encoded) > 12_000_000:
                raise ValueError("Invalid repair image.")
            raw = base64.b64decode(encoded.split(",", 1)[1], validate=True)
            if len(raw) > 8 * 1024 * 1024:
                raise ValueError("Repair image is larger than 8 MB.")
            image = normalized_png(raw)
            result["candidate"] = {
                "id": uuid4().hex, "book": book["id"], "page": page["id"], "method": "local",
                "image": "data:image/png;base64," + base64.b64encode(image).decode("ascii"),
                "settings": normalized_art_settings(page.get("art_settings") or book.get("art_settings") or {}),
                "difficulty": page.get("difficulty") or book["difficulty"],
                "created_at": datetime.now(timezone.utc).isoformat(),
            }
            result["message"] = "Repair preview ready. Save outline to keep it as a new variant."
            return result

        method = action.get("method")
        if method not in ("local", "redraw", "generate"):
            raise ValueError("Choose a valid outline method.")
        source_kind = page["source"]["kind"]
        source_id = page["source"]["id"]
        key = source_id if source_kind == "scene" else source_kind + ":" + str(source_id)
        scene = scene_objects.get(key)
        if scene is None:
            raise ValueError("The source scene or archive element is unavailable.")
        source = None
        if method in ("local", "redraw"):
            if source_kind != "scene":
                raise ValueError("Archive elements can be generated with AI Generate.")
            source = load_image(scene)
            if source is None:
                raise ValueError("This scene has no readable illustration.")
        settings = normalized_art_settings(action.get("settings"))
        difficulty = page.get("difficulty") or book["difficulty"]
        if method == "local":
            result_bytes = local_outline(source, settings=settings)
        else:
            if provider is None:
                raise ValueError("The image provider is unavailable.")
            result_bytes = ai_outline(provider, scene, difficulty, method, source, settings,
                                      usage_service=usage_service, user_id=user_id, project_id=project_id)
        result["candidate"] = {
            "id": uuid4().hex, "book": book["id"], "page": page["id"], "method": method,
            "image": "data:image/png;base64," + base64.b64encode(result_bytes).decode("ascii"),
            "settings": settings, "difficulty": difficulty,
            "created_at": datetime.now(timezone.utc).isoformat(),
        }
        result["message"] = "Preview ready. Save it to use on this page."
    except ValueError as error:
        result["message"] = str(error)
    except Exception:
        logging.getLogger(__name__).exception("Could not create or save coloring outline.")
        result["message"] = "Could not create or save the outline. Check the image or AI connection and retry."
    return result


def _load_coloring_state(project_id, user_id):
    try:
        revision, state = coloring_book_drafts(project_id, user_id)
        return {"revision": revision, "state": state}
    except Exception:
        logging.getLogger(__name__).exception("Could not read coloring books.")
        return {"revision": 0, "state": new_coloring_state(), "unavailable": True,
                "message": "Could not read coloring books. Retry storage to reconnect."}


def _apply_coloring_request(project_id, user_id, action, scene_titles, previous):
    if action.get("op") == "refresh":
        result = _load_coloring_state(project_id, user_id)
    else:
        try:
            revision, state = coloring_book_drafts(project_id, user_id, action, scene_titles)
            result = {"revision": revision, "state": state}
        except ValueError as error:
            result = _load_coloring_state(project_id, user_id)
            result["message"] = str(error)
        except Exception:
            logging.getLogger(__name__).exception("Could not update coloring book.")
            result = dict(previous, message="Could not save this change. Retry storage to check the latest draft.")
    result["ack"] = action["id"]
    return result


# MANUAL TESTS
# Open Coloring Book from Reading Room and create two independently named projects.
# Add scenes in a batch, add a blank page, duplicate, reorder and exclude a page.
# Preview and save a local outline. Reload, duplicate the page and check the outline.
# With an API test account, preview AI Redraw and AI Generate, then discard and save candidates.
# Add a character, location and artifact from this story. Generate an outline for each using a test provider.
# Preview each page design, set a page override and reopen the saved coloring book.
# Save both covers, add extra pages and enable blank reverse pages. Reopen the project.
# Run a local queue, pause and resume. Simulate a provider failure and resolve it without automatic retry.
# Color two saved variants, save, reopen, undo and export PNG.
# Check every included page, print interior and covers, and inspect the resulting PDF.
# Check a 100% and 200% crop at the same target DPI; the enlarged image reports lower effective DPI.
# Export reference PDF with a missing original; cancel the warning and verify that printing does not start.
# Open BIOS, return to Pages, then switch to Book Preview and back.
