"""Test TARS developer authorization without signing in or opening a database."""

from unittest import TestCase, main
from unittest.mock import patch

from src.fable_realm.application import developer_authorization_code as authorization
from src.fable_realm.ui import account_session, coauthor_developer_tools as dev


OWNER = "fixture-owner"
ORDINARY = "fixture-ordinary"
GOOGLE = "https://accounts.google.com"


class DeveloperAccessTest(TestCase):
    def setUp(self):
        self.identity = {"is_logged_in": True, "iss": GOOGLE, "sub": "owner-subject"}
        self.session = {"account_id": OWNER, "account_subject": "owner-subject"}
        self.config = {"FABLE_REALM_ENV": "local", "FABLE_REALM_DEV_ACCOUNT_ID": OWNER}
        user = patch.object(dev.st, "user", self.identity)
        state = patch.object(dev.st, "session_state", self.session)
        environment = patch.dict(dev.os.environ, self.config, clear=True)
        address = patch.object(dev.st, "get_option", return_value="127.0.0.1")
        self.addCleanup(user.stop)
        self.addCleanup(state.stop)
        self.addCleanup(environment.stop)
        self.addCleanup(address.stop)
        user.start()
        state.start()
        environment.start()
        self.address = address.start()
        challenge = patch.object(authorization, "_current_code", None)
        challenge.start()
        self.addCleanup(challenge.stop)

    def authorize_owner(self):
        authorization._current_code = authorization.DeveloperAuthorizationCode(
            OWNER, "000126", 400, clock=lambda: 100,
        )
        self.assertEqual(dev.authorize_developer_session(OWNER, "000126"), "accepted")

    def test_google_sign_in_alone_cannot_open_tools_or_monitoring(self):
        self.assertTrue(dev.is_paired_developer(OWNER))
        self.assertFalse(dev.can_access_developer_tools(OWNER))
        with patch.object(dev.st, "button") as button, patch.object(
            dev, "poll_developer_monitoring"
        ) as monitor, patch.object(dev.st, "info"), patch.object(dev, "render_eidos_engine") as engine:
            dev.render_developer_launcher.__wrapped__(OWNER)
            dev.mount_developer_monitoring(OWNER)
            dev.show_developer_tools.__wrapped__(OWNER)
            button.assert_not_called()
            monitor.assert_not_called()
            engine.assert_not_called()

    def test_invalid_code_and_other_account_never_grant_access(self):
        with patch.object(dev, "redeem_developer_code", return_value=("invalid", None)) as redeem:
            self.assertEqual(dev.authorize_developer_session(ORDINARY, "000126"), "denied")
            redeem.assert_not_called()
            self.assertEqual(dev.authorize_developer_session(OWNER, "000000"), "invalid")
        self.assertNotIn("account_developer_grant", self.session)

    def test_grant_requires_same_verified_identity(self):
        self.authorize_owner()
        self.identity["sub"] = self.session["account_subject"] = "different-subject"
        self.assertFalse(dev.can_access_developer_tools(OWNER))

    def test_lock_removes_grant_and_preserves_google_account(self):
        self.authorize_owner()
        dev.lock_developer_session()
        self.assertNotIn("account_developer_grant", self.session)
        self.assertNotIn("account_developer_last_activity", self.session)
        self.assertTrue(dev.is_current_account(OWNER))
        self.assertFalse(dev.can_access_developer_tools(OWNER))
        dev.touch_developer_session(OWNER)
        self.assertNotIn("account_developer_last_activity", self.session)

    def test_dev_expires_exactly_at_thirty_minutes(self):
        with patch.object(dev, "monotonic", return_value=100) as clock:
            self.authorize_owner()
            clock.return_value = 1899.999
            self.assertTrue(dev.can_access_developer_tools(OWNER))
            clock.return_value = 1900
            self.assertFalse(dev.can_access_developer_tools(OWNER))
            dev.touch_developer_session(OWNER)
            self.assertEqual(self.session["account_developer_last_activity"], 100)

    def test_interaction_extends_session_without_background_refresh(self):
        with patch.object(dev, "monotonic", return_value=100) as clock:
            self.authorize_owner()
            clock.return_value = 1500
            with patch.object(dev, "show_new_notices"):
                dev.poll_developer_monitoring.__wrapped__(OWNER)
            self.assertEqual(self.session["account_developer_last_activity"], 100)
            dev.touch_developer_session(OWNER)
            clock.return_value = 1900
            self.assertTrue(dev.can_access_developer_tools(OWNER))
            clock.return_value = 3300
            self.assertFalse(dev.can_access_developer_tools(OWNER))

    def test_session_message_persists_on_rerun_and_describes_each_lock(self):
        for idle in (False, True):
            with self.subTest(idle=idle), patch.object(dev.st, "toast") as toast:
                self.authorize_owner()
                self.assertEqual(dev.developer_session_message(OWNER), dev.DEV_SESSION_MESSAGES["unlocked"])
                self.assertEqual(dev.developer_session_message(OWNER), dev.DEV_SESSION_MESSAGES["unlocked"])

                reason = "idle" if idle else "locked"
                dev.lock_developer_session(reason=reason)
                dev.lock_developer_session(reason=reason)
                key = "idle" if idle else "locked"
                self.assertEqual(dev.developer_session_message(OWNER), dev.DEV_SESSION_MESSAGES[key])
                toast.assert_not_called()

    def test_session_message_is_hidden_for_a_different_identity(self):
        self.authorize_owner()
        self.identity["sub"] = self.session["account_subject"] = "different-subject"
        self.assertEqual(dev.developer_session_message(OWNER), "")

    def test_expired_session_never_displays_unlocked_status(self):
        with patch.object(dev, "monotonic", return_value=100) as clock:
            self.authorize_owner()
            clock.return_value = 1900
            self.assertEqual(dev.developer_session_message(OWNER), "")

    def test_logout_in_another_tab_revokes_owner_grant_before_redirect(self):
        self.authorize_owner()
        poll = dev.poll_developer_monitoring.__wrapped__
        other_tab_state = {"account_id": OWNER, "account_subject": "owner-subject"}

        def redirect():
            self.assertFalse(other_tab_state)
            with patch.object(dev.st, "session_state", self.session):
                self.assertFalse(dev.can_access_developer_tools(OWNER))
                poll(OWNER)

        with patch.object(dev.st, "session_state", other_tab_state), patch.object(
            dev.st, "query_params", {},
        ), patch.object(dev.st, "button", return_value=True), patch.object(
            dev.st, "logout", side_effect=redirect,
        ) as logout, patch.object(dev, "show_new_notices") as show:
            account_session.render_account_button("account")
            logout.assert_called_once()
            show.assert_not_called()
        self.assertEqual(dev.authorize_developer_session(OWNER, "000126"), "revoked")

    def test_manual_lock_stops_poll_and_unmounts_monitoring(self):
        self.authorize_owner()
        poll = dev.poll_developer_monitoring.__wrapped__
        with patch.object(dev, "show_new_notices") as show:
            poll(OWNER)
            guard = show.call_args.kwargs["is_authorized"]
            self.assertTrue(guard())
            dev.lock_developer_session()
            self.assertFalse(guard())
            poll(OWNER)
            show.assert_called_once()
        with patch.object(dev, "poll_developer_monitoring") as schedule:
            dev.mount_developer_monitoring(OWNER)
            schedule.assert_not_called()

    def test_owner_can_open_dev_only_on_explicit_local_bind(self):
        self.authorize_owner()
        self.assertTrue(dev.can_access_developer_tools(OWNER))
        self.address.assert_called_with("server.address")
        self.address.return_value = "::1"
        self.assertTrue(dev.can_access_developer_tools(OWNER))
        for value in (None, "0.0.0.0", "192.168.1.3", "::", "localhost"):
            with self.subTest(address=value):
                self.address.return_value = value
                self.assertFalse(dev.can_access_developer_tools(OWNER))
                self.assertIsNone(dev.local_developer_account_id(OWNER))

    def test_production_and_missing_local_flag_deny_even_the_owner(self):
        self.authorize_owner()
        for value in ("production", "staging", "", "LOCAL"):
            with self.subTest(environment=value), patch.dict(dev.os.environ, FABLE_REALM_ENV=value):
                self.assertFalse(dev.can_access_developer_tools(OWNER))
                self.assertIsNone(dev.local_developer_account_id(OWNER))
        del dev.os.environ["FABLE_REALM_ENV"]
        self.assertFalse(dev.can_access_developer_tools(OWNER))

    def test_missing_or_changed_allowed_id_revokes_access(self):
        self.authorize_owner()
        for value in ("", " ", f"{OWNER},{ORDINARY}", f"{OWNER} "):
            with self.subTest(configured_id=value), patch.dict(dev.os.environ, FABLE_REALM_DEV_ACCOUNT_ID=value):
                self.assertFalse(dev.can_access_developer_tools(OWNER))
        del dev.os.environ["FABLE_REALM_DEV_ACCOUNT_ID"]
        self.assertFalse(dev.can_access_developer_tools(OWNER))
        self.assertEqual(dev.local_developer_account_id(OWNER), OWNER)

    def test_guest_and_unverified_issuer_deny_stale_owner_session(self):
        self.authorize_owner()
        for claims in ({"is_logged_in": False}, {"iss": "https://invalid.example"}, {"sub": ""}):
            with self.subTest(claims=claims), patch.dict(self.identity, claims):
                self.assertFalse(dev.can_access_developer_tools(OWNER))
                self.assertIsNone(dev.local_developer_account_id(OWNER))
        self.assertFalse(dev.can_access_developer_tools(None))

    def test_other_account_cannot_use_owner_id_or_email(self):
        self.authorize_owner()
        self.identity.update(sub="other-subject", email="owner@example.test", email_verified=True)
        self.assertFalse(dev.can_access_developer_tools(OWNER))
        self.session.update(account_id=ORDINARY, account_subject="other-subject")
        self.assertFalse(dev.can_access_developer_tools(OWNER))
        self.assertFalse(dev.can_access_developer_tools(ORDINARY))
        self.assertEqual(dev.local_developer_account_id(ORDINARY), ORDINARY)
        self.assertIsNone(dev.local_developer_account_id(OWNER))

    def test_launcher_and_dialog_recheck_access(self):
        self.authorize_owner()
        launcher = dev.render_developer_launcher.__wrapped__
        dialog = dev.show_developer_tools.__wrapped__
        with patch.object(dev.st, "button", return_value=True) as button, patch.object(
            dev, "show_developer_tools"
        ) as open_dialog:
            launcher(OWNER)
            open_dialog.assert_called_once_with(OWNER)
            del dev.os.environ["FABLE_REALM_DEV_ACCOUNT_ID"]
            launcher(OWNER)
            button.assert_called_once()
            open_dialog.assert_called_once()
        with patch.object(dev.st, "info") as info, patch.object(dev.st, "container") as container, patch.object(
            dev, "render_eidos_engine"
        ) as engine, patch.object(dev, "render_eidos_analytics") as analytics:
            dialog(OWNER)
            info.assert_called_once_with("Developer access is unavailable.")
            container.assert_not_called()
            engine.assert_not_called()
            analytics.assert_not_called()

    def test_authorized_dialog_renders_protected_content(self):
        self.authorize_owner()
        with patch.object(dev.st, "container") as container, patch.object(
            dev.st, "radio", side_effect=["EIDOS ENGINE", "EIDOS ANALYTICS", "TARS MONITORING"]
        ), patch.object(dev, "render_eidos_engine") as engine, patch.object(
            dev, "render_eidos_analytics"
        ) as analytics, patch.object(dev, "render_monitoring") as monitoring:
            dialog = dev.show_developer_tools.__wrapped__
            dialog(OWNER)
            container.assert_called_once_with(key="tars_developer_content")
            engine.assert_called_once_with()
            analytics.assert_not_called()
            dialog(OWNER)
            engine.assert_called_once_with()
            analytics.assert_called_once_with()
            monitoring.assert_not_called()
            dialog(OWNER)
            monitoring.assert_called_once_with(OWNER)

    def test_account_status_explains_local_dev_configuration(self):
        self.assertIn("DEV locked", dev.local_developer_status(OWNER))
        self.authorize_owner()
        self.assertEqual(dev.local_developer_status(OWNER), "DEV enabled for this account.")
        self.assertIsNone(dev.local_developer_status(None))
        with patch.dict(dev.os.environ, FABLE_REALM_DEV_ACCOUNT_ID=""):
            self.assertIn("no developer account", dev.local_developer_status(OWNER))
        with patch.dict(dev.os.environ, FABLE_REALM_DEV_ACCOUNT_ID=ORDINARY):
            self.assertIn("a different account", dev.local_developer_status(OWNER))
        self.address.return_value = "0.0.0.0"
        self.assertIn("Local DEV", dev.local_developer_status(OWNER))
        with patch.dict(dev.os.environ, FABLE_REALM_ENV="production"):
            self.assertIsNone(dev.local_developer_status(OWNER))

    def test_monitoring_timer_rechecks_authorization(self):
        self.authorize_owner()
        poll = dev.poll_developer_monitoring.__wrapped__
        with patch.object(dev, "show_new_notices") as show:
            poll(OWNER)
            show.assert_called_once()
            self.assertEqual(show.call_args.args, (OWNER,))
            self.assertTrue(show.call_args.kwargs["is_authorized"]())
            dev.os.environ["FABLE_REALM_ENV"] = "production"
            poll(OWNER)
            dev.os.environ["FABLE_REALM_ENV"] = "local"
            self.identity["sub"] = "changed"
            poll(OWNER)
            show.assert_called_once()

        with patch.object(dev, "poll_developer_monitoring") as schedule:
            dev.mount_developer_monitoring(OWNER)
            dev.mount_developer_monitoring(None)
            schedule.assert_not_called()


if __name__ == "__main__":
    main()
