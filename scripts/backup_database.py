"""Create and verify a consistent SQLite backup of LabManager."""
import argparse

from scripts.db_utils import DATABASE_PATH, backup_database, validate_database


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--output",
        help="Backup destination. Defaults to backups/labmanager-<UTC timestamp>.sqlite3.",
    )
    parser.add_argument(
        "--overwrite",
        action="store_true",
        help="Allow replacing an existing backup file at the requested destination.",
    )
    args = parser.parse_args()

    try:
        destination = backup_database(
            DATABASE_PATH, args.output, overwrite=args.overwrite
        )
        info = validate_database(destination)
    except (OSError, ValueError) as error:
        parser.exit(1, f"Backup failed: {error}\n")

    print(f"Backup created: {destination}")
    print(f"Schema version: {info['schema_version']}")
    print(f"Integrity: {info['integrity']}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
