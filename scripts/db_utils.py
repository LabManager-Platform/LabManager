"""Safe SQLite backup and restore helpers for the local LabManager instance."""
from datetime import datetime, timezone
from contextlib import closing, contextmanager
import os
from pathlib import Path
import sqlite3
import tempfile

PROJECT_ROOT = Path(__file__).resolve().parents[1]
INSTANCE_DIR = Path(
    os.environ.get("LABMANAGER_INSTANCE_DIR", PROJECT_ROOT / "instance")
).expanduser().resolve()
DATABASE_PATH = INSTANCE_DIR / "labmanager.sqlite3"
BACKUP_DIR = Path(os.environ.get("LABMANAGER_BACKUP_DIR", PROJECT_ROOT / "backups")).expanduser().resolve()
LATEST_SCHEMA_VERSION = 4
REQUIRED_TABLES = {"patients", "samples", "results"}


@contextmanager
def instance_lock(lock_path=None):
    """Acquire a non-blocking process lock shared by the app and restore command."""
    if lock_path is None:
        lock_path = INSTANCE_DIR / ".labmanager.lock"
    lock_path = Path(lock_path).expanduser().resolve()
    lock_path.parent.mkdir(parents=True, exist_ok=True)
    lock_file = open(lock_path, "a+b")

    try:
        if os.name == "nt":
            import msvcrt

            lock_file.seek(0, os.SEEK_END)
            if lock_file.tell() == 0:
                lock_file.write(b"0")
                lock_file.flush()
            lock_file.seek(0)
            try:
                msvcrt.locking(lock_file.fileno(), msvcrt.LK_NBLCK, 1)
            except OSError as error:
                raise RuntimeError(
                    "LabManager is running. Stop it before restoring the database."
                ) from error
        else:
            import fcntl

            try:
                fcntl.flock(lock_file.fileno(), fcntl.LOCK_EX | fcntl.LOCK_NB)
            except BlockingIOError as error:
                raise RuntimeError(
                    "LabManager is running. Stop it before restoring the database."
                ) from error

        yield
    finally:
        try:
            if os.name == "nt":
                import msvcrt

                lock_file.seek(0)
                msvcrt.locking(lock_file.fileno(), msvcrt.LK_UNLCK, 1)
            else:
                import fcntl

                fcntl.flock(lock_file.fileno(), fcntl.LOCK_UN)
        except OSError:
            pass
        lock_file.close()


def validate_database(path, max_schema_version=LATEST_SCHEMA_VERSION):
    path = Path(path).expanduser().resolve()
    if not path.is_file():
        raise ValueError(f"Database file does not exist: {path}")

    try:
        with closing(sqlite3.connect(path)) as db:
            integrity = db.execute("PRAGMA integrity_check").fetchone()[0]
            if integrity != "ok":
                raise ValueError(f"SQLite integrity check failed: {integrity}")
            foreign_key_errors = db.execute("PRAGMA foreign_key_check").fetchall()
            if foreign_key_errors:
                raise ValueError("Database contains foreign-key violations.")
            tables = {
                row[0]
                for row in db.execute(
                    "SELECT name FROM sqlite_master WHERE type = 'table'"
                ).fetchall()
            }
            version = db.execute("PRAGMA user_version").fetchone()[0]
            if version > max_schema_version:
                raise ValueError(
                    f"Database schema version {version} is newer than supported "
                    f"version {max_schema_version}."
                )
            required = set(REQUIRED_TABLES)
            if version >= 2:
                required.update({"users", "login_attempts"})
            if version >= 3:
                required.add("audit_events")
            missing = required - tables
            if missing:
                raise ValueError(
                    "Database is missing required tables for its schema version: "
                    + ", ".join(sorted(missing))
                )
            if version >= 4:
                user_columns = {
                    row[1] for row in db.execute("PRAGMA table_info(users)").fetchall()
                }
                missing_columns = {"session_version", "must_change_password"} - user_columns
                if missing_columns:
                    raise ValueError(
                        "Database is missing required user columns for schema version 4: "
                        + ", ".join(sorted(missing_columns))
                    )
    except sqlite3.DatabaseError as error:
        raise ValueError(f"Invalid SQLite database: {error}") from error

    return {"path": path, "schema_version": version, "integrity": integrity}


def _copy_database(source_path, destination_path):
    source = sqlite3.connect(source_path, timeout=10)
    try:
        destination = sqlite3.connect(destination_path, timeout=10)
        try:
            source.backup(destination)
            destination.commit()
        finally:
            destination.close()
    finally:
        source.close()


def backup_database(source_path=DATABASE_PATH, destination_path=None, overwrite=False):
    source = Path(source_path).expanduser().resolve()
    if not source.is_file():
        raise FileNotFoundError(f"Live database does not exist: {source}")

    if destination_path is None:
        stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S%fZ")
        destination = BACKUP_DIR / f"labmanager-{stamp}.sqlite3"
    else:
        destination = Path(destination_path).expanduser().resolve()

    if source == destination:
        raise ValueError("Backup destination must not be the live database file.")
    if destination.exists() and not overwrite:
        raise FileExistsError(f"Backup already exists: {destination}")

    destination.parent.mkdir(parents=True, exist_ok=True)
    descriptor, temporary_name = tempfile.mkstemp(
        prefix=f".{destination.name}.", suffix=".tmp", dir=destination.parent
    )
    os.close(descriptor)
    temporary = Path(temporary_name)

    try:
        _copy_database(source, temporary)
        validate_database(temporary)
        try:
            os.chmod(temporary, 0o600)
        except OSError:
            pass

        if overwrite:
            os.replace(temporary, destination)
        else:
            # A hard link gives an atomic no-overwrite publication on the same filesystem.
            os.link(temporary, destination)
            temporary.unlink()
        try:
            os.chmod(destination, 0o600)
        except OSError:
            pass
    finally:
        if temporary.exists():
            temporary.unlink()

    return destination


def prune_backups(backup_dir=BACKUP_DIR, keep=7, keep_safety=5, preserve_paths=()):
    """Retain recent backups while preserving explicitly selected source files."""

    if keep < 1 or keep_safety < 1:
        raise ValueError("Backup retention counts must be at least one.")
    directory = Path(backup_dir).expanduser().resolve()
    if not directory.exists():
        return []

    preserved = {Path(path).expanduser().resolve() for path in preserve_paths}
    removed = []
    groups = (
        (directory.glob("labmanager-*.sqlite3"), keep),
        (directory.glob("pre-restore-*.sqlite3"), keep_safety),
    )
    for candidates, limit in groups:
        files = sorted(
            (path for path in candidates if path.is_file()),
            key=lambda path: path.stat().st_mtime_ns,
            reverse=True,
        )
        preserved_files = [path for path in files if path.resolve() in preserved]
        remaining_slots = max(0, limit - len(preserved_files))
        retained = set(preserved_files)
        retained.update(
            path for path in files if path.resolve() not in preserved
        )
        retained = preserved_files + [
            path for path in files if path.resolve() not in preserved
        ][:remaining_slots]
        retained_set = set(retained)
        for old_file in files:
            if old_file not in retained_set:
                old_file.unlink()
                removed.append(old_file)
    return removed


def restore_database(
    backup_path,
    target_path=DATABASE_PATH,
    backup_dir=BACKUP_DIR,
):
    backup = Path(backup_path).expanduser().resolve()
    target = Path(target_path).expanduser().resolve()
    if backup == target:
        raise ValueError("Restore source must not be the live database file.")

    validate_database(backup)
    if not target.is_file():
        raise FileNotFoundError(
            "Live database does not exist; initialize LabManager before restoring."
        )

    stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S%fZ")
    safety_backup = Path(backup_dir).expanduser().resolve() / (
        f"pre-restore-{stamp}.sqlite3"
    )
    backup_database(target, safety_backup)
    # A selected older backup must survive retention cleanup until the restore copy is complete.
    prune_backups(backup_dir=backup_dir, preserve_paths=(backup,))

    target.parent.mkdir(parents=True, exist_ok=True)
    descriptor, temporary_name = tempfile.mkstemp(
        prefix=f".{target.name}.restore-", suffix=".tmp", dir=target.parent
    )
    os.close(descriptor)
    temporary = Path(temporary_name)

    try:
        backup_database(backup, temporary, overwrite=True)
        validate_database(temporary)
        os.replace(temporary, target)
        try:
            os.chmod(target, 0o600)
        except OSError:
            pass
    finally:
        if temporary.exists():
            temporary.unlink()

    return safety_backup
