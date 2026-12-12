"""Restore a verified SQLite backup after stopping the LabManager app."""
import argparse
from pathlib import Path

from scripts.db_utils import DATABASE_PATH, instance_lock, restore_database, validate_database


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("backup", help="Path to a previously created .sqlite3 backup.")
    parser.add_argument(
        "--yes",
        action="store_true",
        help="Skip the interactive RESTORE confirmation.",
    )
    args = parser.parse_args()

    backup = Path(args.backup).expanduser().resolve()
    try:
        info = validate_database(backup)
    except (OSError, ValueError) as error:
        parser.exit(1, f"Backup validation failed: {error}\n")

    print(f"Backup: {backup}")
    print(f"Schema version: {info['schema_version']}")
    print("Integrity: ok")
    print("IMPORTANT: stop LabManager before restoring the database.")
    if not args.yes:
        confirmation = input("Type RESTORE to continue: ")
        if confirmation != "RESTORE":
            print("Restore cancelled.")
            return 1

    try:
        with instance_lock():
            safety_backup = restore_database(backup, DATABASE_PATH)
    except (OSError, RuntimeError, ValueError) as error:
        parser.exit(1, f"Restore failed: {error}\n")

    print(f"Database restored from: {backup}")
    print(f"Pre-restore safety backup: {safety_backup}")
    print("Start LabManager; pending schema migrations will be applied on startup.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
