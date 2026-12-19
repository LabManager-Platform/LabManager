# LabManager v0.2.0 — Draft Release Notes

> **Draft only — not yet published.** This release note records the intended v0.2.0 scope. Complete the remaining manual Windows-host operations checklist before publishing the release. Repository security settings have been reviewed and verified.

## Highlights

### Persian and English application interface

- Persian remains the default language.
- Users can switch to English from the login page and authenticated application pages.
- The interface uses RTL layout for Persian and LTR layout for English.
- Navigation, validation messages, displayed status labels, and application text follow the selected language.
- The selected locale persists across authentication and session transitions.
- The local assistant uses English instructions and tool descriptions when English is selected.
- Stored database values remain unchanged; only their presentation is localized.

### Real localized screenshots

- Added separate dashboard captures from the running Flask application.
- The capture workflow uses a disposable local instance, fictional records, and Chromium.
- It verifies the actual document language and direction (lang="en" / dir="ltr" and lang="fa" / dir="rtl") before capture.
- English and Persian screenshots are stored separately and embedded only in their matching README.
- The capture workflow is read-only and uploads a 14-day artifact; it does not push unsigned commits to protected `main`. Updating tracked screenshots requires a reviewed, signed commit through a pull request.

### Security and reliability

- Local authentication with administrator, technician, and read-only viewer roles.
- Password hashing, session rotation and invalidation, CSRF protection, login throttling, and security headers.
- Minimal audit events and versioned SQLite migrations.
- Consistent SQLite backup and restore utilities with integrity checks and pre-restore safety copies.
- Local-only binding and restrictions on non-local origins and Host headers.
- Input validation and minimized data sent to the optional local AI assistant.

### Software supply-chain controls

- Exact direct runtime dependency pins and a generated SHA-256 hash lock.
- Hash-enforced dependency installation and application tests on Ubuntu and Windows.
- Security scanning with pip-audit, Bandit, Gitleaks, and CodeQL.
- License inventory and CycloneDX 1.6 SBOM generation.
- GitHub Actions dependencies pinned to full commit SHAs.

### Documentation

- Every tracked Markdown document has a Persian/English counterpart.
- Automated checks validate paired documentation, changelog dates, and locale-specific dashboard screenshot references.
- Both language editions of the project overview, roadmap, security and operations documentation are maintained.

## Validation evidence

The latest verified default-branch commit (`2ee8eb91f42e918047057e706090261ac51b0692`, 2026-12-19) passed all eight post-merge workflows:

- Application tests on Ubuntu and Windows (71 tests in the verified Windows run; one POSIX-only permissions test is skipped on Windows).
- Security workflow.
- License Compliance inventory.
- CodeQL analysis for Python and GitHub Actions.
- CycloneDX SBOM generation.
- Bilingual documentation and localized screenshot checks.

The merged PR #71 also passed the dedicated dependency-lock workflow, including hash-enforced installation and application tests on Ubuntu and Windows.

CI success does not replace operational validation on the target computer.

## Known limitations and release boundary

- LabManager remains a local-only educational and portfolio application. Do not expose it to a LAN, reverse proxy, tunnel, or public network.
- Use synthetic data only. Do not enter real patient information or use the application for diagnosis or clinical decisions.
- The daily Windows Task Scheduler operation, complete restore drill, and Windows filesystem ACLs still require manual verification on the actual target Windows installation.
- The active `main-protection` ruleset requires CodeQL code-scanning results, `generate-sbom`, signed commits, and the `test`, `security`, and `license-inventory` checks. The ruleset was re-read and verified on 2026-12-19.
- No independent penetration test, production deployment review, privacy assessment, or medical-device/regulatory assessment is claimed.

## Before publishing

- [ ] Complete the manual Windows operations checklist in docs/WINDOWS_OPERATIONS.md.
- [ ] Verify the scheduled backup task returns LastTaskResult = 0.
- [ ] Run `python -m unittest tests.test_backup_restore` on the actual Windows installation; this exercises restore with temporary synthetic databases and verifies the pre-restore safety copy without touching the live database.
- [ ] Review and record Windows ACLs for the instance directory, `secret_key`, `labmanager.log`, and backups.
- [x] Verify the active GitHub `main-protection` ruleset, including CodeQL, `generate-sbom`, signed commits, and required status checks.
- [ ] Confirm the release commit, source archive, and SBOM artifact correspond to the same commit.
- [ ] Publish the English and Persian release notes together.

This draft is not a claim of production, clinical, privacy, or regulatory readiness.
