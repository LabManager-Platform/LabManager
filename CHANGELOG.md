## 2026-12-22

### Narrow GitHub Actions permissions and pin test tooling

- Move the `security-events: write` permission from workflow-wide defaults into only the Security and CodeQL jobs that upload SARIF.
- Remove the unnecessary unpinned pip self-upgrade from the security workflow.
- Pin the CI coverage tool to version 7.17.2 for reproducible test setup.


### Repair Python migration workflow YAML indentation

- Corrected the indentation of the multiline pull-request body in the scheduled Python migration workflow to prevent YAML parsing failures.

## 2026-12-22 — Add OpenSSF Scorecard workflow and assurance roadmap

- Add a SHA-pinned Scorecard workflow with least-privilege permissions, signed result publication, guarded SARIF upload, and weekly and manual execution.
- Document free assurance options, maintainer responsibilities, and the boundaries between self-assessment, badges, formal certification, and clinical approval.
## 2026-12-22 — Preserve the selected backup during restore retention cleanup

- Prevent backup retention from deleting the user-selected restore source when it is older than the routine retention window.
- Add a regression test covering restoration of the oldest backup while the retention limit is exceeded.

## 2026-12-22 — Add defect reporting guidance and security contact

- Document a public route for reproducible application and documentation defects, separate from private vulnerability disclosure.
- Identify the project maintainer as the security contact and provide safe-reporting guidance.
- Add English and Persian reporting guides and link them from both README files and documentation indexes.

## 2026-12-22 — Harden scheduled Python migration credentials and branch updates

- Disable persisted checkout credentials in detection, dependency installation, and cross-platform test jobs; expose the dedicated migration token only to the branch-publication and pull-request steps.
- Replace unconditional force-push with a fast-forward-only update so an existing migration branch cannot be silently overwritten.
- Keep workflow-derived values in environment variables and use the runner-provided repository identifier for GitHub CLI operations.

## 2026-12-22 — Prevent checkout token persistence in pull-request workflows

- Disable persisted Git credentials in pull-request workflows that execute untrusted contribution code, preventing checked-out code and tests from reading the workflow token from Git configuration. The dedicated dependency-lock validation workflow already uses this setting.

## 2026-12-22 — Isolate dependency-lock automation from untrusted pull requests

- Split dependency-lock generation from pull-request validation so untrusted pull-request snapshots are not processed by a workflow with repository write permissions.
- Restrict the write-capable lock-refresh workflow to the maintainer-controlled automation branch; use read-only permissions and disable persisted checkout credentials in pull-request validation jobs.

## 2026-12-21 — Standalone Windows packaging

- Added a dedicated PyInstaller launcher for a portable Windows executable. In frozen mode, the application database, session key, logs, and backups use persistent locations under `%LOCALAPPDATA%\\LabManager` rather than the temporary extraction directory.
- Added a Windows CI workflow that builds with Python 3.15 and pinned PyInstaller 6.22.3, smoke-tests isolated SQLite initialization, and uploads the standalone EXE and portable ZIP as workflow artifacts.

## 2026-12-20 — Hardening the Python runtime updater

- Hardened the Windows Python runtime updater with validation-only execution, strict branch and working-tree checks, exclusive execution locking, exact Python-version verification, hash-verified dependency installation, dependency consistency checks, and automated unit tests.
- Added isolated staging environments, runtime metadata, backup retention, post-install verification, and rollback handling. Validation-only mode leaves the production virtual environment unchanged.
- Added virtual-environment directories to Git ignore rules to prevent accidental tracking of local runtime environments.
- Fixed Windows PowerShell 5.1 handling of Python unittest stderr: the updater now temporarily uses Continue while collecting native-process output, captures the exit code immediately, and restores the previous error preference before evaluating the test result.

- Fixed PowerShell output capture in the runtime updater: progress and test output are now written to the host, leaving the function's success output exclusively for its numeric exit code.
## 2026-12-19

- Clarified the Windows operations runbook: launcher shutdown, scheduled-task verification, the read-only host validator, synthetic restore testing, and exact ACL review targets are now explicit in both languages. Updated v0.2.0 draft evidence to the latest verified main commit and documented the read-only screenshot artifact/signing boundary.

- Restricted the localized screenshot workflow to read-only capture and artifact upload. Automatic commits to the protected `main` branch were removed because the repository requires verified signed commits; refreshed screenshots must be reviewed and committed through the signed, protected workflow.
- Extended the read-only Windows host validator to include the application log file in its ACL review, alongside the instance directory, session key, and backup directory.

## 2026-12-18

- Hardened localized dashboard screenshot capture by waiting for all primary dashboard sections and fonts, checking full-page height, and validating PNG signatures and minimum dimensions before accepting screenshots.

- Updated `actions/download-artifact` to the reviewed v8.0.2 SHA-pinned release in the dependency-lock refresh workflow; all eight post-merge checks passed on the resulting `main` commit.
- Reconciled the English and Persian roadmaps, security remediation plans, branch-protection standards, and v0.2.0 draft release notes with the verified Python 3.15 baseline and active GitHub ruleset. The only remaining v0.2.0 sign-off items are Windows-host backup, restore, and ACL checks.
- Corrected the GitHub Actions label in Dependabot configuration to match the repository's existing `github_actions` label, preventing invalid-label warnings on dependency update pull requests.

# Changelog

All notable project changes are documented here. Each dated entry must have a semantically equivalent Persian entry in CHANGELOG_FA.md.

## 2026-12-14

- Added weekly Dependabot monitoring for Python dependencies and GitHub Actions, with separate schedules, grouped Python updates, review labels, and standardized commit prefixes.
- Synchronized both CodeQL action steps to the same pinned release, grouped CodeQL action updates in Dependabot, and refined bilingual changelog validation to exempt only workflow changes consisting entirely of SHA-pinned GitHub Actions reference updates.
- Migrated the application runtime and GitHub Actions baseline from Python 3.12 to Python 3.15. Updated the CI workflows, Windows launcher, installation instructions, and dependency-locking documentation.
- Updated the minimum Coverage version to 7.17.2 for Python 3.15 compatibility. Existing runtime dependency pins and artifact hashes were preserved without modification.

## 2026-12-13

- Prepared bilingual draft release notes for v0.2.0, including the English interface, real localized dashboard screenshots, security and supply-chain controls, verified CI evidence, and explicit release blockers and limitations. The notes remain unpublished pending manual Windows and repository-settings sign-off.
- Completed repository-wide documentation parity: every tracked Markdown document now has a matching Persian/English counterpart, including security, operations, licensing, SBOM, contribution guidance, and GitHub templates. The automated checker now fails when any counterpart is missing and rejects dashboard screenshots whose locale-specific filename does not match the document language.
- Added the complete Persian/English application interface: a language selector on the login and authenticated pages, persistent locale selection, RTL/LTR layout, translated navigation and validation, localized display statuses without changing stored values, and language-aware local-assistant instructions. Regression tests cover the supported locales and language-switching behavior.
- Established a bilingual documentation governance policy covering product behavior, architecture, security, operations, dependencies, and project planning.
- Added an automated pull-request check that verifies required Persian/English document pairs and requires both changelogs to be updated when functional or infrastructure files change.
- Documented the rule that user-facing behavior, limitations, configuration, installation steps, and security claims must remain aligned in both languages.
- Extended the validator to discover and enforce every existing Markdown pair that follows the *_FA.md naming convention.
- Added a strict screenshot-localization rule: English documentation uses English UI captures and Persian documentation uses Persian UI captures; the English README no longer embeds the Persian dashboard image.
- Added a CI workflow that runs the actual Flask application with synthetic data, verifies English LTR and Persian RTL rendering in Chromium, and uploads separate localized dashboard screenshots as an artifact for review before publication.
- Added a regression test that checks every literal UI translation call in templates and backend messages has a non-empty English catalog entry.
- Corrected the screenshot workflow to use a supported ephemeral instance path in the job environment.
- Pinned the screenshot workflow to Ubuntu 24.04 because the selected Playwright release does not support the hosted Ubuntu 26.04 image.
- Made the screenshot runner add the repository root to its Python import path so it works when invoked as a script from the repository root.
- The screenshot runner now consumes the one-time sign-in notification before capture so the published dashboard images show the stable application state.
- Added the actual English LTR and Persian RTL dashboard screenshots captured from the running application with fictional demo records; each README embeds only its matching language image.

## 2026-12-19 — Automated Python runtime maintenance

- Added scheduled detection of stable CPython patch, minor, and major releases from python.org, with a controlled migration PR and regenerated hash-locked dependencies.
- Added a Windows Task Scheduler updater that stages a new virtual environment, verifies dependencies and tests, and preserves the previous environment for rollback.
