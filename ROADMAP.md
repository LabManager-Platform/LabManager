# LabManager Roadmap

This roadmap reflects the current `main` branch and distinguishes implemented controls from work that remains.

## Foundation — v0.1.0

- Patient, sample, and result registration
- Initial dashboard and reference-range comparison
- Local Persian assistant powered by Ollama with narrowly scoped, read-only tools
- Persian RTL interface and automated tests

## Current development — v0.2.0-security-foundation

### Implemented application controls

- Bilingual Persian/English interface: Persian remains the default; users can switch to English from the login page and application pages. Layout direction, document language, navigation, validation messages, displayed statuses, and local-assistant instructions follow the selected locale. The underlying database values remain unchanged, and locale selection is preserved across authentication and session transitions.
- Persistent session secret stored locally outside source control, with environment-variable override
- CSRF protection on POST requests
- HttpOnly and SameSite=Lax session cookies; optional Secure flag for HTTPS
- Baseline security headers, request-size limits, and no-store responses
- Local username/password authentication with password hashing and session rotation
- Three roles: administrator, technician, and read-only viewer
- Administrator-only account management, password reset, and self-service password change
- Forced password change for reset/new accounts; session invalidation after password changes/resets
- Login throttling: five failed attempts per username in a 15-minute window; expired attempt rows are pruned and unknown/throttled usernames use dummy-hash verification to reduce timing-based account enumeration
- Role checks on administrative and write operations
- Minimal audit events that avoid recording patient names, codes, result values, or passwords
- Structured JSON request logs with rotation; request bodies, query strings, and user identities are excluded
- Versioned SQLite migrations through schema version 4, with legacy-schema upgrade tests
- Consistent SQLite backups, integrity and foreign-key validation, guarded restore, and automatic pre-restore safety copies
- Retention of seven routine snapshots and five pre-restore safety copies
- Windows Task Scheduler installer/remover for daily backups when the configured user is logged on
- Automated regression tests for authentication, access control, security controls, migrations, and backup/restore
- Shared validators for text, dates, positive integer identifiers, finite numbers, and reference ranges, with boundary tests
- Minimized local-assistant context: patient lookup no longer sends full names, record creation timestamps, or internal database IDs to the model
- Consistent `LABMANAGER_INSTANCE_DIR` handling across the app, backup/restore scripts, and process lock

### Repository and supply-chain controls

- Active `main-protection` ruleset requiring pull requests, up-to-date branches, resolved review threads, signed commits, CodeQL code-scanning results, and the `test`, `security`, `license-inventory`, and `generate-sbom` checks
- Deletion and force-push protection; no bypass actors
- MIT project license, third-party dependency license inventory, exact direct runtime pins, and a generated SHA-256 hash lock for the complete resolved runtime dependency set; hash-enforced installation and application tests pass on Python 3.15 for Ubuntu and Windows
- SHA-pinned GitHub Actions dependencies
- CodeQL analysis for Python and GitHub Actions
- CycloneDX 1.6 SBOM generation
- Successful default-branch runs for Tests, Security, License Compliance, CodeQL, and SBOM have been observed on the current main commit; the dedicated dependency-lock workflow also passed hash-enforced installation and application tests on Ubuntu and Windows

### Documentation governance

- Bilingual documentation policy published in English and Persian.
- Automated pull-request validation requires a Persian/English counterpart for every tracked Markdown file, including GitHub templates under `.github`; it also checks that embedded dashboard screenshots exist and use a filename suffix matching the document language (`-en` or `-fa`). Functional and infrastructure changes must update both changelogs.
- Semantic accuracy and translation parity remain subject to human review.
- A read-only CI workflow captures the actual English LTR and Persian RTL dashboards using a disposable synthetic-data instance and uploads a 14-day artifact. The reviewed images currently committed under `docs/screenshots/` are embedded only in their matching language READMEs; future tracked-image updates must use a reviewed, signed pull request.

### Remaining work in v0.2.0

- Review complementary login-abuse controls. The current limit is per username; a separate IP limit is not in scope for the loopback-only single-device version and should be reconsidered if a multi-user network architecture is designed.
- [x] Define audit-event coverage, lifetime retention, administrator-only access, backup/restore behavior, and limitations in bilingual policy documents; add regression tests for authentication and account-lifecycle events.
- [x] Verify the active `main-protection` ruleset requires CodeQL code-scanning results, `generate-sbom`, and signed commits; the required checks and enforcement were re-read from GitHub on 2026-12-18.
- [ ] Run the scheduled Windows backup task on the owner's actual Windows installation and confirm `LastTaskResult = 0` plus a fresh integrity-checked backup.
- [ ] Perform a synthetic-data restore drill on the owner's actual Windows installation and verify the pre-restore safety copy.
- [ ] Review and record Windows ACLs for the instance directory, session key, `labmanager.log`, and backup directory.

The remaining v0.2.0 release blockers are host-specific Windows operations only. GitHub repository-side security settings are enabled and verified.

**Deployment boundary:** The application remains loopback-only. Do not expose it to a public network or enter real patient information. Local authentication and CI checks do not constitute production, clinical, privacy, or regulatory validation.

## v0.3 — Reporting and analytics

- Result-trend charts and operational metrics
- Advanced search and filtering
- CSV/Excel exports, followed by PDF
- Access controls and sensitive-data minimization in exports

## v0.4 — Reliability and user experience

- Improve data-layer observability and operational recovery
- Cross-platform scheduled backup support and backup monitoring
- Accessibility, mobile layout, and form improvements
- Improved local Windows packaging

## v1.0 — Deployable product

- Separately designed and reviewed web deployment architecture
- Production-grade identity, session, secrets, monitoring, and data-retention controls
- Independent security and privacy assessment before multi-user operation
- Technical documentation, user guide, and synthetic demo dataset for the portfolio

## Proposed platform direction — not yet implemented

The [offline-first and intelligence architecture](docs/ARCHITECTURE_OFFLINE_AI.md) proposes staged work for standalone/offline operation, configurable public registration, LAN/server deployment, a permission-gated AI gateway, signed offline updates with rollback, and validated laboratory integrations. These are future goals, not current capabilities. The current loopback-only deployment boundary remains in force.



LabManager is an educational portfolio project. It is not a diagnostic tool, treatment recommendation system, or validated repository for real health records. Clinical use or real health data would require separate design, validation, and applicable legal, privacy, and security controls.
