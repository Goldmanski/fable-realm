"""Observe Codex session metadata and account limits without writing analytics."""
from datetime import datetime, timezone
from hashlib import sha256
import os
from pathlib import Path
import sys
import time

from .app_server import ConnectionLost, RequestDenied, connect
from .session_reader import decode, identifier, label, mapping, number, read_line, reset_time, verify_anchor

FIELDS = (
    ("Input", "inputTokens", "input_tokens"),
    ("Cached input", "cachedInputTokens", "cached_input_tokens"),
    ("Output", "outputTokens", "output_tokens"),
    ("Reasoning output", "reasoningOutputTokens", "reasoning_output_tokens"),
    ("Total", "totalTokens", "total_tokens"),
)


def now():
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def format_value(value):
    return "N/A" if value is None else f"{value:,}"


def window_values(data, live):
    minutes, used, reset = ("windowDurationMins", "usedPercent", "resetsAt") if live else (
        "window_minutes", "used_percent", "resets_at",
    )
    result = {}
    for slot in ("primary", "secondary"):
        reading = mapping(data.get(slot))
        if not reading:
            continue
        percent = reading.get(used)
        if type(percent) not in (int, float) or not 0 <= percent <= 100:
            percent = None
        result[slot] = (number(reading.get(minutes)), percent, number(reading.get(reset)))
    return result


def estimate(result, thread_id):
    usage = mapping(result.get("threadUsage"))
    if usage.get("threadId") != thread_id or not isinstance(usage.get("groups"), list):
        return None
    groups = usage["groups"]
    if not groups:
        return None
    counters = {}
    for name, key, _ in FIELDS:
        values = [number(mapping(group).get(key)) for group in groups]
        counters[name] = sum(values) if all(value is not None for value in values) else None
    if all(value is None for value in counters.values()):
        return None
    return counters


class Rollout:
    """Track only the latest local technical observation for one selected file."""
    def __init__(self, path, root):
        if path.suffix.lower() != ".jsonl" or not path.is_file():
            raise ValueError("Select one regular Codex session JSONL file.")
        self.path = path
        with path.open("rb") as stream:
            header = read_line(stream)
        if not header.endswith(b"\n"):
            raise ValueError("Expected complete Codex session metadata.")
        event = decode(header, 0)
        meta = mapping(event.get("payload"))
        cwd = meta.get("cwd")
        if event.get("type") != "session_meta" or not isinstance(cwd, str) or Path(cwd).resolve() != root:
            raise ValueError("The selected JSONL is not a session from this workspace.")
        self.thread_id = identifier(meta.get("id"))
        self.offset = len(header)
        self.anchor_start = 0
        self.anchor = sha256(header).hexdigest()
        self.tokens = None
        self.limits = None

    def scan(self):
        with self.path.open("rb") as stream:
            verify_anchor(stream, self.anchor_start, self.offset, self.anchor)
            while raw := read_line(stream):
                if not raw.endswith(b"\n"):
                    break
                event = decode(raw, self.offset)
                payload = mapping(event.get("payload"))
                if event.get("type") == "event_msg" and payload.get("type") == "token_count":
                    timestamp = event.get("timestamp")
                    recorded = str(timestamp) if isinstance(timestamp, str) and timestamp.isprintable() else "unknown time"
                    info = mapping(payload.get("info"))
                    total = mapping(info.get("total_token_usage"))
                    if total:
                        self.tokens = recorded, {name: number(total.get(key)) for name, _, key in FIELDS}
                    limits = mapping(payload.get("rate_limits"))
                    windows = window_values(limits, live=False)
                    if windows:
                        self.limits = recorded, label(limits.get("plan_type")), windows
                self.anchor_start = self.offset
                self.offset = stream.tell()
                self.anchor = sha256(raw).hexdigest()


def read_thread(server, thread_id):
    thread = mapping(server.request("thread/read", {"threadId": thread_id, "includeTurns": False}).get("thread"))
    if thread.get("id") != thread_id:
        raise ValueError("App Server returned a different thread.")
    return label(mapping(thread.get("status")).get("type")) or "unknown"


def read_usage(server, thread_id):
    return estimate(server.request("account/usage/read", {"threadId": thread_id}), thread_id)


def read_limits(server):
    response = server.request("account/rateLimits/read", None)
    data = mapping(mapping(response.get("rateLimitsByLimitId")).get("codex"))
    if not data:
        data = mapping(response.get("rateLimits"))
    windows = window_values(data, live=True)
    if not windows:
        return None
    return label(data.get("planType")), label(data.get("limitId")) or "codex", windows


def reset_slots(previous, current):
    if previous is None or previous[1] != current[1]:
        return []
    found = []
    for slot, sample in current[2].items():
        old = previous[2].get(slot)
        minutes, used, reset = sample
        if (
            old is not None and minutes is not None and old[0] == minutes
            and None not in (old[1], old[2], used, reset)
            and used < old[1] and reset_time(reset) and reset_time(old[2])
            and reset - old[2] > 60
        ):
            found.append(slot)
    return found


def show_windows(windows):
    for slot, (minutes, used, resets) in windows.items():
        usage = f"{used:g}% used, {100-used:g}% left" if used is not None else "usage N/A"
        title = "5h" if minutes == 300 else "weekly" if minutes == 10080 else slot
        print(f"  {title} ({format_value(minutes)} min): {usage} | reset UTC {reset_time(resets) or 'N/A'}")


def display(thread_id, cache, failures, rollout, lost=None, resets=()):
    if lost:
        print(f"Connection lost: {lost}")
    if rollout:
        try:
            rollout.scan()
        except (OSError, ValueError):
            print("Local JSONL source changed or could not be read.")
            rollout = None

    def observation(section):
        item = cache.get(section)
        if item is None:
            reason = failures.get(section, "no observation")
            print(f"{section}: UNAVAILABLE ({reason})")
            return None
        timestamp, data = item
        state = "STALE" if lost or section in failures else "LIVE"
        print(f"{section}: {state} (App Server, {timestamp})")
        return data

    print(f"Thread: {thread_id}")
    status = observation("Session")
    if status:
        print(f"  Runtime status: {status}")
    tokens = observation("Thread estimate")
    if tokens:
        print("  " + " | ".join(f"{key}: {format_value(value)}" for key, value in tokens.items()))
    if rollout and rollout.tokens and (tokens is None or lost or "Thread estimate" in failures):
        timestamp, local = rollout.tokens
        print(f"Tokens: LAST OBSERVED (local JSONL, {timestamp})")
        print("  " + " | ".join(f"{key}: {format_value(value)}" for key, value in local.items()))
    limits = observation("Account limits")
    if limits:
        plan, limit_id, windows = limits
        print(f"  Plan: {plan or 'N/A'} | limit: {limit_id}")
        show_windows(windows)
    for slot in resets:
        print(f"Limit reset observed: {slot}")
    if rollout and rollout.limits and (limits is None or lost or "Account limits" in failures):
        timestamp, plan, windows = rollout.limits
        print(f"Limits: LAST OBSERVED (local JSONL, {timestamp}, plan {plan or 'N/A'})")
        show_windows(windows)
    sys.stdout.flush()


def monitor(command, timeout, thread_id, rollout=None, watch=None):
    cache = {}
    failures = {}
    try:
        with connect(command, timeout) as server:
            while True:
                failures = {}
                resets = []
                reads = {
                    "Session": lambda: read_thread(server, thread_id),
                    "Thread estimate": lambda: read_usage(server, thread_id),
                    "Account limits": lambda: read_limits(server),
                }
                for section, read in reads.items():
                    try:
                        data = read()
                        if data is None:
                            failures[section] = "App Server returned no data for this section"
                            continue
                        if section == "Account limits":
                            previous = cache.get(section)
                            resets = reset_slots(previous[1] if previous else None, data)
                        cache[section] = (now(), data)
                    except (RequestDenied, ValueError) as error:
                        failures[section] = str(error)
                display(thread_id, cache, failures, rollout, resets=resets)
                if watch is None:
                    return 0 if len(failures) < len(reads) else 2
                time.sleep(watch)
    except (ConnectionLost, OSError) as error:
        reason = str(error) if isinstance(error, ConnectionLost) else type(error).__name__
        display(thread_id, cache, failures, rollout, lost=reason)
        return 1
    except KeyboardInterrupt:
        print("Codex observation stopped.")
        return 0


def show_status(root, args):
    rollout = Rollout(args.session, root) if args.session is not None else None
    thread_id = args.thread if args.thread is not None else rollout.thread_id if rollout else os.environ.get("CODEX_THREAD_ID")
    if not thread_id:
        raise ValueError("Select --thread or --session when CODEX_THREAD_ID is unavailable.")
    thread_id = identifier(thread_id)
    if rollout and rollout.thread_id != thread_id:
        raise ValueError("The selected thread and JSONL session differ.")
    if not 1 <= args.timeout <= 60 or args.watch is not None and not 1 <= args.watch <= 3600:
        raise ValueError("Use a timeout of 1–60 seconds and a watch interval of 1–3600 seconds.")
    command = ["codex", "app-server"]
    command += ["proxy"] if args.transport == "proxy" else ["--listen", "stdio://"]
    return monitor(command, args.timeout, thread_id, rollout, args.watch)
