"""Create and verify a consistent SQLite backup of LabManager."""
import argparse

from scripts.db_utils import BACKUP_DIR, DATABASE_PATH, backup_database, prune_backups, validate_database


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
    parser.add_argument(
        "--keep",
        type=int,
        default=7,
        help="Number of routine snapshots to retain in the default backups directory (default: 7).",
    )
    args = parser.parse_args()

    if args.keep < 1:
        parser.error("--keep must be at least 1")
    try:
        destination = backup_database(
            DATABASE_PATH, args.output, overwrite=args.overwrite
        )
        info = validate_database(destination)
        removed = (
            prune_backups(BACKUP_DIR, keep=args.keep)
            if args.output is None
            else []
        )
    except (OSError, ValueError) as error:
        parser.exit(1, f"Backup failed: {error}\n")

    print(f"Backup created: {destination}")
    print(f"Schema version: {info['schema_version']}")
    print(f"Integrity: {info['integrity']}")
    print(f"Older snapshots removed: {len(removed)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
