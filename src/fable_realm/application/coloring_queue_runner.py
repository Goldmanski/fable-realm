from copy import copy
from datetime import datetime, timezone
import base64
import logging
from uuid import uuid4

from .coloring_outline import ai_outline, local_outline


def queue_step(repository, project_id, user_id, action, scene_titles, source_objects, load_image, provider, usage_service):
    """Claim one job before invoking a provider, then commit its result."""
    revision, state = repository(project_id, user_id)
    if revision != action.get("revision"):
        raise ValueError("This draft changed in another tab. Refresh the queue.")
    book = next((entry for entry in state["books"] if entry["id"] == action.get("book")), None)
    if not book:
        raise ValueError("This coloring book is unavailable.")
    queue = book.get("generation_queue")
    if not queue or queue["id"] != action.get("queue"):
        raise ValueError("The generation queue has changed.")
    job = next((item for item in queue["jobs"] if item["id"] == action.get("job")), None)
    if not job:
        raise ValueError("This queue item is unavailable.")
    kind = job["source"]["kind"]
    identifier = job["source"]["id"]
    key = identifier if kind == "scene" else kind + ":" + str(identifier)
    source = source_objects.get(key)
    if source is None:
        raise ValueError("The source for this page is no longer available.")
    page = next((entry for entry in book["pages"] if entry["id"] == job["page"]), None)
    if not page or page["source"] != job["source"]:
        raise ValueError("The source page has changed.")
    image = None
    if queue["method"] in ("local", "redraw"):
        image = load_image(source)
        if image is None:
            raise ValueError("This page has no readable source illustration.")
    if queue["method"] != "local" and provider is None:
        raise ValueError("The AI image provider is unavailable.")

    revision, state = repository(project_id, user_id, {
        "op": "queue_begin", "revision": revision, "book": book["id"], "queue": queue["id"], "job": job["id"],
    }, scene_titles)

    try:
        if queue["method"] == "local":
            result = local_outline(image, settings=job["settings"])
        else:
            # A timeout may mean the server processed the request. Avoid automatic paid retries.
            safe_provider = copy(provider)
            safe_provider.client = provider.client.with_options(max_retries=0)
            result = ai_outline(safe_provider, source, job["difficulty"], queue["method"], image, job["settings"],
                                usage_service=usage_service, user_id=user_id, project_id=project_id)
        variant = {
            "id": uuid4().hex, "method": queue["method"],
            "image": "data:image/png;base64," + base64.b64encode(result).decode("ascii"),
            "settings": job["settings"], "difficulty": job["difficulty"],
            "created_at": datetime.now(timezone.utc).isoformat(),
        }
        outcome = {"variant": variant}
    except Exception:
        logging.getLogger(__name__).exception("Coloring queue request failed.")
        outcome = {"variant": None, "error": "Generation failed or its result could not be retrieved."}

    # Another session may edit the book while the request runs. Re-read and merge the outcome.
    for attempt in range(3):
        try:
            revision, state = repository(project_id, user_id)
            revision, state = repository(project_id, user_id, {
                "op": "queue_finish", "revision": revision, "book": book["id"],
                "queue": queue["id"], "job": job["id"], **outcome,
            }, scene_titles)
            return revision, state
        except ValueError as error:
            if "changed in another tab" not in str(error) or attempt == 2:
                raise
    raise ValueError("The result could not be saved.")


# MANUAL TESTS
# Run local jobs and AI jobs against a test provider and verify each page is saved.
# Interrupt an AI request, refresh, and verify it is never automatically repeated.
