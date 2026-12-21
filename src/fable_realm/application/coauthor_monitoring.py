"""Select TARS monitoring messages from local observations."""

from dataclasses import dataclass
from datetime import datetime, timedelta, timezone
import json
import re


FRESHNESS = timedelta(minutes=30)
THRESHOLDS = ((100, "CRITICAL"), (95, "CRITICAL"), (85, "WARNING"), (70, "ADVISORY"), (50, "INFO"))
WINDOWS = {300: "5 h", 10080: "weekly"}
LEVELS = {"INFO": 1, "ADVISORY": 2, "WARNING": 3, "CRITICAL": 4}


@dataclass(frozen=True)
class Notice:
    key: str
    observed_at: str
    severity: str
    message: str
    threshold: int = 0
    period_end: str | None = None


def utc_timestamp(value):
    try:
        moment = datetime.fromisoformat(value)
        if moment.tzinfo is not None:
            return moment.astimezone(timezone.utc)
    except (ValueError, TypeError, OverflowError):
        pass
    return None


def utc_text(moment):
    return moment.isoformat(timespec="microseconds")


def update_notices(records, now):
    notices = []
    for record in records:
        observed = utc_timestamp(record["Updated UTC"])
        if observed is None or observed > now:
            continue
        run_id = record["Run ID"]
        state = record["State"]
        if state != "RECOVERY_REQUIRED" and now - observed > FRESHNESS:
            continue
        kind = "Rollback" if record["Kind"] == "rollback" else "Update"
        if state == "RECOVERY_REQUIRED":
            severity = "CRITICAL"
            message = f"{kind} requires recovery. Inspect run {run_id} in EIDOS ENGINE."
        elif state == "ROLLED_BACK":
            severity = "WARNING"
            message = f"{kind} was interrupted. EIDOS restored the previous file state."
        elif state == "APPLIED" and record["Archive"] == "FAILED":
            state = "ARCHIVE_FAILED"
            severity = "WARNING"
            message = f"{kind} applied, but the package archive failed."
        elif state == "APPLIED":
            severity = "INFO"
            message = f"{kind} applied."
        elif state in ("APPLYING", "PREPARED"):
            state = "STARTED"
            severity = "INFO"
            message = f"{kind} started."
        else:
            continue
        update_id = record["Update"]
        label = update_id if re.fullmatch(r"[a-zA-Z0-9.-]{1,80}", update_id) else run_id
        key = json.dumps(("update", run_id, state))
        notices.append(Notice(key, utc_text(observed), severity, f"{label} · {message}"))
    return notices


def limit_notices(observations, now):
    notices = []
    for limit, slot, _plan, minutes, used, captured, reset in observations:
        if not limit or slot not in ("primary", "secondary") or minutes not in WINDOWS:
            continue
        if type(used) not in (int, float) or not 0 <= used <= 100:
            continue
        observed = utc_timestamp(captured)
        period_end = utc_timestamp(reset)
        if observed is None or period_end is None or not observed <= now < period_end:
            continue
        if now - observed > FRESHNESS or period_end - observed > timedelta(minutes=minutes):
            continue
        for threshold, severity in THRESHOLDS:
            if used >= threshold:
                key = json.dumps(("limit", limit, slot, minutes))
                window = WINDOWS[minutes]
                status = "exhausted" if threshold == 100 else f"{used:g}% used"
                message = (
                    f"Codex {window} limit: {status} in the latest imported sample "
                    f"(threshold {threshold}%). Reset recorded for {period_end:%Y-%m-%d %H:%M} UTC."
                )
                notices.append(Notice(key, utc_text(observed), severity, message, threshold, utc_text(period_end)))
                break
    return notices
