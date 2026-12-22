"""Failure-mode and file-permission tests for SQLite backup/restore."""
import os
from contextlib import closing
import sqlite3
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from scripts import db_utils


class BackupRestoreFailureModeTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory(prefix="labmanager-restore-failure-")
        self.root = Path(self.temp.name)
        self.live = self.root / "instance" / "labmanager.sqlite3"
        self.live.parent.mkdir(parents=True)
        self.backups = self.root / "backups"
        self.create_database(self.live, "live-before")

    def tearDown(self):
        self.temp.cleanup()

    @staticmethod
    def create_database(path, marker):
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
                    patient_id INTEGER NOT NULL,
                    sample_type TEXT NOT NULL,
                    collected_at TEXT NOT NULL,
                    status TEXT NOT NULL
                );
                CREATE TABLE results (
                    id INTEGER PRIMARY KEY,
                    sample_id INTEGER NOT NULL,
                    test_name TEXT NOT NULL,
                    value REAL NOT NULL,
                    unit TEXT NOT NULL,
                    reference_min REAL,
                    reference_max REAL,
                    created_at TEXT NOT NULL
                );
                """
            )
            db.execute(
                "INSERT INTO patients (patient_code, full_name, created_at) VALUES (?, ?, ?)",
                (marker, "Synthetic Person", "2026-12-13"),
            )
            db.execute("PRAGMA user_version = 1")

    @staticmethod
    def marker(path):
        with closing(sqlite3.connect(path)) as db, db:
            return db.execute("SELECT patient_code FROM patients").fetchone()[0]

    def test_interrupted_atomic_replace_keeps_live_database_unchanged(self):
        source = self.root / "restore-source.sqlite3"
        self.create_database(source, "from-backup")
        backup = self.backups / "source.sqlite3"
        db_utils.backup_database(source, backup)

        real_replace = os.replace

        def fail_only_when_publishing_live_database(src, dst):
            if Path(dst).resolve() == self.live.resolve():
                raise OSError("simulated disk/publish failure")
            return real_replace(src, dst)

        with patch("scripts.db_utils.os.replace", side_effect=fail_only_when_publishing_live_database):
            with self.assertRaisesRegex(OSError, "simulated"):
                db_utils.restore_database(
                    backup, target_path=self.live, backup_dir=self.backups
                )

        self.assertEqual(self.marker(self.live), "live-before")
        safety_copies = list(self.backups.glob("pre-restore-*.sqlite3"))
        self.assertEqual(len(safety_copies), 1)
        self.assertEqual(self.marker(safety_copies[0]), "live-before")
        self.assertEqual(list(self.live.parent.glob(".labmanager.sqlite3.restore-*.tmp")), [])


    def test_restore_preserves_selected_old_backup_during_retention_cleanup(self):
        self.backups.mkdir(parents=True, exist_ok=True)
        selected = self.backups / "labmanager-000.sqlite3"
        source = self.root / "selected-source.sqlite3"
        self.create_database(source, "selected-oldest")
        db_utils.backup_database(source, selected)
        os.utime(selected, (1, 1))

        other_backups = []
        for index in range(1, 8):
            source = self.root / f"source-{index}.sqlite3"
            self.create_database(source, f"other-{index}")
            destination = self.backups / f"labmanager-{index:03d}.sqlite3"
            db_utils.backup_database(source, destination)
            os.utime(destination, (index + 1, index + 1))
            other_backups.append(destination)

        db_utils.restore_database(
            selected, target_path=self.live, backup_dir=self.backups
        )

        self.assertTrue(selected.is_file())
        self.assertEqual(self.marker(self.live), "selected-oldest")
        self.assertFalse(other_backups[0].exists())
        self.assertTrue(all(path.is_file() for path in other_backups[1:]))
        self.assertEqual(len(list(self.backups.glob("pre-restore-*.sqlite3"))), 1)

    @unittest.skipUnless(os.name == "posix", "POSIX file mode semantics required")
    def test_backup_permissions_are_restricted_to_owner(self):
        backup = self.backups / "restricted.sqlite3"
        db_utils.backup_database(self.live, backup)
        self.assertEqual(backup.stat().st_mode & 0o777, 0o600)


if __name__ == "__main__":
    unittest.main()
