"""Create the first active local administrator account for LabManager."""
from datetime import datetime, timezone
import argparse
from contextlib import closing
import getpass
import sqlite3
import sys

from werkzeug.security import generate_password_hash

from app import DATABASE, initialize_database, valid_password, valid_username


def configure_console_encoding():
    """Prefer UTF-8 output so Persian CLI messages work on Windows and CI."""
    for stream in (sys.stdout, sys.stderr):
        reconfigure = getattr(stream, "reconfigure", None)
        if callable(reconfigure):
            reconfigure(encoding="utf-8", errors="backslashreplace")


def active_administrator_exists(database):
    """Return whether the database already has an active administrator."""
    with closing(sqlite3.connect(database, timeout=10)) as db, db:
        return db.execute(
            "SELECT 1 FROM users WHERE role = 'admin' AND is_active = 1 LIMIT 1"
        ).fetchone() is not None


def main(argv=None):
    configure_console_encoding()
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--if-needed",
        action="store_true",
        help="Exit successfully without prompting when an active administrator exists.",
    )
    args = parser.parse_args(argv)

    initialize_database()
    if active_administrator_exists(DATABASE):
        print("حساب مدیر فعال از قبل وجود دارد؛ نیازی به ایجاد مدیر اولیه نیست.")
        return 0 if args.if_needed else 1

    print("ایجاد نخستین حساب مدیر LabManager")
    username = input("نام کاربری مدیر (۳ تا ۳۲ نویسه): ").strip().lower()
    if not valid_username(username):
        print("نام کاربری معتبر نیست.")
        return 1

    password = getpass.getpass("گذرواژه (حداقل ۱۲ نویسه): ")
    confirmation = getpass.getpass("تکرار گذرواژه: ")
    if not valid_password(password):
        print("گذرواژه باید بین ۱۲ تا ۱۲۸ نویسه باشد.")
        return 1
    if password != confirmation:
        print("گذرواژه‌ها یکسان نیستند.")
        return 1

    try:
        # Serialize the final check and insert so two bootstrap processes cannot
        # both create an administrator after observing an empty admin set.
        with closing(sqlite3.connect(DATABASE, timeout=10)) as db, db:
            db.execute("BEGIN IMMEDIATE")
            if db.execute(
                "SELECT 1 FROM users WHERE role = 'admin' AND is_active = 1 LIMIT 1"
            ).fetchone():
                db.rollback()
                print("در این فاصله یک حساب مدیر فعال ایجاد شده است.")
                return 0 if args.if_needed else 1

            db.execute(
                "INSERT INTO users (username, password_hash, role, is_active, created_at) "
                "VALUES (?, ?, 'admin', 1, ?)",
                (
                    username,
                    generate_password_hash(password),
                    datetime.now(timezone.utc).isoformat(timespec="seconds"),
                ),
            )
            db.commit()
    except sqlite3.IntegrityError:
        print("این نام کاربری قبلاً ثبت شده است.")
        return 1

    print("حساب مدیر ایجاد شد. اکنون LabManager را اجرا کن.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
