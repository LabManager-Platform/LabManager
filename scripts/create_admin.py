"""Create the first local administrator account for LabManager."""
from datetime import datetime, timezone
import argparse
import getpass
import sqlite3
import sys

from werkzeug.security import generate_password_hash

from app import DATABASE, initialize_database, valid_password, valid_username


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--if-needed",
        action="store_true",
        help="Exit successfully without prompting when an account already exists.",
    )
    parser.parse_args()

    initialize_database()
    with sqlite3.connect(DATABASE) as db:
        count = db.execute("SELECT COUNT(*) FROM users").fetchone()[0]
        if count:
            print("حساب کاربری از قبل وجود دارد؛ راه‌اندازی مدیر اولیه لازم نیست.")
            return 0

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
