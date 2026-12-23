import sqlite3
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from tools.eidos.analytics.baseline import METHOD
from tools.eidos.analytics.database import analytics_connection, analytics_reader, database_path
from tools.eidos.analytics.delivery_archive import delivery_records
from tools.eidos.analytics.delivery_tokens import Estimate, TOKENIZER, estimate_archives, saved_estimates, store_estimates
from tools.eidos.history import repository_key


class DeliveryTokenTests(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        home = Path(temporary.name)
        self.root = home / "repo"
        env = patch.dict("os.environ", {"LOCALAPPDATA": str(home / "local")})
        env.start()
        self.addCleanup(env.stop)
        self.workspace = repository_key(self.root)
        with analytics_connection(self.root) as (_, db):
            for run in ("r1", "r2"):
                db.execute(
                    "INSERT INTO delivery_metrics VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, NULL, NULL, NULL)",
                    (run, METHOD, run, self.workspace, "package", "at", "at", "category",
                     "engine", "script", 24, 16),
                )

    def rows(self):
        with analytics_reader(database_path(self.root)) as (db, _):
            return delivery_records(db, self.root)

    def test_counts_exact_text_and_reports_missing_archive(self):
        class Archives:
            def read_pair(self, row):
                if row.run_id == "r2":
                    raise ValueError("archive mismatch")
                return "ąć\r\n".encode(), b"json\n"

        class Tokenizer:
            def __init__(self):
                self.seen = []

            def encode_ordinary(self, value):
                self.seen.append(value)
                return list(value)

        tokenizer = Tokenizer()
        estimates, ignored = estimate_archives(self.rows(), Archives(), tokenizer)
        self.assertEqual(tokenizer.seen, ["ąć\r\n", "json\n"])
        self.assertEqual([(i.script, i.package) for i in estimates], [(4, 5)])
        self.assertEqual([row.run_id for row in ignored], ["r2"])

    def test_store_once_and_rollback_on_conflicting_estimate(self):
        first, second = self.rows()
        with analytics_connection(self.root) as (_, db):
            db.execute("UPDATE delivery_metrics SET tokenizer=?,baseline_tokens=99,package_tokens=50 WHERE run_id='r2'",
                       ("different-tokenizer",))
        with self.assertRaises(ValueError):
            store_estimates(self.root, [Estimate(first, 9, 3), Estimate(second, 9, 3)])
        second_after = self.rows()[1]
        self.assertEqual(second_after.estimate, (99, 50, "different-tokenizer"))
        self.assertEqual(self.rows()[0].estimate, (None, None, None))
        self.assertEqual(store_estimates(self.root, [Estimate(first, 9, 3)]), 1)
        self.assertEqual(store_estimates(self.root, [Estimate(first, 9, 3)]), 0)
        self.assertEqual(self.rows()[0].estimate, (9, 3, TOKENIZER))
        self.assertEqual([item.delivery.run_id for item in saved_estimates(self.rows())], ["r1"])
        with sqlite3.connect(database_path(self.root)) as db:
            self.assertEqual(db.execute("SELECT COUNT(*) FROM token_samples").fetchone()[0], 0)
        db.close()


if __name__ == "__main__":
    unittest.main()
