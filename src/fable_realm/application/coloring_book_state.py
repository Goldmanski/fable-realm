"""Manage printable coloring book drafts independently of the source story."""
from copy import deepcopy
import base64
import binascii
from uuid import uuid4
from datetime import datetime, timezone
from .coloring_art_settings import normalized_art_settings
from .coloring_page_design import validate_layout
from .coloring_publication import EXTRA_TEMPLATES, validate_cover
from .coloring_layer_validation import validate_color_layer
from .coloring_generation_queue import queue_action

DIFFICULTIES = ("Little Artists", "Kids", "Junior", "Standard", "Advanced", "Expert")
KINDS = ("story", "collection", "custom")


def new_coloring_state():
    return {"books": [], "active": None}


def _page(scene_id=None, source_title="Blank page"):
    return {
        "id": uuid4().hex,
        "source": {"kind": "scene" if scene_id is not None else "blank", "id": scene_id},
        "title": source_title, "included": True, "difficulty": "",
        "outline_variants": [], "active_outline": None, "color_layer": None,
        "layout": {},
    }


def _apply_coloring_action(state, action, scene_titles):
    """Apply one validated edit to a copy, keeping the previous draft intact on error."""
    updated = deepcopy(state)
    books = updated["books"]
    operation = action.get("op")
    if isinstance(operation, str) and operation.startswith("queue_"):
        return queue_action(state, action, scene_titles)
    if operation == "create":
        title = action.get("title")
        kind = action.get("kind")
        difficulty = action.get("difficulty")
        if not isinstance(title, str) or not title.strip() or len(title) > 100:
            raise ValueError("Enter a title of 1–100 characters.")
        if kind not in KINDS or difficulty not in DIFFICULTIES:
            raise ValueError("Choose a project type and difficulty.")
        if len(books) >= 40:
            raise ValueError("This story already has 40 coloring books.")
        pages = []
        if kind == "custom":
            pages.append(_page())
        elif kind == "story":
            scene_count = sum(not key.startswith(("character:", "location:", "artifact:")) for key in scene_titles)
            if scene_count > 600:
                raise ValueError("Choose Collection to select up to 600 scenes.")
            for scene_id, scene_title in scene_titles.items():
                if not scene_id.startswith(("character:", "location:", "artifact:")):
                    pages.append(_page(scene_id, scene_title))
        book = {
            "id": uuid4().hex, "title": title.strip(), "kind": kind, "difficulty": difficulty,
            "pages": pages, "selected": pages[0]["id"] if pages else None, "publication": {},
        }
        books.append(book)
        updated["active"] = book["id"]
        return updated

    if operation == "library_metadata":
        book = next((entry for entry in books if entry["id"] == action.get("book")), None)
        page = next((entry for entry in book.get("pages", []) if entry["id"] == action.get("page")), None) if book else None
        variant = action.get("variant")
        if not page or not any(item.get("id") == variant for item in page.get("outline_variants", [])) or not (page.get("color_layers") or {}).get(variant, {}).get("image"):
            raise ValueError("This saved work is unavailable.")
        name, favorite = action.get("name"), action.get("favorite")
        if not isinstance(name, str) or len(name) > 80 or not isinstance(favorite, bool):
            raise ValueError("Invalid work name or favorite setting.")
        page.setdefault("work_metadata", {})[variant] = {"name": name.strip(), "favorite": favorite}
        return updated

    if operation == "library_open":
        book = next((entry for entry in books if entry["id"] == action.get("book")), None)
        page = next((entry for entry in book.get("pages", []) if entry["id"] == action.get("page")), None) if book else None
        variant = action.get("variant")
        if not page or not any(item.get("id") == variant for item in page.get("outline_variants", [])) or not (page.get("color_layers") or {}).get(variant, {}).get("image"):
            raise ValueError("This saved work is unavailable.")
        updated["active"] = book["id"]
        book["selected"] = page["id"]
        page["active_outline"] = variant
        return updated

    if operation == "open":
        if any(book["id"] == action.get("book") for book in books):
            updated["active"] = action["book"]
            return updated
        raise ValueError("This coloring book is unavailable.")

    book = next((entry for entry in books if entry["id"] == updated["active"]), None)
    if book is None:
        raise ValueError("Open a coloring book first.")
    pages = book["pages"]
    additions = []
    if operation == "add":
        scenes = action.get("scenes")
        if not isinstance(scenes, list) or not scenes or any(not isinstance(key, str) for key in scenes):
            raise ValueError("Select at least one scene.")
        if any(key not in scene_titles or key.startswith(("character:", "location:", "artifact:")) for key in scenes):
            raise ValueError("Some selected scenes are no longer available.")
        selected = set(scenes)
        for key, title in scene_titles.items():
            if key in selected:
                additions.append(_page(key, title))
    elif operation == "rename_page":
        title = action.get("title")
        selected_page = next((entry for entry in pages if entry["id"] == action.get("page")), None)
        if not selected_page or selected_page.get("reverse_of"):
            raise ValueError("This page is unavailable.")
        if not isinstance(title, str) or not title.strip() or len(title) > 100:
            raise ValueError("Enter a title of 1–100 characters.")
        selected_page["title"] = title.strip()
        return updated
    elif operation == "import_image":
        from .coloring_outline import normalized_png
        encoded = action.get("image")
        title = action.get("title")
        if not isinstance(title, str) or not title.strip() or len(title) > 100:
            raise ValueError("Enter a title of 1–100 characters.")
        if not isinstance(encoded, str) or len(encoded) > 12_000_000 or not encoded.startswith(("data:image/png;base64,", "data:image/jpeg;base64,")):
            raise ValueError("Choose a PNG or JPEG up to 8 MB.")
        try:
            raw = base64.b64decode(encoded.split(",", 1)[1], validate=True)
            if len(raw) > 8 * 1024 * 1024:
                raise ValueError("The image exceeds 8 MB.")
            image = normalized_png(raw)
        except (ValueError, OSError, binascii.Error) as error:
            raise ValueError("Could not read the PNG or JPEG image.") from error
        new_page = _page()
        variant_id = uuid4().hex
        new_page.update(title=title.strip(), source={"kind": "import", "id": new_page["id"]})
        new_page["outline_variants"] = [{"id": variant_id, "method": "local", "image": "data:image/png;base64," + base64.b64encode(image).decode("ascii")}]
        new_page["active_outline"] = variant_id
        additions.append(new_page)
    elif operation == "bulk_include":
        selected = action.get("pages")
        included = action.get("included")
        if not isinstance(selected, list) or not selected or not isinstance(included, bool):
            raise ValueError("Select pages and an inclusion state.")
        by_id = {entry["id"]: entry for entry in pages}
        if any(identifier not in by_id or by_id[identifier].get("reverse_of") for identifier in selected):
            raise ValueError("A selected page is unavailable.")
        for identifier in set(selected):
            by_id[identifier]["included"] = included
        return updated
    elif operation == "add_archive":
        items = action.get("items")
        if not isinstance(items, list) or not items or any(not isinstance(key, str) for key in items):
            raise ValueError("Select at least one archive element.")
        unique = list(dict.fromkeys(items))
        for key in unique:
            kind, separator, identifier = key.partition(":")
            if not separator or kind not in ("character", "location", "artifact") or key not in scene_titles:
                raise ValueError("An archive element is unavailable.")
            page = _page()
            page["source"] = {"kind": kind, "id": identifier}
            page["title"] = scene_titles[key]
            additions.append(page)
    elif operation == "add_extra":
        template = action.get("template")
        if template not in EXTRA_TEMPLATES:
            raise ValueError("Choose a valid extra-page template.")
        title, text = EXTRA_TEMPLATES[template]
        extra = _page()
        extra.update(title=title, source={"kind": "extra", "id": template}, page_text=text)
        additions.append(extra)
    elif operation == "blank":
        additions.append(_page())
    elif operation == "blank_reverse":
        value = action.get("value")
        if not isinstance(value, bool):
            raise ValueError("Invalid blank reverse setting.")
        book["blank_reverse"] = value
        if not value:
            removed = {entry["id"] for entry in pages if entry.get("reverse_of")}
            book["pages"] = [entry for entry in pages if not entry.get("reverse_of")]
            if book["selected"] in removed:
                book["selected"] = book["pages"][0]["id"] if book["pages"] else None
        return updated
    elif operation == "book_cover":
        available = {key for key in scene_titles if not key.startswith(("character:", "location:", "artifact:"))}
        book["cover"] = validate_cover(action.get("cover"), available)
        return updated
    elif operation == "book_design":
        book["design"] = validate_layout(action.get("design"))
        text = action.get("text")
        if not isinstance(text, str) or len(text) > 2000:
            raise ValueError("Page text can contain at most 2,000 characters.")
        page = next((entry for entry in pages if entry["id"] == action.get("page")), None)
        if page is None:
            raise ValueError("This page is unavailable.")
        page["page_text"] = text
        return updated
    elif operation == "book_art_settings":
        book["art_settings"] = normalized_art_settings(action.get("settings"), partial=True)
        return updated
    elif operation == "book_difficulty":
        difficulty = action.get("value")
        if difficulty not in DIFFICULTIES:
            raise ValueError("Choose a valid difficulty.")
        book["difficulty"] = difficulty
        return updated
    else:
        index = next((i for i, page in enumerate(pages) if page["id"] == action.get("page")), None)
        if index is None:
            raise ValueError("This page is unavailable.")
        page = pages[index]
        if page.get("reverse_of") and operation in ("duplicate", "exclude", "remove", "move"):
            raise ValueError("This blank reverse follows its illustration automatically.")
        if operation == "select":
            book["selected"] = page["id"]
        elif operation == "duplicate":
            duplicate = deepcopy(page)
            duplicate["id"] = uuid4().hex
            if len(pages) >= 600:
                raise ValueError("A coloring book can contain up to 600 pages.")
            pages.insert(index + 1, duplicate)
            book["selected"] = duplicate["id"]
        elif operation == "exclude":
            page["included"] = not page["included"]
        elif operation == "remove":
            pages.pop(index)
            if book["selected"] == page["id"]:
                book["selected"] = pages[min(index, len(pages) - 1)]["id"] if pages else None
        elif operation == "move":
            real_pages = [entry for entry in pages if not entry.get("reverse_of")]
            automatic = [entry for entry in pages if entry.get("reverse_of")]
            source_index = real_pages.index(page)
            where = action.get("where")
            if where in ("up", "down"):
                destination = source_index + (-1 if where == "up" else 1)
                destination = max(0, min(len(real_pages) - 1, destination))
            else:
                destination = next((i for i, target in enumerate(real_pages) if target["id"] == action.get("target")), None)
                if destination is None:
                    raise ValueError("Move the page relative to another non-automatic page.")
            real_pages.insert(destination, real_pages.pop(source_index))
            pages[:] = real_pages + automatic
            book["selected"] = page["id"]
        elif operation == "save_outline":
            variant = action.get("variant")
            required = {"id", "method", "image"}
            allowed = required | {"settings", "difficulty", "created_at"}
            if not isinstance(variant, dict) or not required.issubset(variant) or not set(variant).issubset(allowed):
                raise ValueError("Invalid outline.")
            if variant["method"] not in ("local", "redraw", "generate"):
                raise ValueError("Invalid outline method.")
            image = variant["image"]
            if not isinstance(image, str) or not image.startswith("data:image/png;base64,") or len(image) > 11_200_000:
                raise ValueError("Invalid outline image.")
            if "settings" in variant:
                variant["settings"] = normalized_art_settings(variant["settings"])
            if "difficulty" in variant and variant["difficulty"] not in DIFFICULTIES:
                raise ValueError("Invalid outline difficulty.")
            if "created_at" in variant and (not isinstance(variant["created_at"], str) or len(variant["created_at"]) > 40):
                raise ValueError("Invalid outline date.")
            page["outline_variants"].append(variant)
            page["active_outline"] = variant["id"]
        elif operation == "save_coloring":
            variant_id = action.get("variant")
            if not any(item.get("id") == variant_id for item in page.get("outline_variants", [])):
                raise ValueError("This outline is unavailable.")
            if page.get("active_outline") != variant_id:
                raise ValueError("The active outline changed. Reopen this page.")
            image = validate_color_layer(action.get("image"))
            page.setdefault("color_layers", {})[variant_id] = {
                "image": image, "updated_at": datetime.now(timezone.utc).isoformat(),
            }
        elif operation == "save_coloring_version":
            variant_id = action.get("variant")
            if variant_id != page.get("active_outline") or not any(item.get("id") == variant_id for item in page.get("outline_variants", [])):
                raise ValueError("The active outline changed. Reopen this page.")
            name = action.get("name")
            if not isinstance(name, str) or not name.strip() or len(name) > 80:
                raise ValueError("Enter a version name of 1–80 characters.")
            versions = page.setdefault("color_versions", {}).setdefault(variant_id, [])
            if len(versions) >= 5:
                raise ValueError("This outline already has five saved versions. Delete one first.")
            versions.append({"id": uuid4().hex, "name": name.strip(),
                "image": validate_color_layer(action.get("image")),
                "created_at": datetime.now(timezone.utc).isoformat()})
        elif operation == "delete_coloring_version":
            variant_id = action.get("variant")
            versions = page.get("color_versions", {}).get(variant_id, [])
            version = next((entry for entry in versions if entry.get("id") == action.get("version")), None)
            if version is None:
                raise ValueError("This coloring version is unavailable.")
            versions.remove(version)
        elif operation == "activate_outline":
            variant_id = action.get("variant")
            if not any(item.get("id") == variant_id for item in page.get("outline_variants", [])):
                raise ValueError("This outline is unavailable.")
            page["active_outline"] = variant_id
        elif operation == "page_design":
            page["design"] = validate_layout(action.get("design"))
            text = action.get("text")
            if not isinstance(text, str) or len(text) > 2000:
                raise ValueError("Page text can contain at most 2,000 characters.")
            page["page_text"] = text
        elif operation == "page_art_settings":
            page["art_settings"] = normalized_art_settings(action.get("settings"), partial=True)
        elif operation == "page_difficulty":
            value = action.get("value")
            if value != "" and value not in DIFFICULTIES:
                raise ValueError("Choose a valid difficulty.")
            page["difficulty"] = value
        else:
            raise ValueError("Unknown coloring book action.")

    if additions:
        if len(pages) + len(additions) > 600:
            raise ValueError("A coloring book can contain up to 600 pages.")
        pages.extend(additions)
        book["selected"] = additions[0]["id"]
    return updated


def synchronize_reverse_pages(state):
    """Maintain one blank reverse immediately after each included illustration page."""
    for book in state["books"]:
        if not book.get("blank_reverse"):
            continue
        pages = book["pages"]
        known = {page.get("reverse_of"): page for page in pages if page.get("reverse_of")}
        ordered = []
        for page in pages:
            if page.get("reverse_of"):
                continue
            ordered.append(page)
            if page.get("included", True) and page["source"]["kind"] in ("scene", "character", "location", "artifact", "import"):
                reverse = known.get(page["id"])
                if reverse is None:
                    reverse = _page()
                    reverse.update(title="Blank reverse", source={"kind": "extra", "id": "blank"},
                                   page_text="", reverse_of=page["id"])
                ordered.append(reverse)
        if len(ordered) > 600:
            raise ValueError("Blank reverse pages would exceed the 600-page limit.")
        book["pages"] = ordered
        if book["selected"] and not any(page["id"] == book["selected"] for page in ordered):
            book["selected"] = ordered[0]["id"] if ordered else None
    return state


def apply_coloring_action(state, action, scene_titles):
    updated = _apply_coloring_action(state, action, scene_titles)
    return synchronize_reverse_pages(updated)


# MANUAL TESTS
# Create a story draft. Add scenes, duplicate one and move it above the original.
# Exclude one page, remove another and verify the source scenes are unchanged.
