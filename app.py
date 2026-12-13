from datetime import date, datetime, timedelta, timezone
import ipaddress
import json
import logging
from pathlib import Path
from urllib.parse import urlparse
import math
import hmac
import os
import re
import secrets
import sqlite3
from logging.handlers import RotatingFileHandler
import time

from flask import Flask, abort, flash, g, redirect, render_template, request, session, url_for

from lab_agent import AgentUnavailable, answer_question
from translations import translate
from werkzeug.security import check_password_hash, generate_password_hash
from scripts.db_utils import instance_lock
from scripts.validators import (
    clean_text,
    parse_finite_float,
    parse_optional_finite_float,
    parse_positive_int,
    valid_iso_date,
    valid_reference_range,
)

BASE_DIR = Path(__file__).resolve().parent
INSTANCE_DIR = Path(
    os.environ.get("LABMANAGER_INSTANCE_DIR", BASE_DIR / "instance")
).expanduser().resolve()
INSTANCE_DIR.mkdir(parents=True, exist_ok=True)
DATABASE = INSTANCE_DIR / "labmanager.sqlite3"

app = Flask(__name__)


def load_secret_key():
    """Load a stable secret from the environment or create a local instance key."""
    configured_key = os.environ.get("LABMANAGER_SECRET_KEY")
    if configured_key:
        if len(configured_key) < 32:
            raise RuntimeError("LABMANAGER_SECRET_KEY must contain at least 32 characters.")
        return configured_key

    key_path = INSTANCE_DIR / "secret_key"
    try:
        descriptor = os.open(key_path, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
    except FileExistsError:
        key = key_path.read_text(encoding="utf-8").strip()
        if len(key) < 64:
            raise RuntimeError("The local session key file is invalid; restore a valid key before starting.")
        return key
    else:
        key = secrets.token_hex(32)
        with os.fdopen(descriptor, "w", encoding="utf-8") as key_file:
            key_file.write(key)
        return key


def env_flag(name, default=False):
    value = os.environ.get(name)
    if value is None:
        return default
    return value.strip().lower() in {"1", "true", "yes", "on"}


app.config.update(
    SECRET_KEY=load_secret_key(),
    SESSION_COOKIE_HTTPONLY=True,
    SESSION_COOKIE_SAMESITE="Lax",
    SESSION_COOKIE_SECURE=env_flag("LABMANAGER_COOKIE_SECURE", False),
    MAX_CONTENT_LENGTH=1 * 1024 * 1024,
    MAX_FORM_MEMORY_SIZE=256 * 1024,
    MAX_FORM_PARTS=50,
    SESSION_COOKIE_PATH="/",
    PERMANENT_SESSION_LIFETIME=timedelta(minutes=30),
    SESSION_REFRESH_EACH_REQUEST=True,
)


DUMMY_PASSWORD_HASH = generate_password_hash(secrets.token_urlsafe(32))


class JsonLogFormatter(logging.Formatter):
    """Emit operational metadata only; never serialize request data or identities."""

    def format(self, record):
        payload = {
            "timestamp": datetime.now(timezone.utc).isoformat(timespec="milliseconds"),
            "level": record.levelname,
            "logger": record.name,
            "message": record.getMessage(),
        }
        for field in (
            "request_id",
            "method",
            "endpoint",
            "status_code",
            "duration_ms",
            "exception_type",
        ):
            if hasattr(record, field):
                payload[field] = getattr(record, field)
        if record.exc_info:
            payload["exception"] = self.formatException(record.exc_info)
        return json.dumps(payload, ensure_ascii=False)


def configure_logging():
    log_path = INSTANCE_DIR / "labmanager.log"
    handler = RotatingFileHandler(
        log_path, maxBytes=1_048_576, backupCount=3, encoding="utf-8"
    )
    handler.setFormatter(JsonLogFormatter())
    app.logger.addHandler(handler)
    app.logger.setLevel(logging.INFO)


configure_logging()


def generate_csrf_token():
    token = session.get("_csrf_token")
    if token is None:
        token = secrets.token_urlsafe(32)
        session["_csrf_token"] = token
    return token


@app.before_request
def load_locale():
    locale = session.get("locale", "fa")
    g.locale = locale if locale in {"fa", "en"} else "fa"


def tr(message):
    return translate(message, getattr(g, "locale", "fa"))


@app.context_processor
def inject_csrf_token():
    return {
        "csrf_token": generate_csrf_token,
        "current_user": getattr(g, "user", None),
        "locale": getattr(g, "locale", "fa"),
        "direction": "rtl" if getattr(g, "locale", "fa") == "fa" else "ltr",
        "t": tr,
    }


@app.route("/language/<locale>", methods=["POST"])
def set_language(locale):
    if locale not in {"fa", "en"}:
        abort(404)
    session["locale"] = locale
    return_to = request.form.get("return_to", "")
    target = None
    if return_to == "dashboard":
        target = url_for("dashboard")
    elif return_to == "patients":
        target = url_for("patients")
    elif return_to == "samples":
        target = url_for("samples")
    elif return_to == "results":
        target = url_for("results")
    elif return_to == "assistant":
        target = url_for("assistant")
    elif return_to == "users":
        target = url_for("users")
    elif return_to == "audit_log":
        target = url_for("audit_log")
    elif return_to == "account_password":
        target = url_for("account_password")
    elif return_to == "login":
        target = url_for("login")
    if target is None:
        target = url_for("dashboard") if session.get("user_id") else url_for("login")
    return redirect(target)


def record_audit_event(db, event_type, entity_type=None, entity_id=None, actor_id=None):
    """Write a minimal audit event; never include names, codes, values, or passwords."""
    if actor_id is None:
        actor_id = session.get("user_id")
    db.execute(
        "INSERT INTO audit_events (actor_user_id, event_type, entity_type, entity_id, created_at) "
        "VALUES (?, ?, ?, ?, ?)",
        (
            actor_id,
            event_type,
            entity_type,
            entity_id,
            datetime.now(timezone.utc).isoformat(timespec="seconds"),
        ),
    )


def valid_password(password):
    return isinstance(password, str) and 12 <= len(password) <= 128 and chr(0) not in password


def valid_username(username):
    return isinstance(username, str) and re.fullmatch(r"[A-Za-z0-9_.-]{3,32}", username) is not None


@app.route("/login", methods=["GET", "POST"])
def login():
    if session.get("user_id"):
        return redirect(url_for("dashboard"))
    if request.method == "POST":
        username = (request.form.get("username") or "").strip().lower()
        password = request.form.get("password") or ""
        now = int(time.time())
        with get_db() as db:
            db.execute(
                "DELETE FROM login_attempts WHERE window_started_at <= ?",
                (now - 900,),
            )
        user = None
        attempts = None
        if valid_username(username):
            attempts = get_db().execute(
                "SELECT attempts, window_started_at FROM login_attempts WHERE username = ?",
                (username,),
            ).fetchone()
        locked = bool(
            attempts
            and now - attempts["window_started_at"] < 900
            and attempts["attempts"] >= 5
        )
        if not locked and valid_username(username) and password and len(password) <= 128:
            user = get_db().execute(
                "SELECT id, username, password_hash, role, is_active, session_version, must_change_password FROM users "
                "WHERE username = ? COLLATE NOCASE",
                (username,),
            ).fetchone()
        password_to_check = password if len(password) <= 128 else ""
        password_hash = (
            user["password_hash"] if user is not None else DUMMY_PASSWORD_HASH
        )
        password_matches = check_password_hash(password_hash, password_to_check)
        if user and user["is_active"] and password_matches:
            with get_db() as db:
                db.execute("DELETE FROM login_attempts WHERE username = ?", (username,))
                record_audit_event(
                    db, "login_success", "user", user["id"], actor_id=user["id"]
                )
            selected_locale = g.locale
            session.clear()
            session["locale"] = selected_locale
            session.permanent = True
            session["user_id"] = user["id"]
            session["session_version"] = user["session_version"]
            flash(tr("با موفقیت وارد شدی."), "success")
            return redirect(url_for("dashboard"))

        if valid_username(username):
            with get_db() as db:
                row = db.execute(
                    "SELECT attempts, window_started_at FROM login_attempts WHERE username = ?",
                    (username,),
                ).fetchone()
                if row and now - row["window_started_at"] < 900:
                    count = row["attempts"] + 1
                    started = row["window_started_at"]
                else:
                    count = 1
                    started = now
                db.execute(
                    "INSERT INTO login_attempts (username, attempts, window_started_at) "
                    "VALUES (?, ?, ?) ON CONFLICT(username) DO UPDATE SET "
                    "attempts = excluded.attempts, window_started_at = excluded.window_started_at",
                    (username, count, started),
                )
                record_audit_event(db, "login_failure")
        flash(tr("نام کاربری یا گذرواژه نادرست است؛ در صورت تکرار تلاش ناموفق، ورود برای مدتی محدود می‌شود."), "error")
    return render_template("login.html")


@app.route("/logout", methods=["POST"])
def logout():
    with get_db() as db:
        record_audit_event(db, "logout", "user", session.get("user_id"))
    selected_locale = g.locale
    session.clear()
    session["locale"] = selected_locale
    flash(tr("از حساب خارج شدی."), "success")
    return redirect(url_for("login"))


@app.route("/account/password", methods=["GET", "POST"])
def account_password():
    if request.method == "POST":
        current_password = request.form.get("current_password") or ""
        new_password = request.form.get("new_password") or ""
        confirm_password = request.form.get("confirm_password") or ""
        if not check_password_hash(g.user["password_hash"], current_password):
            flash(tr("گذرواژهٔ فعلی درست نیست."), "error")
        elif not valid_password(new_password):
            flash(tr("گذرواژهٔ جدید باید بین ۱۲ تا ۱۲۸ نویسه باشد."), "error")
        elif new_password != confirm_password:
            flash(tr("تکرار گذرواژه با گذرواژهٔ جدید یکسان نیست."), "error")
        else:
            with get_db() as db:
                db.execute(
                    "UPDATE users SET password_hash = ?, session_version = session_version + 1, "
                    "must_change_password = 0 WHERE id = ?",
                    (generate_password_hash(new_password), g.user["id"]),
                )
                record_audit_event(db, "password_changed", "user", g.user["id"])
            selected_locale = g.locale
            session.clear()
            session["locale"] = selected_locale
            flash(tr("گذرواژه تغییر کرد؛ دوباره وارد شو."), "success")
            return redirect(url_for("login"))
    return render_template("account_password.html")


@app.route("/users", methods=["GET", "POST"])
def users():
    if request.method == "POST":
        username = (request.form.get("username") or "").strip().lower()
        password = request.form.get("password") or ""
        role = request.form.get("role") or ""
        if not valid_username(username):
            flash(tr("نام کاربری باید ۳ تا ۳۲ نویسه و فقط شامل حروف انگلیسی، عدد، نقطه، خط تیره یا زیرخط باشد."), "error")
        elif not valid_password(password):
            flash(tr("گذرواژه باید بین ۱۲ تا ۱۲۸ نویسه باشد."), "error")
        elif role not in {"admin", "technician", "viewer"}:
            flash(tr("نقش انتخاب‌شده معتبر نیست."), "error")
        else:
            try:
                with get_db() as db:
                    cursor = db.execute(
                        "INSERT INTO users (username, password_hash, role, is_active, created_at, "
                        "session_version, must_change_password) VALUES (?, ?, ?, 1, ?, 0, 1)",
                        (
                            username,
                            generate_password_hash(password),
                            role,
                            datetime.now(timezone.utc).isoformat(timespec="seconds"),
                        ),
                    )
                    record_audit_event(db, "user_created", "user", cursor.lastrowid)
                flash(tr("حساب کاربری ایجاد شد."), "success")
                return redirect(url_for("users"))
            except sqlite3.IntegrityError:
                flash(tr("این نام کاربری قبلاً ثبت شده است."), "error")
    rows = get_db().execute(
        "SELECT id, username, role, is_active, must_change_password, created_at FROM users ORDER BY id"
    ).fetchall()
    return render_template("users.html", users=rows)


@app.route("/audit")
def audit_log():
    rows = get_db().execute(
        """SELECT a.id, a.event_type, a.entity_type, a.entity_id, a.created_at,
                  u.username AS actor
           FROM audit_events a LEFT JOIN users u ON u.id = a.actor_user_id
           ORDER BY a.id DESC LIMIT 100"""
    ).fetchall()
    return render_template("audit_log.html", events=rows)


@app.route("/users/<int:user_id>/reset-password", methods=["POST"])
def reset_user_password(user_id):
    temporary_password = request.form.get("temporary_password") or ""
    if not valid_password(temporary_password):
        flash(tr("گذرواژهٔ موقت باید بین ۱۲ تا ۱۲۸ نویسه باشد."), "error")
        return redirect(url_for("users"))
    with get_db() as db:
        target = db.execute(
            "SELECT id FROM users WHERE id = ?", (user_id,)
        ).fetchone()
        if target is None:
            abort(404)
        db.execute(
            "UPDATE users SET password_hash = ?, session_version = session_version + 1, "
            "must_change_password = 1 WHERE id = ?",
            (generate_password_hash(temporary_password), user_id),
        )
        record_audit_event(db, "password_reset_by_admin", "user", user_id)
    flash(tr("گذرواژهٔ موقت تنظیم شد؛ کاربر در ورود بعدی باید آن را تغییر دهد."), "success")
    return redirect(url_for("users"))


@app.route("/users/<int:user_id>/update", methods=["POST"])
def update_user(user_id):
    role = request.form.get("role") or ""
    is_active_value = request.form.get("is_active") or ""
    if role not in {"admin", "technician", "viewer"} or is_active_value not in {"0", "1"}:
        abort(400, description=tr("نقش یا وضعیت حساب معتبر نیست."))
    is_active = int(is_active_value)
    with get_db() as db:
        target = db.execute(
            "SELECT id, role, is_active FROM users WHERE id = ?", (user_id,)
        ).fetchone()
        if target is None:
            abort(404)
        if user_id == g.user["id"] and (role != "admin" or not is_active):
            flash(tr("برای جلوگیری از قفل‌شدن سامانه، نمی‌توانی نقش یا وضعیت حساب مدیر خودت را تغییر بدهی."), "error")
            return redirect(url_for("users"))
        if target["role"] == "admin" and target["is_active"] and (
            role != "admin" or not is_active
        ):
            other_admins = db.execute(
                "SELECT COUNT(*) FROM users WHERE role = 'admin' AND is_active = 1 AND id != ?",
                (user_id,),
            ).fetchone()[0]
            if other_admins == 0:
                flash(tr("حداقل یک حساب مدیر فعال باید باقی بماند."), "error")
                return redirect(url_for("users"))
        db.execute(
            "UPDATE users SET role = ?, is_active = ? WHERE id = ?",
            (role, is_active, user_id),
        )
        record_audit_event(db, "user_updated", "user", user_id)
    flash(tr("نقش و وضعیت حساب به‌روزرسانی شد."), "success")
    return redirect(url_for("users"))


@app.before_request
def start_request_context():
    g.request_id = secrets.token_hex(8)
    g.request_started_at = time.perf_counter()


@app.before_request
def enforce_local_only_access():
    """Reject non-loopback clients and untrusted Host headers.

    Authentication does not make network exposure safe; this guard remains
    an independent boundary for the local-only application.
    """
    remote_addr = request.remote_addr or ""
    try:
        if not ipaddress.ip_address(remote_addr).is_loopback:
            abort(403, description=tr("دسترسی شبکه‌ای غیرفعال است؛ برنامه فقط محلی است."))
    except ValueError:
        abort(403, description=tr("مبدأ درخواست معتبر نیست."))

    hostname = (urlparse("//" + request.host).hostname or "").lower()
    if hostname not in {"localhost", "127.0.0.1", "::1"}:
        abort(400, description=tr("نام میزبان درخواست مجاز نیست."))


@app.before_request
def require_authenticated_user():
    if request.endpoint in {"login", "health", "static", "set_language"}:
        return
    user_id = session.get("user_id")
    if not user_id:
        return redirect(url_for("login"))
    user = get_db().execute(
        "SELECT id, username, password_hash, role, is_active, session_version, must_change_password "
        "FROM users WHERE id = ?",
        (user_id,),
    ).fetchone()
    if user is None or not user["is_active"]:
        selected_locale = g.locale
        session.clear()
        session["locale"] = selected_locale
        return redirect(url_for("login"))
    if session.get("session_version") != user["session_version"]:
        selected_locale = g.locale
        session.clear()
        session["locale"] = selected_locale
        return redirect(url_for("login"))
    g.user = user
    if user["must_change_password"] and request.endpoint not in {"account_password", "logout"}:
        return redirect(url_for("account_password"))
    if request.endpoint in {"users", "update_user", "reset_user_password", "audit_log"} and user["role"] != "admin":
        abort(403, description=tr("مدیریت حساب‌ها فقط برای مدیر سامانه مجاز است."))
    if (
        request.method == "POST"
        and request.endpoint in {"patients", "samples", "results"}
        and user["role"] not in {"admin", "technician"}
    ):
        abort(403, description=tr("نقش شما اجازهٔ ثبت یا تغییر اطلاعات را ندارد."))


@app.before_request
def protect_post_requests():
    if request.method == "POST":
        submitted_token = request.form.get("_csrf_token", "")
        expected_token = session.get("_csrf_token", "")
        if not expected_token or not submitted_token or not hmac.compare_digest(
            expected_token, submitted_token
        ):
            abort(400, description=tr("درخواست نامعتبر است؛ صفحه را تازه‌سازی و دوباره تلاش کن."))


@app.after_request
def add_security_headers(response):
    response.headers.setdefault("X-Content-Type-Options", "nosniff")
    response.headers.setdefault(
        "Content-Security-Policy",
        "default-src 'self'; base-uri 'self'; form-action 'self'; "
        "frame-ancestors 'none'; object-src 'none'; script-src 'self'; "
        "style-src 'self'; img-src 'self' data:; font-src 'self'; "
        "connect-src 'self'",
    )
    response.headers.setdefault("X-Frame-Options", "DENY")
    response.headers.setdefault("Referrer-Policy", "no-referrer")
    response.headers.setdefault("Permissions-Policy", "camera=(), microphone=(), geolocation=()")
    response.headers.setdefault("Cross-Origin-Opener-Policy", "same-origin")
    response.headers.setdefault("Cross-Origin-Resource-Policy", "same-origin")
    response.headers.setdefault("X-Permitted-Cross-Domain-Policies", "none")
    response.headers.setdefault("Cache-Control", "no-store")
    request_id = getattr(g, "request_id", None)
    if request_id:
        response.headers["X-Request-ID"] = request_id
        duration_ms = round(
            (time.perf_counter() - g.request_started_at) * 1000, 2
        )
        app.logger.info(
            "http_request",
            extra={
                "request_id": request_id,
                "method": request.method,
                "endpoint": request.endpoint or "unknown",
                "status_code": response.status_code,
                "duration_ms": duration_ms,
            },
        )
    if app.config["SESSION_COOKIE_SECURE"]:
        response.headers.setdefault("Strict-Transport-Security", "max-age=31536000")
    return response


def get_db():
    if "db" not in g:
        db = sqlite3.connect(DATABASE, timeout=10)
        db.row_factory = sqlite3.Row
        db.execute("PRAGMA foreign_keys = ON")
        db.execute("PRAGMA busy_timeout = 10000")
        g.db = db
    return g.db


@app.teardown_appcontext
def close_db(error=None):
    db = g.pop("db", None)
    if db is not None:
        db.close()


@app.route("/assistant", methods=["GET", "POST"])
def assistant():
    question = ""
    answer = ""
    agent_error = False
    if request.method == "POST":
        question = request.form.get("question", "").strip()
        try:
            answer = answer_question(get_db(), question, language=g.locale)
        except AgentUnavailable as error:
            app.logger.warning("Local assistant unavailable")
            answer = tr("مدل محلی در دسترس نیست. Ollama را اجرا و مدل تنظیم‌شده را دانلود کن؛ راه‌اندازی در README توضیح داده شده است.")
            agent_error = True
    return render_template(
        "assistant.html", question=question, answer=answer, agent_error=agent_error
    )


def initialize_database():
    with app.app_context():
        _initialize_database_schema()


def _initialize_database_schema():
    migrations = [
        (
            1,
            """
            CREATE TABLE IF NOT EXISTS patients (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                patient_code TEXT NOT NULL UNIQUE,
                full_name TEXT NOT NULL,
                created_at TEXT NOT NULL
            );
            CREATE TABLE IF NOT EXISTS samples (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                sample_code TEXT NOT NULL UNIQUE,
                patient_id INTEGER NOT NULL,
                sample_type TEXT NOT NULL,
                collected_at TEXT NOT NULL,
                status TEXT NOT NULL DEFAULT 'دریافت‌شده',
                FOREIGN KEY(patient_id) REFERENCES patients(id)
            );
            CREATE TABLE IF NOT EXISTS results (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                sample_id INTEGER NOT NULL,
                test_name TEXT NOT NULL,
                value REAL NOT NULL,
                unit TEXT NOT NULL DEFAULT '',
                reference_min REAL,
                reference_max REAL,
                created_at TEXT NOT NULL,
                FOREIGN KEY(sample_id) REFERENCES samples(id)
            );
            """,
        ),
        (
            2,
            """
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                username TEXT NOT NULL UNIQUE COLLATE NOCASE,
                password_hash TEXT NOT NULL,
                role TEXT NOT NULL CHECK(role IN ('admin', 'technician', 'viewer')),
                is_active INTEGER NOT NULL DEFAULT 1 CHECK(is_active IN (0, 1)),
                created_at TEXT NOT NULL
            );
            CREATE TABLE IF NOT EXISTS login_attempts (
                username TEXT PRIMARY KEY COLLATE NOCASE,
                attempts INTEGER NOT NULL,
                window_started_at INTEGER NOT NULL
            );
            """,
        ),
        (
            3,
            """
            CREATE TABLE IF NOT EXISTS audit_events (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                actor_user_id INTEGER,
                event_type TEXT NOT NULL,
                entity_type TEXT,
                entity_id INTEGER,
                created_at TEXT NOT NULL,
                FOREIGN KEY(actor_user_id) REFERENCES users(id) ON DELETE SET NULL
            );
            CREATE INDEX IF NOT EXISTS idx_audit_events_created_at
                ON audit_events(created_at);
            CREATE INDEX IF NOT EXISTS idx_audit_events_actor
                ON audit_events(actor_user_id);
            """,
        ),
        (
            4,
            """
            ALTER TABLE users ADD COLUMN session_version INTEGER NOT NULL DEFAULT 0;
            ALTER TABLE users ADD COLUMN must_change_password INTEGER NOT NULL DEFAULT 0;
            """,
        ),
    ]

    with get_db() as db:
        current_version = db.execute("PRAGMA user_version").fetchone()[0]
        latest_version = migrations[-1][0]
        if current_version > latest_version:
            raise RuntimeError(
                "Database schema is newer than this LabManager version; "
                "refusing to start with an older application build."
            )
        for version, sql in migrations:
            if version <= current_version:
                continue
            try:
                db.executescript(
                    "BEGIN IMMEDIATE;\n"
                    + sql
                    + f"\nPRAGMA user_version = {version};\nCOMMIT;"
                )
            except sqlite3.Error:
                if db.in_transaction:
                    db.rollback()
                raise

        # Fictional starter records make the first launch easier to explore.
        if db.execute("SELECT COUNT(*) FROM patients").fetchone()[0] == 0:
            today = date.today().isoformat()
            db.execute(
                "INSERT INTO patients (patient_code, full_name, created_at) VALUES (?, ?, ?)",
                ("DEMO-001", "نمونهٔ آزمایشی یک", today),
            )
            db.execute(
                "INSERT INTO patients (patient_code, full_name, created_at) VALUES (?, ?, ?)",
                ("DEMO-002", "نمونهٔ آزمایشی دو", today),
            )
            patient_id = db.execute(
                "SELECT id FROM patients WHERE patient_code = ?", ("DEMO-001",)
            ).fetchone()[0]
            db.execute(
                "INSERT INTO samples (sample_code, patient_id, sample_type, collected_at, status) VALUES (?, ?, ?, ?, ?)",
                ("S-1001", patient_id, "خون", today, "تکمیل‌شده"),
            )
            sample_id = db.execute(
                "SELECT id FROM samples WHERE sample_code = ?", ("S-1001",)
            ).fetchone()[0]
            db.execute(
                "INSERT INTO results (sample_id, test_name, value, unit, reference_min, reference_max, created_at) VALUES (?, ?, ?, ?, ?, ?, ?)",
                (sample_id, "هموگلوبین", 13.8, "g/dL", 12.0, 16.0, today),
            )


def result_status(result):
    value, low, high = result["value"], result["reference_min"], result["reference_max"]
    if low is not None and value < low:
        return "پایین‌تر از محدوده"
    if high is not None and value > high:
        return "بالاتر از محدوده"
    if low is None and high is None:
        return "بدون محدوده مرجع"
    return "طبیعی"


@app.route("/")
def dashboard():
    with get_db() as db:
        patients_count = db.execute("SELECT COUNT(*) FROM patients").fetchone()[0]
        samples_count = db.execute("SELECT COUNT(*) FROM samples").fetchone()[0]
        results_count = db.execute("SELECT COUNT(*) FROM results").fetchone()[0]
        recent = db.execute("""
            SELECT r.*, s.sample_code, p.full_name
            FROM results r JOIN samples s ON s.id = r.sample_id
            JOIN patients p ON p.id = s.patient_id
            ORDER BY r.id DESC LIMIT 5
        """).fetchall()
    return render_template("dashboard.html", patient_count=patients_count,
                           sample_count=samples_count, result_count=results_count,
                           recent_results=recent, result_status=result_status)


@app.route("/patients", methods=["GET", "POST"])
def patients():
    if request.method == "POST":
        code = clean_text(request.form.get("patient_code"), 50)
        name = clean_text(request.form.get("full_name"), 120)
        if not code or not name:
            flash(tr("کد مراجع و نام معتبر وارد کن (حداکثر ۵۰ و ۱۲۰ نویسه)."), "error")
        else:
            try:
                with get_db() as db:
                    cursor = db.execute("INSERT INTO patients (patient_code, full_name, created_at) VALUES (?, ?, ?)",
                                        (code, name, date.today().isoformat()))
                    record_audit_event(db, "patient_created", "patient", cursor.lastrowid)
                flash(tr("مراجع با موفقیت ثبت شد."), "success")
                return redirect(url_for("patients"))
            except sqlite3.IntegrityError:
                flash(tr("این کد قبلاً ثبت شده است؛ یک کد دیگر وارد کن."), "error")
    query = request.args.get("q", "").strip()
    if len(query) > 100 or chr(0) in query:
        abort(400, description=tr("عبارت جست‌وجو معتبر نیست."))
    with get_db() as db:
        if query:
            rows = db.execute("SELECT * FROM patients WHERE patient_code LIKE ? OR full_name LIKE ? ORDER BY id DESC",
                              (f"%{query}%", f"%{query}%")).fetchall()
        else:
            rows = db.execute("SELECT * FROM patients ORDER BY id DESC").fetchall()
    return render_template("patients.html", patients=rows, query=query)


@app.route("/samples", methods=["GET", "POST"])
def samples():
    if request.method == "POST":
        code = clean_text(request.form.get("sample_code"), 50)
        patient_id_text = request.form.get("patient_id", "")
        sample_type = clean_text(request.form.get("sample_type"), 80)
        collected = request.form.get("collected_at", "").strip() or date.today().isoformat()
        status = request.form.get("status", "دریافت‌شده").strip()
        try:
            patient_id = parse_positive_int(patient_id_text)
        except ValueError:
            patient_id = None
        if not all([code, patient_id, sample_type]) or not valid_iso_date(collected) or status not in {"دریافت‌شده", "در حال انجام", "تکمیل‌شده"}:
            flash(tr("کد، مراجع، نوع نمونه، تاریخ یا وضعیت واردشده معتبر نیست."), "error")
        else:
            try:
                with get_db() as db:
                    cursor = db.execute("INSERT INTO samples (sample_code, patient_id, sample_type, collected_at, status) VALUES (?, ?, ?, ?, ?)",
                                        (code, patient_id, sample_type, collected, status))
                    record_audit_event(db, "sample_created", "sample", cursor.lastrowid)
                flash(tr("نمونه با موفقیت ثبت شد."), "success")
                return redirect(url_for("samples"))
            except sqlite3.IntegrityError:
                flash(tr("کد نمونه تکراری است یا مراجع انتخاب‌شده معتبر نیست."), "error")
    with get_db() as db:
        people = db.execute("SELECT * FROM patients ORDER BY full_name").fetchall()
        rows = db.execute("""
            SELECT s.*, p.full_name, p.patient_code
            FROM samples s JOIN patients p ON p.id = s.patient_id ORDER BY s.id DESC
        """).fetchall()
    return render_template("samples.html", samples=rows, patients=people)


@app.route("/results", methods=["GET", "POST"])
def results():
    if request.method == "POST":
        sample_id_text = request.form.get("sample_id", "")
        test_name = clean_text(request.form.get("test_name"), 120)
        unit = request.form.get("unit", "").strip()
        if len(unit) > 30 or chr(0) in unit:
            unit = None
        try:
            sample_id = parse_positive_int(sample_id_text)
            value = parse_finite_float(request.form.get("value", ""))
            low = parse_optional_finite_float(request.form.get("reference_min", ""))
            high = parse_optional_finite_float(request.form.get("reference_max", ""))
            if not test_name or unit is None:
                raise ValueError("required")
            if not valid_reference_range(low, high):
                raise ValueError("range")
            with get_db() as db:
                cursor = db.execute("INSERT INTO results (sample_id, test_name, value, unit, reference_min, reference_max, created_at) VALUES (?, ?, ?, ?, ?, ?, ?)",
                                    (sample_id, test_name, value, unit, low, high, date.today().isoformat()))
                db.execute("UPDATE samples SET status = ? WHERE id = ?", ("تکمیل‌شده", sample_id))
                record_audit_event(db, "result_created", "result", cursor.lastrowid)
            flash(tr("نتیجه با موفقیت ثبت شد."), "success")
            return redirect(url_for("results"))
        except ValueError as error:
            if str(error) == "range":
                flash(tr("حد پایین محدودهٔ مرجع نباید از حد بالاتر بیشتر باشد."), "error")
            else:
                flash(tr("اطلاعات نتیجه را بررسی کن و مقدار عددی معتبر وارد کن."), "error")
        except sqlite3.IntegrityError:
            flash(tr("نمونهٔ انتخاب‌شده معتبر نیست."), "error")
    with get_db() as db:
        sample_list = db.execute("""
            SELECT s.id, s.sample_code, p.full_name
            FROM samples s JOIN patients p ON p.id = s.patient_id ORDER BY s.id DESC
        """).fetchall()
        rows = db.execute("""
            SELECT r.*, s.sample_code, p.full_name
            FROM results r JOIN samples s ON s.id = r.sample_id
            JOIN patients p ON p.id = s.patient_id ORDER BY r.id DESC
        """).fetchall()
    return render_template("results.html", results=rows, samples=sample_list,
                           result_status=result_status)


@app.errorhandler(400)
def bad_request(error):
    message = getattr(error, "description", None) or tr("درخواست قابل پردازش نیست.")
    return render_template("error.html", error_title=tr("درخواست قابل پردازش نیست."), error_message=message), 400


@app.errorhandler(403)
def forbidden(error):
    message = getattr(error, "description", None) or tr("دسترسی مجاز نیست.")
    return render_template("error.html", error_title=tr("دسترسی مجاز نیست."), error_message=message), 403


@app.errorhandler(404)
def not_found(error):
    message = tr("درخواست پیدا نشد.")
    return render_template("error.html", error_title=tr("درخواست پیدا نشد."), error_message=message), 404


@app.errorhandler(500)
def internal_server_error(error):
    request_id = getattr(g, "request_id", "unknown")
    original = getattr(error, "original_exception", None) or error
    app.logger.error(
        "unhandled_application_error",
        extra={
            "request_id": request_id,
            "method": request.method,
            "endpoint": request.endpoint or "unknown",
            "exception_type": type(original).__name__,
        },
    )
    return render_template("500.html", request_id=request_id), 500


@app.route("/health")
def health():
    return {"status": "ok"}


if __name__ == "__main__":
    try:
        with instance_lock():
            initialize_database()
            app.run(host="127.0.0.1", port=5000, debug=False)
    except RuntimeError as error:
        raise SystemExit(str(error))
else:
    initialize_database()
