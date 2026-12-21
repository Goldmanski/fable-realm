"""Verify the stored local DEV owner and the launch environment."""

from io import BytesIO
from pathlib import Path
import tempfile
from unittest import TestCase
from unittest.mock import patch

import start_the_aion_local_dev as launcher


class LocalDevLauncherTest(TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        home = Path(temporary.name).resolve()
        self.root = home / "repo"
        self.local = home / "local"
        environment = patch.dict("os.environ", {
            "LOCALAPPDATA": str(self.local),
            "FABLE_REALM_ENV": "production",
            "FABLE_REALM_DEV_ACCOUNT_ID": "stale-owner",
        })
        environment.start()
        self.addCleanup(environment.stop)
        self.profile = launcher.profile_path(self.root)

    def test_unpaired_start_ignores_stale_owner_environment(self):
        self.assertIsNone(launcher.load_owner(self.profile))
        environment = launcher.local_environment(None)
        self.assertEqual(environment["FABLE_REALM_ENV"], "local")
        self.assertNotIn("FABLE_REALM_DEV_ACCOUNT_ID", environment)
        self.assertFalse(self.local.exists())

    def test_config_persists_and_can_be_reassigned(self):
        launcher.save_owner(self.profile, "first-owner")
        self.assertEqual(launcher.load_owner(self.profile), "first-owner")
        self.assertEqual(launcher.local_environment(launcher.load_owner(self.profile))[
            "FABLE_REALM_DEV_ACCOUNT_ID"
        ], "first-owner")
        with self.assertRaises(ValueError):
            launcher.save_owner(self.profile, "someone else")
        self.assertEqual(launcher.load_owner(self.profile), "first-owner")
        launcher.save_owner(self.profile, "second-owner", replace=True)
        self.assertEqual(launcher.load_owner(self.profile), "second-owner")

    def test_setup_repairs_shortcut_without_prompt_or_profile_write(self):
        launcher.save_owner(self.profile, "first-owner")
        before = self.profile.stat().st_mtime_ns
        with patch.object(launcher, "create_shortcut") as shortcut, patch("builtins.input") as prompt:
            launcher.configure_owner(self.root, self.profile)
            shortcut.assert_called_once_with(self.root)
            prompt.assert_not_called()
        self.assertEqual(self.profile.stat().st_mtime_ns, before)
        self.assertEqual(launcher.load_owner(self.profile), "first-owner")

    def test_failed_shortcut_preserves_existing_owner(self):
        launcher.save_owner(self.profile, "first-owner")
        with patch("builtins.input", return_value="second-owner"), patch.object(
            launcher, "create_shortcut", side_effect=RuntimeError("shortcut failed")
        ):
            with self.assertRaisesRegex(RuntimeError, "shortcut failed"):
                launcher.configure_owner(self.root, self.profile, replace=True)
        self.assertEqual(launcher.load_owner(self.profile), "first-owner")

    def test_first_pairing_cannot_overwrite_existing_owner(self):
        launcher.save_owner(self.profile, "first-owner")
        with self.assertRaises(FileExistsError):
            launcher.save_owner(self.profile, "second-owner")
        self.assertEqual(launcher.load_owner(self.profile), "first-owner")

    def test_invalid_profiles_stop_launch(self):
        self.profile.parent.mkdir(parents=True)
        for data in (b"{}", b"broken", b'{"account_id":""}', b"x" * 1025):
            with self.subTest(data=data[:16]):
                self.profile.write_bytes(data)
                with self.assertRaisesRegex(ValueError, "Run --replace-owner"):
                    launcher.load_owner(self.profile)

    def test_renewal_skips_previously_displayed_codes_and_flushes_pipe(self):
        issued = {"000126", "000127"}
        with patch.object(launcher, "issue_code", side_effect=[("000126", 400), ("000128", 401)]):
            challenge = launcher.issue_unused_code(issued)
        self.assertEqual(challenge, ("000128", 401))
        self.assertEqual(issued, {"000126", "000127", "000128"})
        stream = BytesIO()
        with patch.object(stream, "flush", wraps=stream.flush) as flush:
            launcher.send_authorization_code(stream, challenge)
            self.assertEqual(stream.getvalue(), b'["000128", 401]\n')
            flush.assert_called_once()

    def test_renewal_key_is_n_and_consumes_windows_special_keys(self):
        with patch.object(launcher.msvcrt, "kbhit", return_value=True), patch.object(
            launcher.msvcrt, "getwch", side_effect=["N", "z", "\xe0", "n"],
        ) as key:
            self.assertTrue(launcher.renewal_key_pressed())
            self.assertFalse(launcher.renewal_key_pressed())
            self.assertFalse(launcher.renewal_key_pressed())
            self.assertEqual(key.call_count, 4)

    def test_profile_cannot_live_in_repo(self):
        with patch.dict("os.environ", LOCALAPPDATA=str(self.root / "private")), self.assertRaises(ValueError):
            launcher.profile_path(self.root)
