"""Development edition and local capability checks with isolated storage."""
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase
from unittest.mock import patch
from zipfile import ZipFile
import json
import os
import subprocess
import sys

from src.fable_realm.infrastructure import eidos_developer_access as access
from src.fable_realm.infrastructure import eidos_distribution as distribution


class DeveloperAccessTest(TestCase):
    def setUp(self):
        temp = TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        env = patch.dict(os.environ, LOCALAPPDATA=str(self.root))
        env.start()
        self.addCleanup(env.stop)
        edition = patch.object(access, "developer_build", return_value=True)
        self.edition = edition.start()
        self.addCleanup(edition.stop)
        self.gate = access.DeveloperAccess()
        self.password = "local test phrase 2026"

    def test_user_edition_denies_even_existing_credentials(self):
        self.gate.enroll(self.password, self.password)
        self.gate.unlock(self.password)
        self.gate.require()
        self.edition.return_value = False
        self.assertFalse(self.gate.active())
        for action in (self.gate.require, self.gate.configured, lambda: self.gate.unlock(self.password), lambda: self.gate.enroll(self.password,self.password)):
            with self.assertRaises(PermissionError):
                action()

    def test_enrollment_unlock_expiration_and_revocation(self):
        with self.assertRaises(PermissionError): self.gate.require()
        with self.assertRaises(ValueError): self.gate.enroll("short", "short")
        self.assertFalse(access.preference_path().exists())
        self.gate.enroll(self.password,self.password)
        raw=access.preference_path().read_bytes()
        self.assertNotIn(self.password.encode(),raw)
        with self.assertRaises(PermissionError): self.gate.enroll(self.password,self.password)
        self.assertEqual(raw,access.preference_path().read_bytes())
        with patch.object(access.time,"monotonic",return_value=100):
            self.gate.unlock(self.password)
            self.gate.require()
        with patch.object(access.time,"monotonic",return_value=100+access.DURATION):
            with self.assertRaises(PermissionError): self.gate.require()
        self.gate.unlock(self.password)
        access.preference_path().unlink()
        with self.assertRaises(PermissionError): self.gate.require()
        self.assertFalse(self.gate.active())

    def test_wrong_password_throttle_and_new_session_locked(self):
        self.gate.enroll(self.password,self.password)
        with patch.object(access.time,"monotonic",return_value=100):
            for _ in range(3):
                with self.assertRaises(PermissionError): self.gate.unlock("wrong")
            with self.assertRaisesRegex(PermissionError,"Too many"):
                self.gate.unlock(self.password)
        with patch.object(access.time,"monotonic",return_value=161):
            self.gate.unlock(self.password)
            self.gate.require()
            self.gate.lock()
            with self.assertRaises(PermissionError): self.gate.require()
            with self.assertRaises(PermissionError): access.DeveloperAccess().require()

    def test_remembered_session_restores_fixed_deadline_and_revokes(self):
        self.gate.enroll(self.password, self.password)
        # Isolate DPAPI in behavioral tests; real Windows encryption is tested separately.
        def protected(data, *, decrypt=False):
            return data[5:] if decrypt else b"seal:" + data
        with patch.object(access, "dpapi", side_effect=protected):
            with patch.object(access.time, "time", return_value=10000), patch.object(access.time, "monotonic", return_value=100):
                self.gate.unlock(self.password)
                self.assertFalse(access.session_path().exists())
                self.gate.remember()
                self.assertNotIn(self.password.encode(), access.session_path().read_bytes())
            with patch.object(access.time, "time", return_value=10300), patch.object(access.time, "monotonic", return_value=400):
                resumed = access.DeveloperAccess()
                resumed.require()
                self.assertEqual(resumed.deadline, 100 + access.DURATION)
                self.assertEqual(resumed.wall_deadline, 10000 + access.DURATION)
                resumed.lock()
                self.assertFalse(access.session_path().exists())
                self.assertFalse(access.DeveloperAccess().active())
                self.assertFalse(self.gate.active())

    def test_remembered_session_rejects_expiry_clock_rollback_and_changed_credentials(self):
        self.gate.enroll(self.password, self.password)
        with patch.object(access, "dpapi", side_effect=lambda data, **kw: data):
            with patch.object(access.time, "time", return_value=10000), patch.object(access.time, "monotonic", return_value=100):
                self.gate.unlock(self.password)
                self.gate.remember()
            for wall, tick in ((11800, 1900), (9999, 101), (10001, 99), (10001, 1900), (11800, 101)):
                with patch.object(access.time, "time", return_value=wall), patch.object(access.time, "monotonic", return_value=tick):
                    self.assertFalse(access.DeveloperAccess().active())
            with patch.object(access.time, "time", return_value=10010), patch.object(access.time, "monotonic", return_value=110):
                self.assertTrue(access.DeveloperAccess().active())
                original=access.preference_path().read_bytes()
                record=json.loads(original)
                record["hash"]="00"*32
                access.preference_path().write_text(json.dumps(record), encoding="utf-8")
                self.assertFalse(access.DeveloperAccess().active())
                self.assertFalse(self.gate.active())
                access.preference_path().write_bytes(original)
                self.edition.return_value=False
                self.assertFalse(access.DeveloperAccess().active())
                self.edition.return_value=True
                access.session_path().write_bytes(b"corrupt")
                self.assertFalse(access.DeveloperAccess().active())

    def test_remember_failure_does_not_unlock_on_restart(self):
        self.gate.enroll(self.password, self.password)
        self.gate.unlock(self.password)
        with patch.object(access, "dpapi", side_effect=OSError("unavailable")):
            with self.assertRaises(OSError):
                self.gate.remember()
            self.gate.require()
            self.assertFalse(access.DeveloperAccess().active())

    def test_exported_edition_is_build_bound(self):
        source = Path(__file__).resolve().parents[1]
        for edition in ("user", "dev"):
            archive=self.root/(edition+".zip")
            distribution.export_distribution(source, archive, edition=edition)
            target=self.root/edition
            with ZipFile(archive) as z:
                self.assertEqual(z.read("eidos_engine/_edition.py"), ("EDITION = "+repr(edition)+"\n").encode())
                manifest=json.loads(z.read("distribution-manifest.json"))
                self.assertIn("eidos_engine/_edition.py",manifest)
                z.extractall(target)
            job=subprocess.run([sys.executable,"-B","-c","from eidos_engine.infrastructure.eidos_developer_access import developer_build; print(developer_build())"],cwd=target,check=True,capture_output=True,text=True,env=dict(os.environ,EIDOS_DEV="1"))
            self.assertEqual(job.stdout.strip(),str(edition=="dev"))
