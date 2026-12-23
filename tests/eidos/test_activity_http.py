import json
from pathlib import Path
import sqlite3
import tempfile
from threading import Thread
import unittest
from unittest.mock import patch
from urllib.error import HTTPError
from urllib.request import Request, urlopen

from tools.eidos.analytics.activity import label_task
from tools.eidos.analytics.database import analytics_reader, database_path
from tools.eidos.tool_server import create_server


class ActivityHttpTests(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        home = Path(temporary.name).resolve()
        self.root = home / "repo"
        self.root.mkdir()
        environment = patch.dict("os.environ", {"LOCALAPPDATA": str(home / "local")})
        environment.start()
        self.addCleanup(environment.stop)
        self.server = create_server(self.root, 0, [], [])
        self.addCleanup(self.server.server_close)
        self.thread = Thread(target=self.server.serve_forever)
        self.thread.start()
        self.addCleanup(self.thread.join)
        self.addCleanup(self.server.shutdown)

    def send(self, kind, event_id, reply=None, model=None, model_source=None, token=None, status=200, **extra):
        data = {"task_id": "test-task-000000000001", "event_id": event_id, "kind": kind,
                "at": "2026-12-22T12:05:01.000Z", "reply_id": reply, "model": model,
                "model_source": model_source, **extra}
        request = Request(f"http://127.0.0.1:{self.server.server_port}/v1/analytics-event",
                          data=json.dumps(data).encode(), headers={
                              "Content-Type": "application/json",
                              "Authorization": "Bearer " + (self.server.token if token is None else token),
                          })
        if status != 200:
            with self.assertRaises(HTTPError) as failed:
                urlopen(request, timeout=3)
            self.assertEqual(failed.exception.code, status)
            failed.exception.close()
            return
        with urlopen(request, timeout=3) as response:
            return json.load(response)["recorded"]

    def test_records_models_attempts_zip_and_validation_without_duplicates(self):
        first, second = "a" * 64, "b" * 64
        self.assertTrue(self.send("context_prepared", "context:" + "c" * 24))
        self.assertTrue(self.send("reply_draft", "reply:" + first, first, "instant", "manual"))
        self.assertFalse(self.send("reply_draft", "reply:" + first, first))
        self.assertTrue(self.send("preview_rejected", "click:" + "d" * 24, first))
        self.assertTrue(self.send("repair_draft_inserted", "click:" + "e" * 24, first))
        self.assertTrue(self.send("zip_retry_requested", "click:" + "f" * 24))
        self.assertTrue(self.send("supplement_prepared", "supplement:" + "g" * 24))
        self.assertTrue(self.send("supplement_attached", "attached:" + "g" * 24))
        self.assertTrue(self.send("reply_draft", "reply:" + second, second, "thinking", "manual"))
        self.assertTrue(self.send("preview_passed", "click:" + "h" * 24, second))
        self.assertFalse(self.send("preview_passed", "click:" + "h" * 24, second))
        self.send("build_passed", "click:" + "h" * 24, second, status=422)
        self.send("preview_passed", "click:" + "i" * 24, "c" * 64, status=409)
        with analytics_reader(database_path(self.root)) as (db, _):
            self.assertEqual(db.execute("SELECT COUNT(*) FROM analytics_tasks").fetchone()[0], 1)
            self.assertEqual(db.execute("SELECT model FROM analytics_invocations ORDER BY model").fetchall(),
                             [("instant",), ("thinking",)])
            self.assertEqual(db.execute("SELECT COUNT(*) FROM analytics_events").fetchone()[0], 12)
            self.assertEqual(db.execute("SELECT kind, invocation_id FROM analytics_events WHERE kind LIKE 'preview_%' ORDER BY kind").fetchall(),
                             [("preview_passed", second), ("preview_rejected", first)])
            self.assertEqual(db.execute("PRAGMA foreign_key_check").fetchall(), [])

    def test_labels_an_existing_task_and_rereads_without_adding_a_reply(self):
        first, second = "a" * 64, "b" * 64
        task = "test-task-000000000001"
        self.assertTrue(self.send("reply_context_request", "reply:" + first, first))
        self.assertTrue(self.send("reply_draft", "reply:" + second, second))
        self.assertTrue(self.send("preview_passed", "click:" + "h" * 24, second))
        with self.assertRaises(ValueError):
            label_task(self.root, task, [(1, "instant"), (3, "pro")])
        with analytics_reader(database_path(self.root)) as (db, _):
            self.assertEqual(db.execute("SELECT COUNT(model) FROM analytics_invocations").fetchone()[0], 0)
        self.assertEqual(label_task(self.root, task[:12], [(1, "instant")]), 1)
        self.assertFalse(self.send("reply_draft", "reply:" + second, second, "thinking", "manual"))
        self.assertFalse(self.send("reply_draft", "reply:" + second, second, "thinking", "manual"))
        self.assertEqual(label_task(self.root, task, [(1, "instant"), (2, "thinking")]), 0)
        with self.assertRaises(ValueError):
            label_task(self.root, task, [(1, "thinking")])
        with analytics_reader(database_path(self.root)) as (db, _):
            self.assertEqual(db.execute("SELECT source_id, model FROM analytics_invocations ORDER BY source_id").fetchall(),
                             [(first, "instant"), (second, "thinking")])
            self.assertEqual(db.execute("SELECT COUNT(*) FROM analytics_events WHERE kind LIKE 'reply_%'").fetchone()[0], 2)
            self.assertEqual(db.execute("SELECT COUNT(*) FROM analytics_events WHERE kind='model_label_manual'").fetchone()[0], 2)
            self.assertEqual(db.execute("SELECT invocation_id FROM analytics_events WHERE kind='preview_passed'").fetchall(),
                             [(second,)])

    def test_claude_source_isolated_and_model_labels_are_validated(self):
        reply = "a" * 64
        task = "claude-task-000000000001"
        self.assertTrue(self.send("context_prepared", "context:" + "c"*24,
                                  source="chrome-claude", task_id=task))
        self.assertTrue(self.send("reply_draft", "reply:" + reply, reply,
                                  "claude-sonnet-5.6", "manual", source="chrome-claude", task_id=task))
        self.assertFalse(self.send("reply_draft", "reply:" + reply, reply,
                                   source="chrome-claude", task_id=task))
        self.assertTrue(self.send("preview_passed", "click:" + "d"*24, reply,
                                  source="chrome-claude", task_id=task))
        self.assertTrue(self.send("reply_draft", "reply:" + reply, reply,
                                  "instant", "manual"))
        self.send("reply_draft", "reply:" + "b"*64, "b"*64, "instant", "manual",
                  source="chrome-claude", task_id=task, status=422)
        self.send("context_prepared", "context:" + "e"*24,
                  source="foreign", status=422)
        self.send("context_prepared", "context:" + "f"*24,
                  source="chrome-claude", status=409)
        with analytics_reader(database_path(self.root)) as (db, _):
            self.assertEqual(db.execute("SELECT source, provider, model FROM analytics_invocations ORDER BY source").fetchall(),
                             [("chrome-chatgpt", "chatgpt", "instant"),
                              ("chrome-claude", "claude", "claude-sonnet-5.6")])
            self.assertEqual(db.execute("PRAGMA foreign_key_check").fetchall(), [])

    def test_refuses_unauthorized_requests_and_payload_content(self):
        self.send("context_prepared", "context:" + "a" * 24, token="invalid", status=401)
        self.send("context_prepared", "context:" + "a" * 24, status=422, prompt="private prompt")
        self.send("context_prepared", "context:" + "a" * 24, model="private prompt", status=422)
        self.assertFalse(database_path(self.root).exists())


if __name__ == "__main__":
    unittest.main()
