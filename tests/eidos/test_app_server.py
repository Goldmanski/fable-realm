"""Test the documented RPCs with an isolated stdio peer and synthetic sessions."""
from argparse import Namespace
from contextlib import redirect_stdout
import io
import json
from pathlib import Path
import sys
import tempfile
import unittest

from tools.eidos.analytics.codex_status import Rollout, monitor, show_status

THREAD = "12345678-0000-4000-8000-0123456789ab"
TIME = "2026-12-21T00:01:00Z"
PEER = """
import json
import sys
import time

mode, thread = sys.argv[1:]
poll = 0
for line in sys.stdin:
    message = json.loads(line)
    method = message['method']
    params = message['params']
    if method == 'initialize':
        result = {}
    elif method == 'initialized':
        continue
    elif method == 'thread/read':
        assert params == {'threadId': thread, 'includeTurns': False}
        if mode == 'closed' or mode == 'watch' and poll == 3:
            break
        if mode == 'timeout':
            time.sleep(2)
            break
        result = {'thread': {'id': thread, 'status': {'type': 'idle'}, 'preview': 'private test text'}}
    elif method == 'account/usage/read':
        assert params == {'threadId': thread}
        data = None if mode == 'missing' else {
            'threadId': thread, 'groups': [
                {'totalTokens': 40, 'inputTokens': 30, 'cachedInputTokens': 20, 'outputTokens': 10},
                {'totalTokens': 80, 'inputTokens': 60, 'cachedInputTokens': None, 'outputTokens': 20}
            ]}
        result = {'threadUsage': data}
    elif method == 'account/rateLimits/read':
        if mode == 'missing':
            print(json.dumps({'id': message['id'], 'error': {'code': -32600, 'message': 'authentication required'}}), flush=True)
            continue
        windows = [
            (20, 1797832303), (19, 1797832308), (1, 1797850308),
        ]
        used, reset = windows[min(poll, 2)]
        result = {'rateLimits': {'planType': 'plus', 'limitId': 'codex',
                                'primary': {'windowDurationMins': 300, 'usedPercent': used, 'resetsAt': reset},
                                'secondary': {'windowDurationMins': 10080, 'usedPercent': 40, 'resetsAt': 1798328482}}}
        poll += 1
    else:
        raise AssertionError(method)
    print(json.dumps({'id': message['id'], 'result': result}), flush=True)
"""


def make_event(kind, payload):
    return json.dumps({"timestamp": TIME, "type": kind, "payload": payload}).encode() + b"\n"


class AppServerTests(unittest.TestCase):
    def peer(self, mode, rollout=None, watch=None, timeout=1):
        output = io.StringIO()
        with redirect_stdout(output):
            code = monitor([sys.executable, "-B", "-c", PEER, mode, THREAD], timeout, THREAD, rollout, watch)
        self.assertNotIn("private test text", output.getvalue())
        return code, output.getvalue()

    def test_reads_session_estimate_and_plus_limits(self):
        code, output = self.peer("normal")
        self.assertEqual(code, 0)
        self.assertIn("Session: LIVE", output)
        self.assertIn("Runtime status: idle", output)
        self.assertIn("Thread estimate: LIVE", output)
        self.assertIn("Input: 90 | Cached input: N/A | Output: 30 | Reasoning output: N/A | Total: 120", output)
        self.assertIn("Plan: plus", output)
        self.assertIn("5h (300 min): 20% used, 80% left", output)
        self.assertIn("weekly (10,080 min): 40% used, 60% left", output)

    def test_watch_reset_and_disconnect(self):
        code, output = self.peer("watch", watch=0)
        self.assertEqual(code, 1)
        self.assertEqual(output.count("Limit reset observed: primary"), 1)
        self.assertIn("Connection lost:", output)
        stale = output.split("Connection lost:")[-1]
        self.assertIn("Thread estimate: STALE", stale)
        self.assertIn("Account limits: STALE", stale)
        self.assertIn("1% used, 99% left", stale)
        self.assertNotIn("LIVE", stale)

    def test_timeout_and_initial_eof(self):
        for mode, reason in (("timeout", "timed out"), ("closed", "closed the connection")):
            with self.subTest(mode=mode):
                code, output = self.peer(mode, timeout=0.5)
                self.assertEqual(code, 1)
                self.assertIn(reason, output)
                self.assertIn("Account limits: UNAVAILABLE", output)
                self.assertNotIn("STALE", output)

    def test_local_fallback_and_partial_tail(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp).resolve()
            path = root / "session.jsonl"
            header = make_event("session_meta", {"id": THREAD, "cwd": str(root)})
            limits = {"plan_type": "plus", "primary": {"used_percent": 30, "window_minutes": 300}}
            marker = {"type": "token_count", "rate_limits": limits, "info": {
                "total_token_usage": {"input_tokens": 70, "cached_input_tokens": 50, "total_tokens": 80},
            }, "unrelated": "private test text"}
            event = make_event("event_msg", marker)
            path.write_bytes(header + event + event[:-1])
            rollout = Rollout(path, root)
            code, output = self.peer("missing", rollout)
            self.assertEqual(code, 0)
            self.assertIn("Thread estimate: UNAVAILABLE", output)
            self.assertIn("Tokens: LAST OBSERVED (local JSONL", output)
            self.assertIn("Input: 70 | Cached input: 50", output)
            self.assertIn("Limits: LAST OBSERVED (local JSONL", output)
            self.assertEqual(rollout.offset, len(header) + len(event))
            with path.open("ab") as stream:
                stream.write(b"\n")
            rollout.scan()
            self.assertEqual(rollout.offset, len(header) + 2 * len(event))
            self.assertEqual(list(root.iterdir()), [path])

    def test_refuse_different_workspace_or_session_before_connecting(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp).resolve()
            path = root / "session.jsonl"
            path.write_bytes(make_event("session_meta", {"id": THREAD, "cwd": str(root.parent)}))
            with self.assertRaisesRegex(ValueError, "workspace"):
                Rollout(path, root)
            path.write_bytes(make_event("session_meta", {"id": THREAD, "cwd": str(root)}))
            args = Namespace(session=path, thread="12345678-0000-4000-8000-0123456789aa")
            with self.assertRaisesRegex(ValueError, "differ"):
                show_status(root, args)
