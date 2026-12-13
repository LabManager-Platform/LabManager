# LabManager Security Audit Report

[Persian version](SECURITY_AUDIT_FA.md)

**Review date:** 2026-12-13  
**Reviewed baseline commit:** 391a86c4a7bec4b98494802dbf3e12daf93037f8  
**Scope:** Flask application, authentication and authorization, SQLite, local Ollama assistant, runtime configuration, tests, GitHub Actions, branch rules, and repository documentation.

 > This is a repository code/configuration review. It is not an independent third-party audit, penetration test of a deployed host, or compliance certification. The reviewed commit is a historical baseline and is not the current main HEAD. Changes merged after that baseline are outside the scope of this report.

## Executive summary

LabManager is an educational local-only Flask and SQLite application. It implements local authentication, role-based access control, minimal audit events, versioned database migrations, and backup/restore utilities. By default, the application binds to loopback and rejects non-local origins and unapproved Host headers.

**Conclusion:** Baseline security and code-quality controls have been strengthened, but the application is not ready for public/network deployment, real patient data, or clinical decision-making.

## Findings and status

| ID | Severity | Finding | Status at reviewed baseline |
|---|---|---|---|
| LM-001 | High | Missing authentication and authorization | Local authentication, admin/technician/viewer roles, protected management/write routes, and session invalidation after password changes implemented. Account recovery and independent review remain open. |
| LM-002 | Medium | Inconsistent input validation | Shared validators cover text, dates, positive integer identifiers, finite numbers, and reference ranges. Broad property-based testing and fuzzing remain future work. |
| LM-003 | High | Ollama integration can increase attack surface and resource use | Assistant tools and local communication are restricted in code; independent network/service testing has not been performed. |
| LM-004 | Medium | Security headers and cache policy | Baseline headers, restrictive CSP, cross-origin policies, and Cache-Control: no-store implemented. |
| LM-005 | Medium | Mutable GitHub Action tags | Direct Action references in reviewed workflows are pinned to full commit SHAs. |
| LM-006 | High | Missing public-repository license | Closed: MIT license and dependency-license policy are present. |
| LM-007 | Medium | Missing default-branch protection | Closed at review time: active main-protection ruleset targets the default branch. |
| LM-008 | Medium | Incomplete security and supply-chain scanning | Tests, Security, License Compliance, CodeQL, and SBOM workflows are present. Hash-locked Python runtime dependencies are validated on Ubuntu and Windows in CI. CodeQL and SBOM are not yet required ruleset controls. |
| LM-009 | High | Missing audit trail and reliable recovery | Minimal audit events, SQLite backup, integrity/foreign-key validation, pre-restore safety copies, snapshot retention, and automated tests implemented. Actual Windows Task Scheduler and restore operation still require host validation. |
| LM-010 | Medium | No production deployment architecture | Open: application is local-only; WSGI, reverse proxy, and network deployment have not been reviewed. |
| LM-011 | High | Local binding alone may not prevent non-local requests | Loopback and Host allowlist controls implemented; they do not replace authentication or deployment review. |
| LM-012 | Medium | Uncontrolled schema changes | Closed at application level: SQLite migrations use PRAGMA user_version through schema version 4, with upgrade tests. |
| LM-013 | Low | Unnecessary data sent to local model during record search | Closed in reviewed code: the assistant receives record codes and relevant sample references, not full names, creation dates, or internal identifiers. |

## Verified code controls

- Stable session key is loaded from a local file outside the repository or from an environment variable; short keys are rejected.
- Session cookies use HttpOnly and SameSite=Lax; Secure is configurable for HTTPS.
- Session lifetime is 30 minutes and is refreshed by valid requests; a database session version supports invalidation.
- Passwords are stored and checked using Werkzeug password-hashing functions; new passwords require at least 12 characters.
- Login is limited to five attempts per username in a 15-minute window. Expired attempts are cleaned during login; a dummy hash check is performed for unknown or limited usernames to reduce timing differences. There is no independent IP rate limit; this must be revisited if a multi-user architecture is designed.
- Viewer is read-only; account management and audit views are admin-only.
- POST requests require CSRF tokens.
- The application binds to loopback and validates request origin and Host.
- Reviewed SQL statements use parameterized queries; Jinja templates autoescape by default.
- Baseline security headers, CSP, cross-origin policies, and Cache-Control: no-store are applied.
- JSON operational logs rotate at 1 MB and retain three files. Request bodies, query strings, and user identity are not recorded.
- Selected audit events are recorded with minimal metadata; this is not an immutable or centralized audit system.
- Schema migrations from version 1 through 4 run at startup; databases with a newer schema version are rejected.
- Shared validators reject invalid inputs before persistence.
- Local record-search tools do not send full names, record creation dates, or internal identifiers to the model.
- Backups use SQLite's Backup API and are checked for integrity and foreign keys. Restore creates a safety copy first. Database paths and process locks follow LABMANAGER_INSTANCE_DIR.
- Default retention is seven routine snapshots and five pre-restore snapshots. The Windows Task Scheduler script installs a daily task for the logged-in user.

## GitHub controls

At the review baseline, the active main-protection ruleset required pull requests, up-to-date branches, review-thread resolution, and these status checks: test, security, and license-inventory. It also prevented branch deletion and force pushes, with no bypass actor. Required independent approvals were zero because the repository had one maintainer.

CodeQL for Python and GitHub Actions and a CycloneDX 1.6 SBOM workflow were present. The dependency lock workflow validated SHA-256 hashes and installed dependencies with --require-hashes on Ubuntu and Windows. CodeQL results and SBOM generation were successful in the reviewed CI evidence, but Require code scanning results and generate-sbom were not yet mandatory ruleset controls. Require signed commits was deferred until a signing key could be configured and a test commit verified.

## Test evidence

- CI measured branch coverage with thresholds of 75% for app.py and 65% for lab_agent.py.
- requirements-lock.txt contained SHA-256 hashes and was installed using pip install --require-hashes on Ubuntu and Windows.
- Tests, Security/pip-audit, License Compliance, and SBOM workflows used the locked runtime dependencies; license inventory ran in a separate environment.
- The dependency-lock workflow regenerated the lock during pull requests and failed when the committed lock was stale; it did not automatically modify the pull request branch.
- Backup/restore tests used temporary databases and covered integrity, overwrite prevention, retention, recovery, safety copies, and rejection of future schema versions.
- Security workflow included pip-audit, Bandit, and Gitleaks.
- CodeQL ran for Python and GitHub Actions.
- License workflow validated metadata and version-specific reviewed overrides.
- SBOM workflow generated and retained CycloneDX 1.6 artifacts.

## Residual risks and limitations

1. Shared validators and boundary tests exist; property-based testing and broad fuzzing could increase coverage.
2. Login throttling is username-based. There is no independent IP rate limit in the loopback-only design; revisit this for multi-user deployment.
3. Audit events are retained for the lifetime of the local instance without automatic pruning. The SQLite audit table is not tamper-proof; real deployment needs independent retention and tamper-resistant logging.
4. Run Task Scheduler and restore on an actual Windows installation. Store backups in a secure, separate location.
5. Do not add a reverse proxy or multi-user network mode without independent design and review.
6. Use synthetic data only; never enter real patient information.

## Evidence limitations

- This review used repository contents and GitHub Actions results. It did not include external penetration testing, review of a real Windows host, filesystem ACL verification, or independent testing of Ollama.
- Automated backup/restore tests exist, but actual scheduled execution and restore on a real Windows installation were not observed.
- Successful CodeQL execution does not guarantee absence of vulnerabilities.
- The SBOM is limited to its declared component scope and is not a security certification or legal opinion.
- No claim is made of compliance with ISO 27001, ISO 27799, GDPR, HIPAA, or medical-device regulations.

## Security decision

At the reviewed baseline, LabManager is suitable for education, development, and portfolio demonstration with synthetic data and local execution only. It is not approved or ready for real health data, clinical use, public exposure, or multi-user network deployment.
