"""Verify the shared usage view and guards with isolated account and database doubles."""
from unittest import TestCase
from unittest.mock import MagicMock, Mock, patch

import streamlit as st

from src.fable_realm.application.ai_usage_service import AIUsageService
from src.fable_realm.infrastructure.ai_usage_repository import AIUsageRepository
from src.fable_realm.ui import account_session, account_usage_view, global_account


def identity(subject):
    return {"is_logged_in": True, "iss": "https://accounts.google.com", "sub": subject}


class TarsAnalyticsTests(TestCase):
    def setUp(self):
        self.state = {}
        self.addCleanup(patch.stopall)
        patch.object(st, "session_state", self.state).start()
        patch.object(st, "query_params", {}).start()
        patch.object(st, "container", MagicMock()).start()
        patch.object(st, "subheader").start()
        patch.object(st, "text").start()
        patch.object(st, "dataframe").start()
        patch.object(st, "info").start()
        patch.object(st, "error").start()
        patch.object(st, "divider").start()
        patch.object(st, "caption").start()
        self.identity = identity("google-a")
        patch.object(st, "user", self.identity).start()
        self.accounts = Mock()
        self.accounts.sign_in.side_effect = lambda subject, email, name: {
            "google-a": "internal-a", "google-b": "internal-b"
        }[subject]

    def test_isolation_across_login_switch_and_delayed_dialog(self):
        cursor = MagicMock()
        connection = MagicMock()
        connection.cursor.return_value.__enter__.return_value = cursor
        rows = {
            "internal-a": [("generate_story", "model-a", 5, 6, 0, 11, 0)],
            "internal-b": [("generate_story", "model-b", 90, 10, 0, 100, 0)],
        }
        def lookup():
            sql, parameters = cursor.execute.call_args.args
            self.assertIn("WHERE user_id = %s", sql)
            self.assertEqual(parameters[1].tzinfo.utcoffset(None).total_seconds(), 0)
            self.assertGreater(parameters[2], parameters[1])
            return rows[parameters[0]]

        cursor.fetchall.side_effect = lookup
        service = AIUsageService(AIUsageRepository())
        open_dialog = account_usage_view.show_account_usage.__wrapped__
        with patch("src.fable_realm.infrastructure.ai_usage_repository.get_connection", return_value=connection):
            account_a = account_session.resolve_account(self.accounts)
            open_dialog(service, account_a)
            self.assertEqual(st.dataframe.call_args.args[0][0]["Model"], "model-a")
            self.assertEqual(st.dataframe.call_args.args[0][0]["Total tokens"], 11)
            self.identity["sub"] = "google-b"
            open_dialog(service, account_a)
            self.assertEqual(cursor.execute.call_count, 1)
            account_b = account_session.resolve_account(self.accounts)
            open_dialog(service, account_b)
            self.assertEqual(st.dataframe.call_args.args[0][0]["Model"], "model-b")
            self.assertEqual(st.dataframe.call_args.args[0][0]["Total tokens"], 100)
            open_dialog(service, account_a)
            self.identity["is_logged_in"] = False
            open_dialog(service, account_b)
            self.assertEqual(cursor.execute.call_count, 2)
            self.assertEqual(st.dataframe.call_count, 2)

    def test_launcher_queries_only_on_click_for_current_account(self):
        user_id = account_session.resolve_account(self.accounts)
        service = Mock()
        launch = global_account.render_tars_usage_launcher.__wrapped__
        with patch.object(st, "button", return_value=False) as button, patch.object(
            global_account, "show_account_usage"
        ) as show:
            launch(service, user_id)
            show.assert_not_called()
            button.return_value = True
            launch(service, user_id)
            show.assert_called_once_with(service, "internal-a")
            self.identity["sub"] = "google-b"
            launch(service, user_id)
            self.assertEqual(button.call_count, 2)
            self.assertEqual(show.call_count, 1)

    def test_empty_incomplete_and_error(self):
        user_id = account_session.resolve_account(self.accounts)
        service = Mock()
        from datetime import datetime, timezone
        month = datetime(2026, 12, 1, tzinfo=timezone.utc)
        dialog = account_usage_view.show_account_usage.__wrapped__
        service.current_month.return_value = (month, [])
        dialog(service, user_id)
        st.info.assert_called_with("No AI usage has been recorded for this account this month.")
        st.dataframe.assert_not_called()
        service.current_month.return_value = (
            month, [("generate_scene_illustration", "model-a", 0, None, 1, None, 1)],
        )
        dialog(service, user_id)
        st.text.assert_any_call("Input tokens: 0")
        st.text.assert_any_call("Total tokens: Unavailable")
        st.info.assert_called_with("1 recorded requests have incomplete token counts.")
        service.current_month.side_effect = RuntimeError("unavailable")
        with self.assertLogs(account_usage_view.__name__, level="ERROR"):
            dialog(service, user_id)
        st.error.assert_called_once()
