import json
from datetime import datetime, timedelta, timezone
from pathlib import Path
import tempfile
from threading import Thread
import unittest
from unittest.mock import patch
from urllib.error import HTTPError
from urllib.request import Request, urlopen

from tools.eidos.analytics.database import analytics_connection, database_path
from tools.eidos.analytics.task_statistics import task_statistics
from tools.eidos.analytics.task_store import record_event, record_invocation, record_task, record_token_measurement
from tools.eidos.history import repository_key
from tools.eidos.tool_server import create_server


class TaskStatisticsTests(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        home = Path(temporary.name).resolve()
        self.root = home / "repo"
        self.root.mkdir()
        self.workspace = repository_key(self.root)
        self.task = "test-task-000000000001"
        self.stamp = datetime(2026, 12, 22, tzinfo=timezone.utc)
        environment = patch.dict("os.environ", {"LOCALAPPDATA": str(home / "local")})
        environment.start()
        self.addCleanup(environment.stop)

    def test_is_read_only_when_database_or_task_is_missing(self):
        self.assertEqual(task_statistics(self.root, {"task_id": self.task}), {"task_id": self.task, "found": False})
        self.assertFalse(database_path(self.root).exists())
        with analytics_connection(self.root) as (_, db):
            record_task(db, workspace_id="other-project", task_id=self.task, started_at=self.stamp)
        before = database_path(self.root).read_bytes()
        self.assertFalse(task_statistics(self.root, {"task_id": self.task})["found"])
        self.assertEqual(database_path(self.root).read_bytes(), before)

    def test_task_counts_and_latest_reported_tokens_without_summing_estimates(self):
        with analytics_connection(self.root) as (_, db):
            scope = {"workspace_id": self.workspace, "task_id": self.task}
            record_task(db, **scope, started_at=self.stamp)
            for identity, model in (("r1", "instant"), ("r2", "thinking")):
                record_invocation(db, **scope, source="chrome-chatgpt", source_id=identity,
                                  model=model, provider="chatgpt", started_at=self.stamp)
            for index, (kind, reply) in enumerate((
                ("reply_context_request", "r1"), ("reply_draft", "r2"), ("supplement_prepared", None),
                ("supplement_attached", None), ("preview_passed", "r2"), ("preview_rejected", "r1"),
            )):
                record_event(db, **scope, source="chrome-chatgpt", source_id=f"event-{index}", kind=kind,
                             occurred_at=self.stamp, invocation_source="chrome-chatgpt" if reply else None,
                             invocation_id=reply)
            measurement = dict(workspace_id=self.workspace, source="adapter", invocation_source="chrome-chatgpt",
                               invocation_id="r2", method="provider")
            record_token_measurement(db, **measurement, source_id="old", provenance="reported",
                                     captured_at=self.stamp, input_tokens=7, total_tokens=7)
            record_token_measurement(db, **measurement, source_id="new", provenance="reported",
                                     captured_at=self.stamp + timedelta(seconds=1), input_tokens=10, total_tokens=15)
            record_token_measurement(db, **measurement, source_id="estimate", provenance="estimated",
                                     captured_at=self.stamp + timedelta(seconds=2), input_tokens=100, total_tokens=150)
        payload = task_statistics(self.root, {"task_id": self.task})
        self.assertEqual((payload["responses"], payload["invocations"]), (2, 2))
        self.assertEqual([(row["model"], row["count"]) for row in payload["models"]], [("instant", 1), ("thinking", 1)])
        self.assertEqual(payload["events"]["supplement_attached"], 1)
        self.assertEqual(payload["events"]["preview_passed"], 1)
        self.assertEqual(payload["events"]["preview_rejected"], 1)
        self.assertEqual(payload["reported"]["input"], {"tokens": 10, "count": 1})
        self.assertEqual(payload["reported"]["output"], {"tokens": None, "count": 0})
        self.assertEqual(payload["reported"]["total"], {"tokens": 15, "count": 1})

    def test_authenticated_http_route_and_exact_body(self):
        with create_server(self.root, 0, [], []) as server:
            runner = Thread(target=server.serve_forever)
            runner.start()
            try:
                def fetch(payload, token):
                    request = Request(f"http://127.0.0.1:{server.server_port}/v1/analytics-task",
                                      data=json.dumps(payload).encode(),
                                      headers={"Content-Type": "application/json", "Authorization": "Bearer " + token})
                    with urlopen(request, timeout=3) as response:
                        return json.load(response)

                with self.assertRaises(HTTPError) as failed:
                    fetch({"task_id": self.task}, "invalid")
                self.assertEqual(failed.exception.code, 401)
                failed.exception.close()
                with self.assertRaises(HTTPError) as failed:
                    fetch({"task_id": self.task, "extra": "invalid"}, server.token)
                self.assertEqual(failed.exception.code, 422)
                failed.exception.close()
                self.assertEqual(fetch({"task_id": self.task}, server.token), {"task_id": self.task, "found": False})
                self.assertFalse(database_path(self.root).exists())
            finally:
                server.shutdown()
                runner.join()


if __name__ == "__main__":
    unittest.main()
