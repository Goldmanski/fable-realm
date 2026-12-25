"""Isolated handoff snapshot and cross-provider analytics regression checks."""
import base64
import unittest
from io import BytesIO
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch
from zipfile import ZipFile

from tools.eidos.tool_server import Tools
from tools.eidos.analytics.activity import record_activity
from tools.eidos.analytics.task_statistics import task_statistics

class HandoffTest(unittest.TestCase):
    def setUp(self):
        temp = TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        home = Path(temp.name)
        env = patch.dict("os.environ", {"LOCALAPPDATA": str(home / "local")})
        env.start()
        self.addCleanup(env.stop)
        self.root = home / "repo"
        self.root.mkdir()
        (self.root / "main.py").write_bytes(b"first = 1\n")
        self.tools = Tools(self.root, ["main.py"], [])
        self.original = self.tools.context({"paths":["main.py"]})
        self.context = self.original["context_id"]
        self.event("chrome-chatgpt", "context:" + self.context, "context_prepared")
        self.request = dict(task_id=self.context, context_id=self.context,
                            source="chrome-chatgpt", target="chrome-claude", accept=False)

    def event(self, source, event_id, kind, reply=None):
        return record_activity(self.root, dict(task_id=self.context, event_id=event_id, kind=kind,
            at="2026-12-24T12:00:00.000Z", reply_id=reply, model=None, model_source=None, source=source))

    def test_preview_cancel_accept_and_round_trip(self):
        first = "a"*64
        second = "b"*64
        self.event("chrome-chatgpt", "reply:"+first, "reply_draft", first)
        result = self.tools.handoff_context(self.request)
        self.assertEqual(result["context_id"], self.context)
        self.assertEqual(result["snapshot"], self.original["snapshot"])
        with ZipFile(BytesIO(base64.b64decode(result["zip_base64"]))) as archive:
            self.assertEqual(archive.read("main.py"), b"first = 1\n")
        with self.assertRaisesRegex(ValueError,"different source"):
            self.event("chrome-claude","reply:"+second,"reply_draft",second)
        self.tools.handoff_context(dict(self.request, accept=True))
        self.tools.handoff_context(dict(self.request, accept=True))
        self.event("chrome-claude","reply:"+second,"reply_draft",second)
        self.assertFalse(self.event("chrome-claude","reply:"+second,"reply_draft",second)["recorded"])
        self.tools.handoff_context(dict(self.request, source="chrome-claude", target="chrome-chatgpt", accept=True))
        report=task_statistics(self.root, {"task_id":self.context})
        self.assertEqual(report["responses"],2)
        self.assertEqual(report["events"]["context_prepared"],1)
        self.assertEqual(report["events"]["handoff_accepted"],2)
        self.assertEqual({row["provider"] for row in report["models"]},{"chatgpt","claude"})
        self.assertEqual(len(self.tools.snapshots),1)

    def test_stale_and_unrelated_snapshot_rejected(self):
        unrelated=self.tools.context({"paths":["main.py"]})
        with self.assertRaisesRegex(ValueError,"not linked"):
            self.tools.handoff_context(dict(self.request, context_id=unrelated["context_id"]))
        (self.root/"main.py").write_bytes(b"first = 2\n")
        with self.assertRaisesRegex(ValueError,"differs"):
            self.tools.handoff_context(dict(self.request,accept=True))
        self.assertNotIn("handoff_accepted",task_statistics(self.root,{"task_id":self.context})["events"])

if __name__=="__main__":
    unittest.main()
