import importlib.util
from contextlib import closing
import json
import os
import sqlite3
import sys
import tempfile
import unittest
from unittest.mock import patch

from werkzeug.security import generate_password_hash
from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parents[1]


class LabManagerTests(unittest.TestCase):
    def setUp(self):
        self.original_cwd = Path.cwd()
        self.original_instance_dir = os.environ.get("LABMANAGER_INSTANCE_DIR")
        self.temporary_directory = tempfile.TemporaryDirectory(
            prefix=".labmanager-test-", dir=PROJECT_ROOT
        )
        self.app_directory = Path(self.temporary_directory.name)
        os.chdir(self.app_directory)
        os.environ["LABMANAGER_INSTANCE_DIR"] = str(self.app_directory / "instance")

        self.module_name = f"labmanager_test_app_{id(self)}"
        spec = importlib.util.spec_from_file_location(
            self.module_name, PROJECT_ROOT / "app.py"
        )
        self.app_module = importlib.util.module_from_spec(spec)
        sys.modules[self.module_name] = self.app_module
        try:
            spec.loader.exec_module(self.app_module)
        finally:
            if self.original_instance_dir is None:
                os.environ.pop("LABMANAGER_INSTANCE_DIR", None)
            else:
                os.environ["LABMANAGER_INSTANCE_DIR"] = self.original_instance_dir
        self.app_module.app.config["TESTING"] = True
        with self.app_module.app.app_context():
            db = self.app_module.get_db()
            db.execute(
                "INSERT INTO users (username, password_hash, role, is_active, created_at) "
                "VALUES (?, ?, 'admin', 1, '2026-12-13T00:00:00+00:00')",
                ("admin", generate_password_hash("Strong-Test-Password-123")),
            )
            db.commit()
        self.client = self.app_module.app.test_client()
        self.login(self.client, "admin", "Strong-Test-Password-123")

    def login(self, client, username, password):
        import re
        page = client.get("/login")
        self.assertEqual(page.status_code, 200)
        match = re.search(rb'name="_csrf_token" value="([^"]+)"', page.data)
        self.assertIsNotNone(match, "CSRF token was not rendered on login")
        return client.post(
            "/login",
            data={
                "username": username,
                "password": password,
                "_csrf_token": match.group(1).decode("utf-8"),
            },
        )

    def post_with_csrf(self, route, data, csrf_route=None):
        import re
        page = self.client.get(csrf_route or route)
        self.assertEqual(page.status_code, 200)
        match = re.search(rb'name="_csrf_token" value="([^"]+)"', page.data)
        self.assertIsNotNone(match, "CSRF token was not rendered")
        payload = dict(data)
        payload["_csrf_token"] = match.group(1).decode("utf-8")
        return self.client.post(route, data=payload)

    def tearDown(self):
        self.client = None
        log_path = str(self.app_module.INSTANCE_DIR / "labmanager.log")
        for handler in list(self.app_module.app.logger.handlers):
            if getattr(handler, "baseFilename", None) == log_path:
                handler.close()
                self.app_module.app.logger.removeHandler(handler)
        os.chdir(self.original_cwd)
        sys.modules.pop(self.module_name, None)
        self.temporary_directory.cleanup()

    def query(self, statement, parameters=()):
        connection = sqlite3.connect(self.app_module.DATABASE)
        try:
            return connection.execute(statement, parameters).fetchall()
        finally:
            connection.close()

    def test_pages_and_health_check(self):
        for route in ("/", "/patients", "/samples", "/results", "/health", "/audit"):
            with self.subTest(route=route):
                self.assertEqual(self.client.get(route).status_code, 200)
        self.assertEqual(self.client.get("/health").get_json(), {"status": "ok"})
        self.assertEqual(self.client.get("/").headers["X-Frame-Options"], "DENY")
        self.assertEqual(self.client.get("/").headers["X-Content-Type-Options"], "nosniff")
        csp = self.client.get("/").headers["Content-Security-Policy"]
        self.assertIn("default-src 'self'", csp)
        self.assertIn("object-src 'none'", csp)
        self.assertIn("frame-ancestors 'none'", csp)
        self.assertIn("script-src 'self'", csp)
        self.assertEqual(
            len(self.client.get("/").headers.getlist("Content-Security-Policy")),
            1,
        )
        self.assertTrue(self.app_module.app.config["SESSION_COOKIE_HTTPONLY"])
        self.assertEqual(self.app_module.app.config["SESSION_COOKIE_SAMESITE"], "Lax")


    def test_request_logs_are_structured_and_exclude_form_values(self):
        marker = "LOG_PRIVATE_MARKER_91827"
        response = self.post_with_csrf(
            "/patients",
            data={"patient_code": "LOG-001", "full_name": marker},
        )
        self.assertEqual(response.status_code, 302)
        request_id = response.headers.get("X-Request-ID")
        self.assertIsNotNone(request_id)
        self.assertEqual(len(request_id), 16)

        log_path = self.app_module.INSTANCE_DIR / "labmanager.log"
        self.assertTrue(log_path.is_file())
        raw_logs = log_path.read_text(encoding="utf-8")
        self.assertNotIn(marker, raw_logs)
        entries = [json.loads(line) for line in raw_logs.splitlines() if line.strip()]
        self.assertTrue(
            any(
                entry.get("endpoint") == "patients"
                and entry.get("status_code") == 302
                and entry.get("request_id") == request_id
                for entry in entries
            )
        )

    def test_database_migrations_are_versioned_and_audit_table_exists(self):
        with self.app_module.app.app_context():
            db = self.app_module.get_db()
            self.assertEqual(db.execute("PRAGMA user_version").fetchone()[0], 4)
            columns = {
                row["name"]
                for row in db.execute("PRAGMA table_info(audit_events)").fetchall()
            }
            self.assertEqual(
                columns,
                {"id", "actor_user_id", "event_type", "entity_type", "entity_id", "created_at"},
            )

    def test_legacy_schema_is_upgraded_without_losing_existing_rows(self):
        before_patients = self.query("SELECT COUNT(*) FROM patients")[0][0]
        before_users = self.query("SELECT COUNT(*) FROM users")[0][0]
        legacy_path = self.app_directory / "legacy-v3.sqlite3"
        with closing(sqlite3.connect(self.app_module.DATABASE)) as source, source:
            with closing(sqlite3.connect(legacy_path)) as destination, destination:
                source.backup(destination)
        with closing(sqlite3.connect(legacy_path)) as legacy, legacy:
            legacy.execute("ALTER TABLE users DROP COLUMN session_version")
            legacy.execute("ALTER TABLE users DROP COLUMN must_change_password")
            legacy.execute("PRAGMA user_version = 3")
        original_database = self.app_module.DATABASE
        self.app_module.DATABASE = legacy_path
        try:
            self.app_module.initialize_database()
        finally:
            self.app_module.DATABASE = original_database
        with closing(sqlite3.connect(legacy_path)) as upgraded, upgraded:
            self.assertEqual(upgraded.execute("PRAGMA user_version").fetchone()[0], 4)
            columns = {
                row[1] for row in upgraded.execute("PRAGMA table_info(users)").fetchall()
            }
            self.assertTrue({"session_version", "must_change_password"}.issubset(columns))
            self.assertEqual(upgraded.execute("SELECT COUNT(*) FROM patients").fetchone()[0], before_patients)
            self.assertEqual(upgraded.execute("SELECT COUNT(*) FROM users").fetchone()[0], before_users)

    def test_audit_log_records_patient_creation_without_patient_details(self):
        response = self.post_with_csrf(
            "/patients",
            data={"patient_code": "AUDIT-001", "full_name": "Private Test Person"},
        )
        self.assertEqual(response.status_code, 302)
        event = self.query(
            "SELECT actor_user_id, event_type, entity_type, entity_id "
            "FROM audit_events WHERE event_type = ? ORDER BY id DESC LIMIT 1",
            ("patient_created",),
        )[0]
        self.assertEqual(event[0], 1)
        self.assertEqual(event[1], "patient_created")
        self.assertEqual(event[2], "patient")
        self.assertIsNotNone(event[3])
        self.assertEqual(self.client.get("/audit").status_code, 200)
        schema = self.query("SELECT sql FROM sqlite_master WHERE name = ?", ("audit_events",))[0][0]
        self.assertNotIn("full_name", schema)
        self.assertNotIn("patient_code", schema)

    def test_audit_log_covers_authentication_and_account_lifecycle(self):
        # The test fixture signs in the administrator, which records login_success.
        self.assertGreaterEqual(
            self.query(
                "SELECT COUNT(*) FROM audit_events WHERE event_type = ?",
                ("login_success",),
            )[0][0],
            1,
        )

        self.post_with_csrf(
            "/users",
            data={
                "username": "audituser",
                "password": "Audit-Temporary-Password-123",
                "role": "technician",
            },
        )
        user_id = self.query(
            "SELECT id FROM users WHERE username = ?", ("audituser",)
        )[0][0]

        self.post_with_csrf(
            f"/users/{user_id}/reset-password",
            data={"temporary_password": "Audit-Reset-Password-123"},
            csrf_route="/users",
        )
        self.post_with_csrf(
            f"/users/{user_id}/update",
            data={"role": "viewer", "is_active": "0"},
            csrf_route="/users",
        )
        self.post_with_csrf("/logout", {}, csrf_route="/users")

        anonymous = self.app_module.app.test_client()
        self.login(anonymous, "unknown-audit-user", "Wrong-Password-123")

        event_types = {
            row[0]
            for row in self.query("SELECT DISTINCT event_type FROM audit_events")
        }
        self.assertTrue(
            {
                "login_success",
                "login_failure",
                "logout",
                "user_created",
                "password_reset_by_admin",
                "user_updated",
            }.issubset(event_types)
        )
        failed_login_actor = self.query(
            "SELECT actor_user_id FROM audit_events "
            "WHERE event_type = 'login_failure' ORDER BY id DESC LIMIT 1"
        )[0][0]
        self.assertIsNone(failed_login_actor)

    def test_unauthenticated_users_are_redirected_to_login(self):
        anonymous = self.app_module.app.test_client()
        response = anonymous.get("/patients")
        self.assertEqual(response.status_code, 302)
        self.assertIn("/login", response.headers["Location"])
        self.assertEqual(anonymous.get("/health").status_code, 200)

    def test_invalid_login_does_not_create_authenticated_session(self):
        anonymous = self.app_module.app.test_client()
        response = self.login(anonymous, "admin", "incorrect-password")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(anonymous.get("/patients").status_code, 302)

    def test_login_is_rate_limited_after_five_failed_attempts(self):
        anonymous = self.app_module.app.test_client()
        for _ in range(5):
            response = self.login(anonymous, "admin", "incorrect-password")
            self.assertEqual(response.status_code, 200)
        blocked = self.login(anonymous, "admin", "Strong-Test-Password-123")
        self.assertEqual(blocked.status_code, 200)
        self.assertEqual(anonymous.get("/patients").status_code, 302)
        attempts = self.query(
            "SELECT attempts FROM login_attempts WHERE username = ?", ("admin",)
        )[0][0]
        self.assertGreaterEqual(attempts, 5)

    def test_expired_login_attempts_are_pruned_without_removing_active_windows(self):
        now = int(self.app_module.time.time())
        with closing(sqlite3.connect(self.app_module.DATABASE)) as db, db:
            db.executemany(
                "INSERT INTO login_attempts (username, attempts, window_started_at) "
                "VALUES (?, ?, ?)",
                [
                    ("expired-user", 5, now - 901),
                    ("active-user", 3, now - 120),
                ],
            )

        anonymous = self.app_module.app.test_client()
        response = self.login(anonymous, "fresh-user", "incorrect-password")
        self.assertEqual(response.status_code, 200)

        self.assertEqual(
            self.query(
                "SELECT COUNT(*) FROM login_attempts WHERE username = ?",
                ("expired-user",),
            )[0][0],
            0,
        )
        self.assertEqual(
            self.query(
                "SELECT attempts FROM login_attempts WHERE username = ?",
                ("active-user",),
            )[0][0],
            3,
        )
        self.assertEqual(
            self.query(
                "SELECT attempts FROM login_attempts WHERE username = ?",
                ("fresh-user",),
            )[0][0],
            1,
        )

    def test_unknown_and_locked_accounts_use_dummy_password_hash_verification(self):
        client = self.app_module.app.test_client()
        with patch.object(
            self.app_module,
            "check_password_hash",
            wraps=self.app_module.check_password_hash,
        ) as verifier:
            response = self.login(client, "missing-user", "bad-password")
            self.assertEqual(response.status_code, 200)
            verifier.assert_called_once_with(
                self.app_module.DUMMY_PASSWORD_HASH, "bad-password"
            )

        now = int(self.app_module.time.time())
        with closing(sqlite3.connect(self.app_module.DATABASE)) as db, db:
            db.execute(
                "INSERT INTO login_attempts (username, attempts, window_started_at) "
                "VALUES (?, ?, ?)",
                ("locked-user", 5, now - 60),
            )

        locked_client = self.app_module.app.test_client()
        with patch.object(
            self.app_module,
            "check_password_hash",
            wraps=self.app_module.check_password_hash,
        ) as verifier:
            response = self.login(locked_client, "locked-user", "bad-password")
            self.assertEqual(response.status_code, 200)
            verifier.assert_called_once_with(
                self.app_module.DUMMY_PASSWORD_HASH, "bad-password"
            )

    def test_viewer_has_read_only_access(self):
        with self.app_module.app.app_context():
            db = self.app_module.get_db()
            db.execute(
                "INSERT INTO users (username, password_hash, role, is_active, created_at) "
                "VALUES (?, ?, 'viewer', 1, '2026-12-13T00:00:00+00:00')",
                ("viewer", generate_password_hash("Viewer-Test-Password-123")),
            )
            db.commit()
        viewer = self.app_module.app.test_client()
        self.assertEqual(
            self.login(viewer, "viewer", "Viewer-Test-Password-123").status_code,
            302,
        )
        self.assertEqual(viewer.get("/patients").status_code, 200)
        self.assertEqual(viewer.get("/users").status_code, 403)
        self.assertEqual(viewer.get("/audit").status_code, 403)
        import re
        page = viewer.get("/patients")
        token = re.search(rb'name="_csrf_token" value="([^"]+)"', page.data).group(1).decode()
        blocked = viewer.post(
            "/patients",
            data={"patient_code": "VIEWER-001", "full_name": "Viewer", "_csrf_token": token},
        )
        self.assertEqual(blocked.status_code, 403)
        self.assertEqual(
            self.query("SELECT COUNT(*) FROM patients WHERE patient_code = ?", ("VIEWER-001",))[0][0],
            0,
        )

    def test_admin_can_create_a_role_scoped_user(self):
        response = self.post_with_csrf(
            "/users",
            data={
                "username": "newtech",
                "password": "New-Strong-Password-123",
                "role": "technician",
            },
        )
        self.assertEqual(response.status_code, 302)
        row = self.query(
            "SELECT role, is_active, must_change_password FROM users WHERE username = ?", ("newtech",)
        )[0]
        self.assertEqual(row, ("technician", 1, 1))

    def test_last_active_administrator_cannot_be_demoted_or_disabled(self):
        response = self.post_with_csrf(
            "/users/1/update",
            data={"role": "viewer", "is_active": "0"},
            csrf_route="/users",
        )
        self.assertEqual(response.status_code, 302)
        row = self.query(
            "SELECT role, is_active FROM users WHERE username = ?", ("admin",)
        )[0]
        self.assertEqual(row, ("admin", 1))

    def test_administrator_can_disable_another_account(self):
        with self.app_module.app.app_context():
            db = self.app_module.get_db()
            db.execute(
                "INSERT INTO users (username, password_hash, role, is_active, created_at) "
                "VALUES (?, ?, 'viewer', 1, '2026-12-13T00:00:00+00:00')",
                ("tempviewer", generate_password_hash("Viewer-Temporary-Password-123")),
            )
            db.commit()
        user_id = self.query(
            "SELECT id FROM users WHERE username = ?", ("tempviewer",)
        )[0][0]
        response = self.post_with_csrf(
            f"/users/{user_id}/update",
            data={"role": "viewer", "is_active": "0"},
            csrf_route="/users",
        )
        self.assertEqual(response.status_code, 302)
        self.assertEqual(
            self.query("SELECT is_active FROM users WHERE id = ?", (user_id,))[0][0],
            0,
        )

    def test_temporary_password_forces_change_before_app_access(self):
        self.post_with_csrf(
            "/users",
            data={
                "username": "tempuser",
                "password": "Temporary-Password-123",
                "role": "viewer",
            },
        )
        user = self.app_module.app.test_client()
        self.assertEqual(
            self.login(user, "tempuser", "Temporary-Password-123").status_code,
            302,
        )
        response = user.get("/patients")
        self.assertEqual(response.status_code, 302)
        self.assertIn("/account/password", response.headers["Location"])
        self.assertEqual(user.get("/account/password").status_code, 200)

    def test_admin_password_reset_revokes_existing_sessions(self):
        self.post_with_csrf(
            "/users",
            data={
                "username": "resetuser",
                "password": "Initial-Password-123",
                "role": "technician",
            },
        )
        user = self.app_module.app.test_client()
        self.login(user, "resetuser", "Initial-Password-123")
        response = self.post_with_csrf(
            "/users/2/reset-password",
            data={"temporary_password": "Reset-Temporary-Password-123"},
            csrf_route="/users",
        )
        self.assertEqual(response.status_code, 302)
        self.assertEqual(user.get("/patients").status_code, 302)
        self.assertIn("/login", user.get("/patients").headers["Location"])
        self.assertEqual(
            self.login(user, "resetuser", "Reset-Temporary-Password-123").status_code,
            302,
        )
        self.assertIn("/account/password", user.get("/patients").headers["Location"])

    def test_idle_session_expires(self):
        from datetime import timedelta
        original_lifetime = self.app_module.app.config["PERMANENT_SESSION_LIFETIME"]
        self.app_module.app.config["PERMANENT_SESSION_LIFETIME"] = timedelta(seconds=-1)
        try:
            response = self.client.get("/patients")
        finally:
            self.app_module.app.config["PERMANENT_SESSION_LIFETIME"] = original_lifetime
        self.assertEqual(response.status_code, 302)
        self.assertIn("/login", response.headers["Location"])

    def test_password_change_requires_current_password_and_reauthenticates(self):
        response = self.post_with_csrf(
            "/account/password",
            data={
                "current_password": "Strong-Test-Password-123",
                "new_password": "Changed-Strong-Password-456",
                "confirm_password": "Changed-Strong-Password-456",
            },
        )
        self.assertEqual(response.status_code, 302)
        self.assertEqual(self.client.get("/patients").status_code, 302)
        self.assertEqual(
            self.login(self.client, "admin", "Changed-Strong-Password-456").status_code,
            302,
        )

    def test_non_loopback_clients_are_rejected(self):
        response = self.client.get("/", environ_base={"REMOTE_ADDR": "192.0.2.10"})
        self.assertEqual(response.status_code, 403)

    def test_untrusted_host_header_is_rejected(self):
        response = self.client.get("/", headers={"Host": "attacker.example"})
        self.assertEqual(response.status_code, 400)

    def test_localhost_host_header_is_accepted(self):
        response = self.client.get("/", headers={"Host": "localhost:5000"})
        self.assertEqual(response.status_code, 200)

    def test_secret_key_is_persisted_outside_source_tree(self):
        key_file = self.app_module.INSTANCE_DIR / "secret_key"
        self.assertTrue(key_file.exists())
        self.assertEqual(self.app_module.app.config["SECRET_KEY"], key_file.read_text(encoding="utf-8"))
        self.assertGreaterEqual(len(self.app_module.app.config["SECRET_KEY"]), 64)

    def test_additional_security_headers_and_no_store(self):
        response = self.client.get("/")
        self.assertEqual(response.headers["Cross-Origin-Opener-Policy"], "same-origin")
        self.assertEqual(response.headers["Cross-Origin-Resource-Policy"], "same-origin")
        self.assertEqual(response.headers["Referrer-Policy"], "no-referrer")
        self.assertEqual(response.headers["Cache-Control"], "no-store")

    def test_oversized_patient_fields_are_rejected(self):
        response = self.post_with_csrf(
            "/patients",
            data={"patient_code": "P" * 51, "full_name": "Test"},
        )
        self.assertEqual(response.status_code, 200)
        self.assertEqual(
            self.query("SELECT COUNT(*) FROM patients WHERE patient_code = ?", ("P" * 51,))[0][0],
            0,
        )

    def test_invalid_sample_date_and_status_are_rejected(self):
        patient_id = self.query(
            "SELECT id FROM patients WHERE patient_code = ?", ("DEMO-001",)
        )[0][0]
        for field, value in (("collected_at", "not-a-date"), ("status", "admin")):
            data = {
                "sample_code": "INVALID-SAMPLE",
                "patient_id": str(patient_id),
                "sample_type": "blood",
                "collected_at": "2026-01-01",
                "status": "دریافت‌شده",
            }
            data[field] = value
            response = self.post_with_csrf("/samples", data=data)
            self.assertEqual(response.status_code, 200)
            self.assertEqual(
                self.query("SELECT COUNT(*) FROM samples WHERE sample_code = ?", ("INVALID-SAMPLE",))[0][0],
                0,
            )

    def test_non_finite_result_values_are_rejected(self):
        sample_id = self.query(
            "SELECT id FROM samples WHERE sample_code = ?", ("S-1001",)
        )[0][0]
        response = self.post_with_csrf(
            "/results",
            data={
                "sample_id": str(sample_id),
                "test_name": "Invalid infinity",
                "value": "inf",
                "unit": "g/dL",
            },
        )
        self.assertEqual(response.status_code, 200)
        self.assertEqual(
            self.query("SELECT COUNT(*) FROM results WHERE test_name = ?", ("Invalid infinity",))[0][0],
            0,
        )

    def test_patient_output_is_html_escaped(self):
        payload = "<script>alert(1)</script>"
        response = self.post_with_csrf(
            "/patients",
            data={"patient_code": "XSS-001", "full_name": payload},
        )
        self.assertEqual(response.status_code, 302)
        page = self.client.get("/patients")
        self.assertIn(b"&lt;script&gt;alert(1)&lt;/script&gt;", page.data)
        self.assertNotIn(payload.encode("utf-8"), page.data)

    def test_patient_search_treats_sql_payload_as_plain_text(self):
        response = self.client.get("/patients", query_string={"q": "' OR 1=1 --"})
        self.assertEqual(response.status_code, 200)
        self.assertNotIn(b"DEMO-002", response.data)

    def test_post_without_csrf_token_is_rejected(self):
        response = self.client.post(
            "/patients",
            data={"patient_code": "NO-CSRF", "full_name": "Blocked"},
        )
        self.assertEqual(response.status_code, 400)
        self.assertEqual(
            self.query("SELECT COUNT(*) FROM patients WHERE patient_code = ?", ("NO-CSRF",))[0][0],
            0,
        )

    def test_patient_creation_and_duplicate_code_validation(self):
        response = self.post_with_csrf(
            "/patients",
            data={"patient_code": "TEST-P-001", "full_name": "Test patient"},
        )
        self.assertEqual(response.status_code, 302)
        self.assertEqual(
            self.query("SELECT COUNT(*) FROM patients WHERE patient_code = ?", ("TEST-P-001",))[0][0],
            1,
        )

        duplicate = self.post_with_csrf(
            "/patients",
            data={"patient_code": "TEST-P-001", "full_name": "Duplicate"},
        )
        self.assertEqual(duplicate.status_code, 200)
        self.assertEqual(
            self.query("SELECT COUNT(*) FROM patients WHERE patient_code = ?", ("TEST-P-001",))[0][0],
            1,
        )

    def test_sample_and_result_creation_completes_sample(self):
        patient_id = self.query(
            "SELECT id FROM patients WHERE patient_code = ?", ("DEMO-001",)
        )[0][0]
        response = self.post_with_csrf(
            "/samples",
            data={
                "sample_code": "TEST-S-001",
                "patient_id": str(patient_id),
                "sample_type": "blood",
            },
        )
        self.assertEqual(response.status_code, 302)
        sample_id = self.query(
            "SELECT id FROM samples WHERE sample_code = ?", ("TEST-S-001",)
        )[0][0]

        response = self.post_with_csrf(
            "/results",
            data={
                "sample_id": str(sample_id),
                "test_name": "Hemoglobin",
                "value": "14",
                "unit": "g/dL",
                "reference_min": "12",
                "reference_max": "16",
            },
        )
        self.assertEqual(response.status_code, 302)
        self.assertEqual(
            self.query("SELECT COUNT(*) FROM results WHERE sample_id = ?", (sample_id,))[0][0],
            1,
        )
        self.assertEqual(
            self.query("SELECT status FROM samples WHERE id = ?", (sample_id,))[0][0],
            "تکمیل‌شده",
        )

    def test_invalid_reference_range_is_not_saved(self):
        sample_id = self.query("SELECT id FROM samples WHERE sample_code = ?", ("S-1001",))[0][0]
        response = self.post_with_csrf(
            "/results",
            data={
                "sample_id": str(sample_id),
                "test_name": "Invalid range",
                "value": "14",
                "reference_min": "20",
                "reference_max": "10",
            },
        )
        self.assertEqual(response.status_code, 200)
        self.assertEqual(
            self.query("SELECT COUNT(*) FROM results WHERE test_name = ?", ("Invalid range",))[0][0],
            0,
        )

    def test_result_status_respects_reference_range(self):
        status = self.app_module.result_status
        self.assertEqual(
            status({"value": 11.9, "reference_min": 12.0, "reference_max": 16.0}),
            "پایین‌تر از محدوده",
        )
        self.assertEqual(
            status({"value": 16.1, "reference_min": 12.0, "reference_max": 16.0}),
            "بالاتر از محدوده",
        )
        self.assertEqual(
            status({"value": 14.0, "reference_min": 12.0, "reference_max": 16.0}),
            "طبیعی",
        )



    def test_language_switch_localizes_interface_and_persists_through_auth(self):
        import re

        page = self.client.get("/")
        token = re.search(rb'name="_csrf_token" value="([^"]+)"', page.data).group(1).decode()
        switched = self.client.post(
            "/language/en",
            data={"_csrf_token": token, "return_to": "dashboard"},
        )
        self.assertEqual(switched.status_code, 302)
        english = self.client.get("/")
        self.assertIn(b'<html lang="en" dir="ltr">', english.data)
        self.assertIn(b"Laboratory dashboard", english.data)
        self.assertIn(b"Patients", english.data)
        self.assertIn(b"Within range", english.data)
        self.assertIn(b"Demo Patient One", english.data)
        self.assertIn(b"Hemoglobin", english.data)

        for route in ("/patients", "/samples", "/results", "/assistant", "/account/password", "/users", "/audit"):
            with self.subTest(route=route):
                response = self.client.get(route)
                self.assertEqual(response.status_code, 200)
                self.assertIn(b'<html lang="en" dir="ltr">', response.data)

        token = re.search(rb'name="_csrf_token" value="([^"]+)"', english.data).group(1).decode()
        self.client.post("/logout", data={"_csrf_token": token})
        login_page = self.client.get("/login")
        self.assertIn(b'<html lang="en" dir="ltr">', login_page.data)
        self.login(self.client, "admin", "Strong-Test-Password-123")
        self.assertIn(b"Laboratory dashboard", self.client.get("/").data)

    def test_language_switch_requires_csrf_and_rejects_external_redirect(self):
        response = self.client.post("/language/en", data={"return_to": "//example.com"})
        self.assertEqual(response.status_code, 400)

        import re
        page = self.client.get("/")
        token = re.search(rb'name="_csrf_token" value="([^"]+)"', page.data).group(1).decode()
        response = self.client.post(
            "/language/en",
            data={"_csrf_token": token, "return_to": "//example.com"},
        )
        self.assertEqual(response.status_code, 302)
        self.assertEqual(response.headers["Location"], "/")

        response = self.client.post(
            "/language/en",
            data={"_csrf_token": token, "return_to": "/\\\\example.com"},
        )
        self.assertEqual(response.status_code, 302)
        self.assertEqual(response.headers["Location"], "/")

    def test_invalid_language_is_not_accepted(self):
        import re
        page = self.client.get("/")
        token = re.search(rb'name="_csrf_token" value="([^"]+)"', page.data).group(1).decode()
        response = self.client.post(
            "/language/fr",
            data={"_csrf_token": token, "return_to": "dashboard"},
        )
        self.assertEqual(response.status_code, 404)


    def test_language_switch_is_available_before_sign_in(self):
        import re

        anonymous_client = self.app_module.app.test_client()
        page = anonymous_client.get("/login")
        self.assertIn(b"English", page.data)
        token = re.search(rb'name="_csrf_token" value="([^"]+)"', page.data).group(1).decode()
        response = anonymous_client.post(
            "/language/en",
            data={"_csrf_token": token, "return_to": "login"},
        )
        self.assertEqual(response.status_code, 302)
        self.assertEqual(response.headers["Location"], "/login")
        english_login = anonymous_client.get("/login")
        self.assertIn(b'<html lang="en" dir="ltr">', english_login.data)
        self.assertIn(b"Sign in to LabManager", english_login.data)

if __name__ == "__main__":
    unittest.main()

