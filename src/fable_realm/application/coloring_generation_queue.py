"""Manage persistent generation queue state without calling providers."""
from copy import deepcopy
from decimal import Decimal, InvalidOperation
from uuid import uuid4
from datetime import datetime, timedelta, timezone

from .coloring_art_settings import effective_art_settings


def money(value):
    try:
        result = Decimal(str(value))
    except (InvalidOperation, ValueError):
        raise ValueError("Enter a non-negative estimate and budget.")
    if not result.is_finite() or result < 0 or result > 10000 or result.as_tuple().exponent < -4:
        raise ValueError("Use a non-negative amount up to 10000 with at most four decimal places.")
    return result


def queue_action(state, action, scene_titles):
    updated = deepcopy(state)
    op = action["op"]
    book = next((entry for entry in updated["books"] if entry["id"] == action.get("book")), None)
    if book is None:
        raise ValueError("This coloring book is unavailable.")
    queue = book.get("generation_queue")
    if op == "queue_create":
        if queue and queue.get("status") in ("running", "paused") and any(
            item["status"] in ("queued", "running", "uncertain") for item in queue["jobs"]
        ):
            raise ValueError("Complete or cancel the current queue first.")
        ids = action.get("pages")
        method = action.get("method")
        if not isinstance(ids, list) or not ids or len(ids) > 100 or any(not isinstance(value, str) for value in ids):
            raise ValueError("Select between 1 and 100 pages.")
        if len(set(ids)) != len(ids) or method not in ("local", "redraw", "generate"):
            raise ValueError("Invalid queue selection.")
        estimate = money(action.get("estimate"))
        budget = money(action.get("budget"))
        if method == "local":
            estimate = Decimal(0)
        elif estimate <= 0 or budget <= 0:
            raise ValueError("Enter a positive estimate per request and a budget.")
        if estimate * len(ids) > budget and method != "local":
            raise ValueError("The estimated total exceeds the budget.")
        pages = {page["id"]: page for page in book["pages"]}
        jobs = []
        for identifier in ids:
            page = pages.get(identifier)
            if not page or not page.get("included", True):
                raise ValueError("A selected page is unavailable or excluded.")
            kind = page["source"]["kind"]
            source_id = page["source"]["id"]
            key = source_id if kind == "scene" else kind + ":" + str(source_id)
            if key not in scene_titles or kind in ("blank", "extra"):
                raise ValueError("A selected page has no available source.")
            if method in ("local", "redraw") and kind != "scene":
                raise ValueError("Local conversion and AI Redraw need scene illustrations.")
            jobs.append({
                "id": uuid4().hex, "page": identifier, "title": page["title"], "status": "queued",
                "source": deepcopy(page["source"]), "difficulty": page.get("difficulty") or book["difficulty"],
                "settings": effective_art_settings(book, page),
            })
        book["generation_queue"] = {
            "id": uuid4().hex, "method": method, "status": "paused", "jobs": jobs,
            "estimate": str(estimate), "budget": str(budget), "attempts": 0,
        }
        return updated

    if not queue or queue["id"] != action.get("queue"):
        raise ValueError("The generation queue has changed.")
    if op == "queue_set_budget":
        if queue["method"] == "local" or queue["status"] != "paused":
            raise ValueError("Pause the paid queue before changing its budget.")
        budget = money(action.get("budget"))
        if budget <= 0 or budget < money(queue["estimate"]) * queue["attempts"]:
            raise ValueError("Budget must cover estimated requests already attempted.")
        queue["budget"] = str(budget)
    elif op == "queue_retry_failed":
        if queue["status"] != "paused" or any(job["status"] in ("running", "uncertain") for job in queue["jobs"]):
            raise ValueError("Pause the queue and resolve interrupted requests first.")
        failed = [job for job in queue["jobs"] if job["status"] == "failed"]
        if not failed:
            raise ValueError("There are no failed requests to retry.")
        if queue["method"] != "local" and money(queue["estimate"]) * (queue["attempts"] + len(failed)) > money(queue["budget"]):
            raise ValueError("Increase the estimated budget before retrying.")
        for job in failed:
            job["status"] = "queued"
            job.pop("error", None)
    elif op == "queue_resume":
        if any(job["status"] in ("running", "uncertain", "failed") for job in queue["jobs"]):
            raise ValueError("Resolve or retry the interrupted request before resuming.")
        if not any(job["status"] == "queued" for job in queue["jobs"]):
            raise ValueError("There are no queued pages.")
        queue["status"] = "running"
    elif op == "queue_pause":
        queue["status"] = "paused"
    elif op == "queue_cancel":
        queue["status"] = "cancelled"
        for job in queue["jobs"]:
            if job["status"] == "queued":
                job["status"] = "cancelled"
    elif op == "queue_begin":
        if queue["status"] != "running" or any(job["status"] in ("running", "uncertain") for job in queue["jobs"]):
            raise ValueError("The queue is not ready to start another request.")
        job = next((item for item in queue["jobs"] if item["status"] == "queued"), None)
        if not job or job["id"] != action.get("job"):
            raise ValueError("The queued page has changed.")
        estimate = money(queue["estimate"])
        if estimate * (queue["attempts"] + 1) > money(queue["budget"]) and queue["method"] != "local":
            raise ValueError("The estimated budget has been reached.")
        job["status"] = "running"
        job["started_at"] = datetime.now(timezone.utc).isoformat()
        queue["attempts"] += 1
    elif op == "queue_finish":
        job = next((item for item in queue["jobs"] if item["id"] == action.get("job")), None)
        if not job or job["status"] != "running":
            raise ValueError("This request is no longer active.")
        variant = action.get("variant")
        if variant:
            page = next((entry for entry in book["pages"] if entry["id"] == job["page"]), None)
            if page is None:
                job["status"] = "failed"
                job["error"] = "The page was removed while generation was running."
                queue["status"] = "paused"
            else:
                page["outline_variants"].append(variant)
                page["active_outline"] = variant["id"]
                job["status"] = "done"
        else:
            job["status"] = "uncertain" if queue["method"] != "local" else "failed"
            job["error"] = str(action.get("error", "Generation failed."))[:300]
            queue["status"] = "paused"
        if queue["status"] != "cancelled" and all(item["status"] in ("done", "cancelled") for item in queue["jobs"]):
            queue["status"] = "completed"
    elif op == "queue_resolve":
        job = next((item for item in queue["jobs"] if item["id"] == action.get("job")), None)
        if not job or job["status"] not in ("running", "uncertain", "failed"):
            raise ValueError("This request does not need attention.")
        if job["status"] == "running":
            try:
                started = datetime.fromisoformat(job["started_at"])
            except (KeyError, ValueError, TypeError):
                started = datetime.now(timezone.utc)
            if datetime.now(timezone.utc) - started < timedelta(minutes=15):
                raise ValueError("The request may still be running. Wait 15 minutes before resolving it.")
        if action.get("acknowledge") is not True:
            raise ValueError("Confirm that you have checked the interrupted request.")
        job["status"] = "cancelled"
        job["error"] = "Marked as finished without a saved result."
        queue["status"] = "paused"
    else:
        raise ValueError("Unknown queue action.")
    return updated


# MANUAL TESTS
# Create a paid queue with a user-entered estimate and confirm the budget limit.
# Interrupt a request, resolve its uncertain status, then resume without repeating it automatically.
