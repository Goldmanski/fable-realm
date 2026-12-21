"""Verify persistent notification deduplication using isolated local data."""

from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timedelta, timezone
from pathlib import Path
import tempfile
from threading import Barrier
from unittest import TestCase
from unittest.mock import patch

from src.fable_realm.application.coauthor_monitoring import limit_notices, update_notices
from src.fable_realm.infrastructure import eidos_monitoring_repository as ledger
from src.fable_realm.ui import coauthor_notifications as notifications


NOW = datetime(2026, 12, 21, 12, 0, tzinfo=timezone.utc)
RESET = NOW + timedelta(hours=1)
OWNER = "fixture-owner"


def observation(used, *, at=NOW, reset=RESET, slot="primary", minutes=300):
    return ("codex", slot, "plus", minutes, used, at.isoformat(), reset.isoformat() if reset else None)


def update(state, *, at=NOW, archive="PENDING"):
    return {
        "Run ID": "fixture-run-1",
        "State": state,
        "Kind": "apply",
        "Updated UTC": at.isoformat(),
        "Update": "fixture-update",
        "Archive": archive,
    }


class TarsMonitoringTest(TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        home = Path(temporary.name).resolve()
        self.root = home / "repo"
        self.root.mkdir()
        (self.root / "main.py").touch()
        (self.root / "src/fable_realm").mkdir(parents=True)
        self.local = home / "local"
        environment = patch.dict("os.environ", {"LOCALAPPDATA": str(self.local)})
        environment.start()
        self.addCleanup(environment.stop)

    def claim(self, notices):
        return ledger.claim_notices(self.root, OWNER, notices)

    def test_update_transitions_and_archive(self):
        self.assertEqual(self.claim(update_notices([update("PREPARED")], NOW))[0].severity, "INFO")
        self.assertEqual(self.claim(update_notices([update("APPLYING")], NOW)), [])
        self.assertEqual(self.claim(update_notices([update("APPLIED")], NOW))[0].message, "fixture-update · Update applied.")
        self.assertEqual(self.claim(update_notices([update("APPLIED", archive="COMPLETED")], NOW)), [])
        self.assertEqual(self.claim(update_notices([update("APPLIED", archive="FAILED")], NOW))[0].severity, "WARNING")
        recovery = update("RECOVERY_REQUIRED", at=NOW - timedelta(days=2))
        self.assertEqual(self.claim(update_notices([recovery], NOW))[0].severity, "CRITICAL")
        self.assertEqual(self.claim(update_notices([recovery], NOW)), [])
        self.assertEqual(update_notices([update("APPLIED", at=NOW - timedelta(days=1))], NOW), [])
        self.assertEqual(ledger.recent_notices(self.root, OWNER)[0][0], 4)
        self.assertEqual(len(ledger.recent_notices(self.root, OWNER)), 4)
        self.assertEqual(ledger.recent_notices(self.root, "guest"), [])
        self.assertEqual(ledger.recent_notices(self.root.parent / "other", OWNER), [])

    def test_threshold_jump_and_confirmed_period_change(self):
        def thresholds(*samples, now=NOW):
            return [notice.threshold for notice in self.claim(limit_notices(samples, now))]

        self.assertEqual(thresholds(observation(49)), [])
        self.assertFalse(self.local.exists())
        self.assertEqual(thresholds(observation(96)), [95])
        self.assertEqual(thresholds(observation(86)), [])
        self.assertEqual(thresholds(observation(99)), [])
        self.assertEqual(thresholds(observation(100)), [100])
        self.assertEqual(thresholds(observation(60, slot="secondary", minutes=10080)), [50])
        self.assertEqual(thresholds(observation(96, reset=RESET + timedelta(seconds=1))), [])
        after = RESET + timedelta(minutes=1)
        later_reset = RESET + timedelta(hours=5)
        self.assertEqual(thresholds(observation(60, at=after, reset=later_reset), now=after), [50])
        self.assertEqual(thresholds(observation(60, at=after, reset=later_reset), now=after), [])
        self.assertEqual(thresholds(observation(100), now=after), [])

    def test_stale_expired_and_incomplete_samples_are_silent(self):
        samples = [
            observation(95, at=NOW - timedelta(minutes=31)),
            observation(95, at=NOW - timedelta(minutes=3), reset=NOW),
            observation(95, reset=None),
            observation(None),
            observation(101),
            observation(95, at=NOW + timedelta(seconds=1)),
        ]
        self.assertEqual(limit_notices(samples, NOW), [])
        self.assertEqual(self.claim([]), [])
        self.assertEqual(ledger.recent_notices(self.root, OWNER), [])
        self.assertFalse(self.local.exists())

    def test_independent_tabs_claim_only_once(self):
        item = limit_notices([observation(86)], NOW)
        start = Barrier(2)

        def claim():
            start.wait(timeout=5)
            return self.claim(item)

        with ThreadPoolExecutor(max_workers=2) as workers:
            futures = [workers.submit(claim), workers.submit(claim)]
            self.assertEqual(sum(len(task.result(timeout=5)) for task in futures), 1)
        self.assertEqual(len(ledger.recent_notices(self.root, OWNER)), 1)

    def test_locked_monitor_leaves_sources_and_ledger_unread(self):
        with patch.object(notifications.workspace, "workspace_root") as root, patch.object(
            notifications, "collect_notices",
        ) as collect, patch.object(notifications.ledger, "claim_notices") as claim, patch.object(
            notifications.st, "toast",
        ) as toast:
            notifications.show_new_notices(OWNER, is_authorized=lambda: False)
            root.assert_not_called()
            collect.assert_not_called()
            claim.assert_not_called()
            toast.assert_not_called()

    def test_access_expiring_during_first_read_stops_following_work(self):
        authorized = True

        def read_expiring_history(*args):
            nonlocal authorized
            authorized = False
            return [update("APPLIED")], 0

        with patch.object(notifications.workspace, "WORKSPACE", self.root), patch.object(
            notifications.workspace, "execution_history", side_effect=read_expiring_history,
        ) as history, patch.object(
            notifications.analytics, "read_limit_observations",
        ) as observations, patch.object(notifications.ledger, "claim_notices") as claim, patch.object(
            notifications.st, "toast",
        ) as toast:
            notifications.show_new_notices(OWNER, is_authorized=lambda: authorized)
            history.assert_called_once()
            observations.assert_not_called()
            claim.assert_not_called()
            toast.assert_not_called()

    def test_refresh_emits_each_toast_once_and_sources_fail_independently(self):
        with patch.object(notifications.workspace, "WORKSPACE", self.root), patch.object(
            notifications.workspace, "execution_history", return_value=([update("APPLIED")], 0)
        ), patch.object(
            notifications.analytics, "read_limit_observations", side_effect=ValueError("Invalid input")
        ), patch.object(notifications, "datetime") as clock, patch.object(notifications.st, "toast") as toast:
            clock.now.return_value = NOW
            notifications.show_new_notices(OWNER, is_authorized=lambda: True)
            notifications.show_new_notices(OWNER, is_authorized=lambda: True)
            toast.assert_called_once()
            self.assertIn("Update applied", toast.call_args.args[0])

        with patch.object(notifications.workspace, "WORKSPACE", self.root), patch.object(
            notifications.workspace, "execution_history", side_effect=OSError("Unavailable journal")
        ), patch.object(
            notifications.analytics, "read_limit_observations", return_value=[observation(85)]
        ), patch.object(notifications, "datetime") as clock, patch.object(notifications.st, "toast") as toast:
            clock.now.return_value = NOW
            notifications.show_new_notices(OWNER, is_authorized=lambda: True)
            toast.assert_called_once()
            self.assertIn("threshold 85%", toast.call_args.args[0])
