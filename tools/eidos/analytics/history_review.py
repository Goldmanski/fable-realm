"""Inventory local Codex logs, import metadata and report historical coverage."""
import argparse
from collections import defaultdict
from datetime import date, datetime, time, timedelta, timezone
import os
from pathlib import Path
import sqlite3

from .baseline import METHOD
from .delivery_archive import DeliveryArchives, delivery_records
from .database import (DELIVERY_SCHEMA_VERSION, HISTORY_SCHEMA_VERSION, analytics_reader,
                       database_path, codex_scope, unverified_codex_sessions)
from .reports import count, print_tokens, token_rows
from .session_reader import import_session, session_header
from ..history import repository_key
from ..repository import workspace_root


def prefix_matches(shorter, longer, size):
    with shorter.open("rb") as left, longer.open("rb") as right:
        remaining = size
        while remaining:
            length = min(remaining, 1024 * 1024)
            chunk = left.read(length)
            if len(chunk) != length or chunk != right.read(length):
                return False
            remaining -= length
        return True


def discover_sessions(root, codex_home):
    groups = defaultdict(list)
    unreadable = 0
    for name in ("sessions", "archived_sessions"):
        folder = (codex_home / name).resolve()
        for path in folder.rglob("*.jsonl"):
            try:
                if not path.resolve().is_relative_to(folder) or not path.is_file():
                    continue
                with path.open("rb") as stream:
                    _, session, _, cwd = session_header(stream)
                if cwd == root:
                    groups[session].append((path.stat().st_size, path))
            except (OSError, ValueError):
                unreadable += 1
    selected = {}
    conflicts = 0
    for session, choices in groups.items():
        choices.sort(reverse=True)
        _, longest = choices[0]
        try:
            if all(prefix_matches(path, longest, size) for size, path in choices[1:]):
                selected[session] = longest
            else:
                conflicts += 1
        except OSError:
            unreadable += 1
    return selected, conflicts, unreadable


def local_day_start(day):
    return datetime.combine(day, time.min).astimezone(timezone.utc).isoformat(timespec="microseconds")


def periods(connection, root, version, today):
    repo = repository_key(root)
    end = local_day_start(today + timedelta(days=1))
    print("Local period | Samples | With total | Gaps / resets | Codex tokens | Deliveries | Saved bytes")
    for label, days in (("Today", 1), ("3 days", 3), ("7 days", 7), ("30 days", 30)):
        start = local_day_start(today - timedelta(days=days - 1))
        samples, covered, gaps, resets, tokens = connection.execute(
            f"""SELECT COUNT(*), COUNT(total_tokens),
                      COUNT(CASE WHEN quality='coverage_gap' THEN 1 END),
                      COUNT(CASE WHEN quality='counter_reset' THEN 1 END), SUM(total_tokens)
               FROM token_samples JOIN ai_sessions s USING(session_id)
               WHERE {codex_scope(connection)}=? AND julianday(captured_at)>=julianday(?) AND julianday(captured_at)<julianday(?)""",
            (repo, start, end),
        ).fetchone()
        deliveries, saved = (None, None)
        if version >= DELIVERY_SCHEMA_VERSION:
            deliveries, saved = connection.execute(
                """SELECT COUNT(*), SUM(baseline_bytes-package_bytes) FROM delivery_metrics
                   WHERE repository_id=? AND method=? AND julianday(applied_at)>=julianday(?)
                         AND julianday(applied_at)<julianday(?)""",
                (repo, METHOD, start, end),
            ).fetchone()
        print(f"{label} | {samples} | {covered} | {gaps} / {resets} | {count(tokens)} | "
              f"{count(deliveries)} | {count(saved)}")


def verify_deliveries(connection, root):
    rows = delivery_records(connection, root)
    archives = DeliveryArchives(root)
    verified = 0
    for row in rows:
        try:
            archives.read_pair(row)
        except (OSError, ValueError):
            continue
        verified += 1
    return verified, len(rows)


def known_sessions(path):
    if not path.exists():
        return set()
    with analytics_reader(path) as (connection, _):
        return {row[0] for row in connection.execute("SELECT session_id FROM ai_sessions")}


def show_history(root, path, verify):
    if not path.exists():
        print("No analytics database.")
        return
    with analytics_reader(path) as (connection, version):
        print(f"Analytics schema {version}")
        print("Same-name legacy sessions excluded (unverified workspace):",
              unverified_codex_sessions(connection, root.name))
        if version >= HISTORY_SCHEMA_VERSION:
            print("Sessions without a verified workflow:",
                  connection.execute(
                      f"""SELECT COUNT(*) FROM analytics_unclassified_sessions
                         JOIN ai_sessions s USING(session_id) WHERE {codex_scope(connection)}=?""",
                      (repository_key(root),),
                  ).fetchone()[0])
        periods(connection, root, version, date.today())
        print_tokens(token_rows(connection, repository_key(root), "model", None, None), "model")
        if verify and version >= DELIVERY_SCHEMA_VERSION:
            verified, total = verify_deliveries(connection, root)
            print(f"Reproducible archived package/script pairs: {verified}/{total}")
            print("Delivery comparison is in bytes. Tokenization is a separate step.")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--codex-home", type=Path,
                        default=Path(os.environ.get("CODEX_HOME") or Path.home() / ".codex"))
    parser.add_argument("--import-codex", action="store_true", help="Import or resume the discovered workspace sessions.")
    parser.add_argument("--verify-deliveries", action="store_true", help="Verify archived package/script pairs.")
    args = parser.parse_args()
    try:
        root = workspace_root()
        path = database_path(root)
        sessions, conflicts, unreadable = discover_sessions(root, args.codex_home)
        known = known_sessions(path)
        print(f"Workspace sessions: {len(sessions)} candidates, {len(sessions.keys() - known)} new")
        print(f"Divergent copies: {conflicts}; unreadable or incomplete headers: {unreadable}")
        failures = 0
        if args.import_codex:
            lines = partial = 0
            for source in sessions.values():
                try:
                    _, consumed, pending, _, _ = import_session(root, source, workflow=None)
                except (OSError, ValueError, sqlite3.Error) as error:
                    failures += 1
                    # Import errors describe the failure without emitting JSONL records.
                    print(f"Skipped session: {error}")
                    continue
                lines += consumed
                partial += pending
            print(f"New complete JSONL lines: {lines}; deferred tails: {partial}; failed sessions: {failures}")
        show_history(root, path, args.verify_deliveries)
        return 2 if args.import_codex and (failures or conflicts) else 0
    except (OSError, ValueError, sqlite3.Error) as error:
        parser.exit(2, f"{error}\n")


if __name__ == "__main__":
    raise SystemExit(main())

