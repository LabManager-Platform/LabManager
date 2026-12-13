import importlib
from contextlib import closing
import os
import sqlite3
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import scripts.db_utils as db_utils

from scripts.db_utils import backup_database, prune_backups, restore_database, validate_database


class DatabaseBackupRestoreTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory(prefix="labmanager-backup-test-")
        self.root = Path(self.temp.name)
        self.live = self.root / "instance" / "labmanager.sqlite3"
        self.live.parent.mkdir(parents=True)
        self.backup_dir = self.root / "backups"
        self.create_database(self.live, "live-before", schema_version=4)

    def tearDown(self):
        self.temp.cleanup()

    def create_database(self, path, patient_code, schema_version=3):
        with closing(sqlite3.connect(path)) as db, db:
            db.executescript(
                """
                CREATE TABLE patients (
                    id INTEGER PRIMARY KEY,
                    patient_code TEXT NOT NULL UNIQUE,
                    full_name TEXT NOT NULL,
                    created_at TEXT NOT NULL
                );
                CREATE TABLE samples (
                    id INTEGER PRIMARY KEY,
                    sample_code TEXT NOT NULL UNIQUE,
                    patient_id INTEGER NOT NULL REFERENCES patients(id),
                    sample_type TEXT NOT NULL,
                    collected_at TEXT NOT NULL,
                    status TEXT NOT NULL
                );
                CREATE TABLE results (
                    id INTEGER PRIMARY KEY,
                    sample_id INTEGER NOT NULL REFERENCES samples(id),
                    test_name TEXT NOT NULL,
                    value REAL NOT NULL,
                    unit TEXT NOT NULL,
                    reference_min REAL,
                    reference_max REAL,
                    created_at TEXT NOT NULL
                );
                CREATE TABLE users (
                    id INTEGER PRIMARY KEY,
                    username TEXT NOT NULL UNIQUE,
                    password_hash TEXT NOT NULL,
                    role TEXT NOT NULL,
                    is_active INTEGER NOT NULL,
                    created_at TEXT NOT NULL
                );
                CREATE TABLE login_attempts (
                    username TEXT PRIMARY KEY,
                    attempts INTEGER NOT NULL,
                    window_started_at INTEGER NOT NULL
                );
                CREATE TABLE audit_events (
                    id INTEGER PRIMARY KEY,
                    actor_user_id INTEGER REFERENCES users(id),
                    event_type TEXT NOT NULL,
                    entity_type TEXT,
                    entity_id INTEGER,
                    created_at TEXT NOT NULL
                );
                """
            )
            db.execute(
                "INSERT INTO patients (patient_code, full_name, created_at) VALUES (?, ?, ?)",
                (patient_code, "Synthetic Person", "2026-12-13"),
            )
            if schema_version >= 4:
                db.execute(
                    "ALTER TABLE users ADD COLUMN session_version INTEGER NOT NULL DEFAULT 0"
                )
                db.execute(
                    "ALTER TABLE users ADD COLUMN must_change_password INTEGER NOT NULL DEFAULT 0"
                )
            db.execute(f"PRAGMA user_version = {schema_version}")

    def patient_codes(self, path):
        with closing(sqlite3.connect(path)) as db, db:
            return [
                row[0]
                for row in db.execute(
                    "SELECT patient_code FROM patients ORDER BY patient_code"
                )
            ]

    def test_configured_instance_directory_is_shared_by_backup_and_lock(self):
        configured = self.root / "custom" / "nested" / "instance"
        try:
            with patch.dict(
                os.environ, {"LABMANAGER_INSTANCE_DIR": str(configured)}
            ):
                importlib.reload(db_utils)
                self.assertEqual(
                    db_utils.DATABASE_PATH,
                    (configured / "labmanager.sqlite3").resolve(),
                )
                with db_utils.instance_lock():
                    pass
                self.assertTrue((configured / ".labmanager.lock").is_file())
        finally:
            importlib.reload(db_utils)

    def test_backup_uses_consistent_sqlite_copy_and_validates_integrity(self):
        destination = self.backup_dir / "manual.sqlite3"
        result = backup_database(self.live, destination)
        self.assertEqual(result, destination.resolve())
        info = validate_database(result)
        self.assertEqual(info["schema_version"], 4)
        self.assertEqual(info["integrity"], "ok")
        self.assertEqual(self.patient_codes(result), ["live-before"])

    def test_backup_refuses_overwrite_without_explicit_flag(self):
        destination = self.backup_dir / "existing.sqlite3"
        backup_database(self.live, destination)
        with self.assertRaises(FileExistsError):
            backup_database(self.live, destination)
        self.assertEqual(self.patient_codes(destination), ["live-before"])

    def test_backup_retention_keeps_newest_routine_and_safety_snapshots(self):
        self.backup_dir.mkdir(parents=True, exist_ok=True)
        for index in range(5):
            path = self.backup_dir / f"labmanager-{index}.sqlite3"
            backup_database(self.live, path)
            path.touch()
            import os
            os.utime(path, (index + 1, index + 1))
        for index in range(3):
            path = self.backup_dir / f"pre-restore-{index}.sqlite3"
            backup_database(self.live, path)
            path.touch()
            import os
            os.utime(path, (index + 1, index + 1))

        removed = prune_backups(self.backup_dir, keep=2, keep_safety=1)
        routine = list(self.backup_dir.glob("labmanager-*.sqlite3"))
        safety = list(self.backup_dir.glob("pre-restore-*.sqlite3"))
        self.assertEqual(len(routine), 2)
        self.assertEqual(len(safety), 1)
        self.assertEqual(len(removed), 5)

    def test_backup_retention_rejects_zero_or_negative_limits(self):
        with self.assertRaises(ValueError):
            prune_backups(self.backup_dir, keep=0)
        with self.assertRaises(ValueError):
            prune_backups(self.backup_dir, keep=1, keep_safety=0)

    def test_restore_replaces_database_and_keeps_pre_restore_safety_copy(self):
        source = self.root / "source.sqlite3"
        self.create_database(source, "from-backup", schema_version=4)
        backup = self.backup_dir / "restore-source.sqlite3"
        backup_database(source, backup)

        safety_backup = restore_database(
            backup, target_path=self.live, backup_dir=self.backup_dir
        )

        self.assertTrue(safety_backup.is_file())
        self.assertEqual(self.patient_codes(self.live), ["from-backup"])
        self.assertEqual(self.patient_codes(safety_backup), ["live-before"])
        self.assertEqual(validate_database(self.live)["integrity"], "ok")

    def test_invalid_backup_is_rejected_without_touching_live_database(self):
        invalid = self.backup_dir / "not-a-database.sqlite3"
        invalid.parent.mkdir(parents=True, exist_ok=True)
        invalid.write_text("not sqlite", encoding="utf-8")
        with self.assertRaises(ValueError):
            restore_database(invalid, target_path=self.live, backup_dir=self.backup_dir)
        self.assertEqual(self.patient_codes(self.live), ["live-before"])

    def test_restore_rejects_a_database_from_a_newer_schema(self):
        future = self.root / "future.sqlite3"
        self.create_database(future, "future-schema", schema_version=5)
        with self.assertRaises(ValueError):
            restore_database(future, target_path=self.live, backup_dir=self.backup_dir)
        self.assertEqual(self.patient_codes(self.live), ["live-before"])


if __name__ == "__main__":
    unittest.main()
