import importlib.util
from contextlib import closing
import sqlite3
import sys
import tempfile
import types
import unittest
from pathlib import Path
from unittest.mock import patch


PROJECT_ROOT = Path(__file__).resolve().parents[1]


class CreateAdminBootstrapTests(unittest.TestCase):
    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory(prefix="labmanager-admin-test-")
        self.database = Path(self.temp_dir.name) / "labmanager.sqlite3"
        with closing(sqlite3.connect(self.database)) as db, db:
            db.execute(
                "CREATE TABLE users ("
                "id INTEGER PRIMARY KEY, username TEXT UNIQUE NOT NULL, "
                "password_hash TEXT NOT NULL, role TEXT NOT NULL, "
                "is_active INTEGER NOT NULL, created_at TEXT NOT NULL)"
            )

        fake_app = types.ModuleType("app")
        fake_app.DATABASE = self.database
        fake_app.initialize_database = lambda: None
        fake_app.valid_password = lambda value: isinstance(value, str) and 12 <= len(value) <= 128
        fake_app.valid_username = lambda value: isinstance(value, str) and 3 <= len(value) <= 32

        self.module_name = "labmanager_test_create_admin"
        spec = importlib.util.spec_from_file_location(
            self.module_name, PROJECT_ROOT / "scripts" / "create_admin.py"
        )
        self.module = importlib.util.module_from_spec(spec)
        with patch.dict(sys.modules, {"app": fake_app}):
            spec.loader.exec_module(self.module)

    def tearDown(self):
        sys.modules.pop(self.module_name, None)
        self.temp_dir.cleanup()

    def add_user(self, username, role="viewer", is_active=1):
        with closing(sqlite3.connect(self.database)) as db, db:
            db.execute(
                "INSERT INTO users "
                "(username, password_hash, role, is_active, created_at) "
                "VALUES (?, 'hash', ?, ?, '2026-12-13T00:00:00+00:00')",
                (username, role, is_active),
            )

    def test_if_needed_exits_successfully_when_active_admin_exists(self):
        self.add_user("admin", role="admin")
        with patch("builtins.input") as prompt:
            self.assertEqual(self.module.main(["--if-needed"]), 0)
        prompt.assert_not_called()

    def test_existing_active_admin_without_if_needed_is_an_error(self):
        self.add_user("admin", role="admin")
        with patch("builtins.input") as prompt:
            self.assertEqual(self.module.main([]), 1)
        prompt.assert_not_called()

    def test_existing_non_admin_account_does_not_block_admin_creation(self):
        self.add_user("technician", role="technician")
        with (
            patch("builtins.input", return_value="newadmin"),
            patch.object(self.module.getpass, "getpass", side_effect=[
                "Strong-Admin-Password-123",
                "Strong-Admin-Password-123",
            ]),
        ):
            self.assertEqual(self.module.main([]), 0)

        with closing(sqlite3.connect(self.database)) as db, db:
            row = db.execute(
                "SELECT role, is_active FROM users WHERE username = 'newadmin'"
            ).fetchone()
        self.assertEqual(row, ("admin", 1))

    def test_inactive_admin_does_not_satisfy_bootstrap_requirement(self):
        self.add_user("disabled-admin", role="admin", is_active=0)
        with (
            patch("builtins.input", return_value="replacement"),
            patch.object(self.module.getpass, "getpass", side_effect=[
                "Strong-Admin-Password-123",
                "Strong-Admin-Password-123",
            ]),
        ):
            self.assertEqual(self.module.main([]), 0)

        with closing(sqlite3.connect(self.database)) as db, db:
            active_admins = db.execute(
                "SELECT COUNT(*) FROM users WHERE role = 'admin' AND is_active = 1"
            ).fetchone()[0]
        self.assertEqual(active_admins, 1)


if __name__ == "__main__":
    unittest.main()
