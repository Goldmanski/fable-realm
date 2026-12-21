from concurrent.futures import ThreadPoolExecutor
from io import BytesIO
from unittest import TestCase
from unittest.mock import patch

from src.fable_realm.application import developer_authorization_code as authorization


class DeveloperAuthorizationCodeTest(TestCase):
    def setUp(self):
        self.now = 100
        self.challenge = authorization.DeveloperAuthorizationCode(
            "owner", "000126", 400, clock=lambda: self.now,
        )

    def test_issue_uses_six_digits_and_five_minute_deadline(self):
        with patch.object(authorization, "randbelow", return_value=126) as draw, patch.object(
            authorization, "monotonic", return_value=100,
        ):
            self.assertEqual(authorization.issue_code(), ("000126", 400))
        draw.assert_called_once_with(1_000_000)

    def test_deadline_is_exclusive(self):
        self.now = 400
        self.assertEqual(self.challenge.redeem("owner", "000126"), ("expired", None))

    def test_code_works_until_deadline(self):
        self.now = 399.999
        result, grant = self.challenge.redeem("owner", "000126")
        self.assertEqual(result, "accepted")
        self.assertTrue(self.challenge.grant_is_active("owner", grant))

    def test_third_wrong_attempt_locks_correct_code_too(self):
        for candidate in ("999999", "invalid"):
            self.assertEqual(self.challenge.redeem("owner", candidate), ("invalid", None))
        self.assertEqual(self.challenge.redeem("owner", "999999"), ("locked", None))
        self.assertEqual(self.challenge.redeem("owner", "000126"), ("locked", None))

    def test_guest_and_other_account_do_not_consume_attempts(self):
        for account in (None, "other", "other", "other"):
            self.assertEqual(self.challenge.redeem(account, "000126"), ("denied", None))
        result, grant = self.challenge.redeem("owner", "000126")
        self.assertEqual(result, "accepted")
        self.assertFalse(self.challenge.grant_is_active("other", grant))
        self.assertEqual(self.challenge.redeem("owner", "000126"), ("used", None))

    def test_concurrent_redemption_succeeds_once(self):
        with ThreadPoolExecutor(max_workers=8) as pool:
            outcomes = list(pool.map(lambda _: self.challenge.redeem("owner", "000126"), range(8)))
        self.assertCountEqual([status for status, _ in outcomes], ["accepted"] + ["used"] * 7)
        self.assertEqual(sum(grant is not None for _, grant in outcomes), 1)

    def test_owner_sign_out_revokes_unused_code(self):
        self.challenge.revoke("owner")
        self.assertEqual(self.challenge.redeem("owner", "000126"), ("revoked", None))

    def test_only_owner_sign_out_revokes_grant(self):
        _, grant = self.challenge.redeem("owner", "000126")
        self.challenge.revoke("other")
        self.assertTrue(self.challenge.grant_is_active("owner", grant))
        self.challenge.revoke("owner")
        self.assertFalse(self.challenge.grant_is_active("owner", grant))
        self.assertEqual(self.challenge.redeem("owner", "000126"), ("revoked", None))

    def test_simultaneous_sign_out_cannot_leave_live_grant(self):
        with ThreadPoolExecutor(max_workers=2) as pool:
            redemption = pool.submit(self.challenge.redeem, "owner", "000126")
            revocation = pool.submit(self.challenge.revoke, "owner")
            _, grant = redemption.result()
            revocation.result()
        self.assertFalse(self.challenge.grant_is_active("owner", grant))

    def test_replacement_invalidates_previous_grant_and_code(self):
        with patch.object(authorization, "_current_code", self.challenge), patch.object(
            authorization, "monotonic", return_value=100,
        ):
            _, previous_grant = authorization.redeem_developer_code("owner", "000126")
            authorization.install_launcher_code("owner", b'["000127", 400]\n')
            self.assertFalse(authorization.developer_grant_is_active("owner", previous_grant))
            self.assertEqual(authorization.redeem_developer_code("owner", "000126"), ("invalid", None))
            self.assertEqual(authorization.redeem_developer_code("other", "000127"), ("denied", None))
            result, fresh_grant = authorization.redeem_developer_code("owner", "000127")
            self.assertEqual(result, "accepted")
            self.assertTrue(authorization.developer_grant_is_active("owner", fresh_grant))

    def test_closed_launcher_pipe_revokes_code(self):
        with patch.object(authorization, "_current_code", self.challenge), patch.object(
            authorization, "monotonic", return_value=100,
        ):
            stream = BytesIO(b'["000127", 400]\n')
            authorization.listen_for_launcher_codes("owner", stream, lambda: stream.read(5) or None)
            self.assertEqual(authorization.redeem_developer_code("owner", "000127"), ("revoked", None))

    def test_start_without_launcher_has_no_code(self):
        self.assertEqual(authorization.redeem_developer_code("owner", "000126"), ("unavailable", None))
