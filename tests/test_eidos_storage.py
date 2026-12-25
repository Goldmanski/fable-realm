from contextlib import nullcontext
from pathlib import Path
import os
import sqlite3
from tempfile import TemporaryDirectory
from unittest import TestCase
from unittest.mock import patch

from tools.eidos import storage
from tools.eidos import storage_migration as migration
from tools.eidos.history import local_storage, repository_key
from tools.eidos.analytics.database import database_path
from tools.eidos.tool_session import session_directory


class StorageTest(TestCase):
    def setUp(self):
        temp = TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.base = Path(temp.name).resolve()
        env = patch.dict(os.environ, {"LOCALAPPDATA": str(self.base / "local")})
        env.start()
        self.addCleanup(env.stop)
        self.source, self.target = storage.storage_locations()
        self.root = self.base / "workspace"
        self.root.mkdir()
        (self.source / "update-backups/run").mkdir(parents=True)
        (self.source / "update-backups/run/journal.json").write_bytes(b"synthetic")
        db = self.source / "eidos/analytics.db"
        db.parent.mkdir()
        with sqlite3.connect(db) as connection:
            connection.execute("CREATE TABLE sample (n INTEGER)")
            connection.execute("INSERT INTO sample VALUES (42)")
        connection.close()

    def test_explicit_migration_preserves_source_and_unifies_consumers(self):
        before = migration.inventory(self.source)
        self.assertEqual(local_storage(self.root), self.source)
        with patch.object(migration, "quiet_server", return_value=nullcontext()):
            migration.migrate(self.source, self.target, before)
        self.assertEqual(migration.inventory(self.source), before)
        self.assertEqual(migration.inventory(self.target), before)
        self.assertEqual(local_storage(self.root), self.target)
        self.assertEqual(database_path(self.root), self.target / "eidos/analytics.db")
        self.assertEqual(session_directory(), self.target / "eidos-tool-sessions")
        with self.assertRaises(ValueError):
            migration.ensure_destination(self.target)

    def test_refuses_sidecar_or_conflicting_destination(self):
        sidecar = self.source / "eidos/analytics.db-wal"
        sidecar.touch()
        with self.assertRaises(ValueError):
            migration.inventory(self.source)
        sidecar.unlink()
        self.target.mkdir(parents=True)
        with self.assertRaises(ValueError):
            storage.storage_root()

    def test_refuses_changed_source(self):
        before = migration.inventory(self.source)
        (self.source / "update-backups/run/journal.json").write_bytes(b"changed")
        with patch.object(migration, "quiet_server", return_value=nullcontext()):
            with self.assertRaises(ValueError):
                migration.migrate(self.source, self.target, before)
        self.assertFalse(self.target.exists())
        self.assertEqual(storage.storage_root(), self.source)

    def test_existing_pairing_stays_and_new_pairing_is_independent(self):
        from src.fable_realm.ui.eidos_desktop_server import pairing_directory
        legacy = self.source / "eidos-chrome" / repository_key(self.root)
        legacy.mkdir(parents=True)
        self.assertEqual(pairing_directory(self.root), legacy)
        other = self.base / "other"
        other.mkdir()
        self.assertEqual(pairing_directory(other), self.target.parent / "chrome" / repository_key(other))

    def test_empty_registry_can_be_repaired_but_other_install_is_protected(self):
        from src.fable_realm.ui import eidos_chrome_host as host
        from unittest.mock import MagicMock
        key = MagicMock()
        key.__enter__.return_value = key
        with patch.object(host.winreg, "OpenKey", return_value=key), patch.object(host.winreg, "CreateKey", return_value=key), patch.object(host.winreg, "SetValueEx") as set_value, patch.object(host.winreg, "QueryValue", return_value=""):
            host.register(self.root, "a" * 32)
            set_value.assert_called_once()
        with patch.object(host.winreg, "OpenKey", return_value=key), patch.object(host.winreg, "QueryValue", return_value="C:/other/host.json"):
            with self.assertRaises(ValueError):
                host.register(self.root, "a" * 32)
