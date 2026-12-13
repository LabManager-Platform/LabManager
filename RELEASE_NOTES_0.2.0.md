# LabManager v0.2.0 — Draft Release Notes

> **Draft only — not yet published.** This release note records the intended v0.2.0 scope. Complete the manual Windows operations checklist and final repository-settings review before publishing the release.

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

The pull-request CI for the v0.2.0 documentation baseline passed:

- Application tests on Ubuntu and Windows (71 tests in the verified Windows run; one POSIX-only permissions test is skipped on Windows).
- Security workflow.
- License Compliance inventory.
- CodeQL analysis for Python and GitHub Actions.
- CycloneDX SBOM generation.
- SHA-256 dependency-lock verification and hash-enforced installation on Ubuntu and Windows.
- Bilingual documentation and localized screenshot checks.

CI success does not replace operational validation on the target computer.

## Known limitations and release boundary

- LabManager remains a local-only educational and portfolio application. Do not expose it to a LAN, reverse proxy, tunnel, or public network.
- Use synthetic data only. Do not enter real patient information or use the application for diagnosis or clinical decisions.
- The daily Windows Task Scheduler operation, complete restore drill, and Windows filesystem ACLs still require manual verification on the actual target Windows installation.
- CodeQL results and SBOM generation are not yet required status checks in the GitHub ruleset.
- Signed commits remain deferred until a signing key is configured and a test commit is verified.
- No independent penetration test, production deployment review, privacy assessment, or medical-device/regulatory assessment is claimed.

## Before publishing

- [ ] Complete the manual Windows operations checklist in docs/WINDOWS_OPERATIONS.md.
- [ ] Verify the scheduled backup task returns LastTaskResult = 0.
- [ ] Perform a restore drill using synthetic data and verify the pre-restore safety copy.
- [ ] Review Windows ACLs for the instance directory, session key, logs, and backups.
- [ ] Review the GitHub main-protection ruleset and decide whether to require CodeQL results and generate-sbom.
- [ ] Confirm the release commit, source archive, and SBOM artifact correspond to the same commit.
- [ ] Publish the English and Persian release notes together.

This draft is not a claim of production, clinical, privacy, or regulatory readiness.
