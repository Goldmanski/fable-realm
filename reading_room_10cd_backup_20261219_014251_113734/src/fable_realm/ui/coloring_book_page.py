"""Coloring book workspace embedded beside the Reading Room TARS panel."""
import logging
from pathlib import Path

import streamlit as st
import streamlit.components.v1 as components

from ._assets import read_ui_asset
from .book_preview import _book_image
from ..application.coloring_book_state import DIFFICULTIES, new_coloring_state
from ..infrastructure.coloring_book_repository import coloring_book_drafts

_workspace = components.declare_component(
    "fable_coloring_book", path=str(Path(__file__).parent / "coloring_book_frontend")
)


def render_coloring_book(title, scenes, load_image, project_id, user_id, scope):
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
            "illustrated": scene.illustration_id is not None,
        })

    storage_key = f"coloring_workspace_{scope}"
    session = st.session_state.get(storage_key)
    if session is None:
        session = _load_coloring_state(project_id, user_id)
        st.session_state[storage_key] = session

    state = session["state"]
    book = next((entry for entry in state["books"] if entry["id"] == state["active"]), None)
    image = ""
    if book:
        page = next((item for item in book["pages"] if item["id"] == book["selected"]), None)
        if page and page["source"]["kind"] == "scene":
            scene = scene_objects.get(page["source"]["id"])
            if scene and scene.illustration_id is not None:
                image = _book_image(load_image(scene), max_size=(1100, 1100))

    st.html(read_ui_asset("book_preview_layout.html"))
    st.html(read_ui_asset("coloring_book_layout.html"))
    with st.container(key="rr_book"):
        action = _workspace(
            scope=scope, revision=session["revision"], state=state, ack=session.get("ack"),
            message=session.get("message", ""), unavailable=session.get("unavailable", False),
            title=title, scenes=scene_items, image=image, difficulties=DIFFICULTIES,
            key=f"coloring_workspace_widget_{scope}", default=None,
        )
    if isinstance(action, dict) and action.get("scope") == scope:
        identifier = action.get("id")
        if isinstance(identifier, str) and len(identifier) == 36 and identifier != session.get("ack"):
            st.session_state[storage_key] = _apply_coloring_request(
                project_id, user_id, action, scene_titles, session
            )
            st.rerun()

    return f'<div class="rr-coloring-panel" data-coloring-scope="{scope}" aria-label="Coloring Book page collection"></div>'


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
# Open BIOS, return to Pages, then switch to Book Preview and back.
