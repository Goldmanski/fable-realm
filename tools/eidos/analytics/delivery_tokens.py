"""Estimate token savings for verified archived EIDOS deliveries."""
import argparse
from dataclasses import dataclass
from importlib.metadata import PackageNotFoundError, version
import sqlite3

from .baseline import METHOD
from .database import DELIVERY_SCHEMA_VERSION, analytics_connection, analytics_reader, database_path
from .delivery_archive import Delivery, DeliveryArchives, delivery_records
from .reports import safe_label
from ..history import repository_key
from ..repository import workspace_root

ENCODING = "o200k_base"
TIKTOKEN_VERSION = "0.12.0"
TOKENIZER = f"tiktoken/{TIKTOKEN_VERSION}/{ENCODING}/ordinary"


@dataclass(frozen=True)
class Estimate:
    delivery: Delivery
    script: int
    package: int


def load_tokenizer():
    from importlib import import_module

    try:
        if version("tiktoken") != TIKTOKEN_VERSION:
            raise ValueError(f"Expected tiktoken=={TIKTOKEN_VERSION}.")
        tiktoken = import_module("tiktoken")
    except (ImportError, PackageNotFoundError) as error:
        raise ValueError(f"Install the optional tokenizer with python -m pip install tiktoken=={TIKTOKEN_VERSION}.") from error
    try:
        return tiktoken.get_encoding(ENCODING)
    except (OSError, ValueError, RuntimeError) as error:
        raise ValueError("Could not load the public o200k_base vocabulary.") from error


def estimate_archives(rows, archives, tokenizer):
    estimates = []
    skipped = []
    for row in rows:
        try:
            script, package = archives.read_pair(row)
            script_tokens = len(tokenizer.encode_ordinary(script.decode("utf-8")))
            package_tokens = len(tokenizer.encode_ordinary(package.decode("utf-8")))
        except (OSError, ValueError):
            skipped.append(row)
            continue
        estimates.append(Estimate(row, script_tokens, package_tokens))
    return estimates, skipped


def store_estimates(root, estimates):
    if not estimates:
        return 0
    if not database_path(root).is_file():
        raise ValueError("The analytics database disappeared before token estimates could be saved.")
    workspace = repository_key(root)
    with analytics_connection(root) as (_, db):
        current = {row.run_id: row for row in delivery_records(db, root)}
        changed = 0
        for item in estimates:
            key = item.delivery.run_id
            row = current.get(key)
            if row is None or row.archive_identity != item.delivery.archive_identity:
                raise ValueError("Delivery metadata changed before saving. Recalculate the report.")
            values = (item.script, item.package, TOKENIZER)
            if row.estimate == values:
                continue
            if row.estimate != (None, None, None):
                raise ValueError("A different estimate is already recorded. Existing measurements were preserved.")
            db.execute(
                """UPDATE delivery_metrics SET baseline_tokens=?, package_tokens=?, tokenizer=?
                   WHERE repository_id=? AND method=? AND run_id=?""", (*values, workspace, METHOD, key),
            )
            changed += 1
    return changed


def print_estimates(estimates, total, title):
    print(title)
    print(f"Tokenizer: {TOKENIZER}")
    print(f"Coverage: {len(estimates)}/{total} delivery pairs")
    print("Update | Script tokens | EIDOS tokens | Estimated reduction")
    for item in estimates:
        print(f"{safe_label(item.delivery.update_id)} | {item.script:,} | {item.package:,} | {item.script-item.package:+,}")
    if estimates:
        script = sum(item.script for item in estimates)
        package = sum(item.package for item in estimates)
        reduction = f"{(script - package) / script:.2%}" if script else "N/A"
        print(f"TOTAL | {script:,} | {package:,} | {script-package:+,} ({reduction})")
    else:
        print("No comparable token measurements.")
    print("Estimates compare artifact text. Codex usage counters are reported separately.")


def saved_estimates(rows):
    return [Estimate(row, row.baseline_tokens, row.package_tokens) for row in rows
            if row.tokenizer == TOKENIZER and row.baseline_tokens is not None and row.package_tokens is not None]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--store", action="store_true", help="Persist verified estimates in existing delivery records.")
    mode.add_argument("--saved", action="store_true", help="Read stored estimates without loading the tokenizer.")
    args = parser.parse_args()
    try:
        root = workspace_root()
        path = database_path(root)
        if not path.is_file():
            raise ValueError("No analytics database.")
        with analytics_reader(path) as (db, schema):
            if schema < DELIVERY_SCHEMA_VERSION:
                raise ValueError("This database does not have delivery history.")
            rows = delivery_records(db, root)
        if args.saved:
            print_estimates(saved_estimates(rows), len(rows), "Stored delivery estimates")
            return 0
        if not rows:
            print_estimates([], 0, "Historical delivery estimates")
            return 0
        estimates, skipped = estimate_archives(rows, DeliveryArchives(root), load_tokenizer())
        print_estimates(estimates, len(rows), "Historical delivery estimates")
        for row in skipped:
            print(f"Skipped unverified pair: {safe_label(row.update_id)}")
        if args.store:
            print(f"Delivery estimates stored: {store_estimates(root, estimates)}")
        return 2 if skipped else 0
    except (ValueError, OSError, sqlite3.Error) as error:
        parser.exit(2, f"{error}\n")


if __name__ == "__main__":
    raise SystemExit(main())
