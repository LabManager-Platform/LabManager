# LabManager Security Remediation Roadmap

[Persian version](SECURITY_REMEDIATION_ROADMAP_FA.md)

## Phase 1 — Secure local baseline

- [x] Stable session key outside Git
- [x] CSRF for POST
- [x] Baseline cookie settings and security headers
- [x] Request-size limit
- [x] Default loopback binding
- [x] Reject non-loopback origins and unapproved Host headers
- [x] Bypass environment proxies for Ollama requests
- [x] Parameterized SQL in reviewed routes
- [x] Initial validation for field lengths, dates, statuses, and finite numbers
- [x] Shared strict validators for text, dates, positive integer IDs, finite numbers, and reference ranges
- [x] Minimize data sent from record-search tools to the local model
- [x] Restrict Ollama redirects and response size
- [x] Pin GitHub Actions to full commit SHAs
- [x] Automated tests pass on development branches and after merge to main

## Phase 2 — Secure open-source collaboration

- [x] Vulnerability reporting policy in SECURITY.md
- [x] Secure contribution guide
- [x] Pull request template
- [x] Secret, dependency, and SAST scanning workflows
- [x] MIT license on default branch main
- [x] Dependabot configuration for pip and GitHub Actions
- [x] License Compliance, CodeQL, and SBOM workflows merged
- [x] Verify CodeQL results on the default branch and require CodeQL code-scanning results in the active ruleset
- [x] Activate default-branch ruleset requiring PRs and CI checks
- [x] Require `generate-sbom` and signed commits in the active ruleset; verify CodeQL code-scanning enforcement
- [x] Configure SSH commit signing and confirm a GitHub-verified test commit
- [x] Enable GitHub private vulnerability reporting (owner-confirmed) and verify repository security settings

## Phase 3 — Multi-user application security

- [x] Local authentication and secure password hashing
- [x] Administrator, technician, and viewer roles with route-level access controls
- [x] First-admin bootstrap, account management, and user password change
- [x] Login throttling (five failed attempts in a 15-minute window), expired-record cleanup, and dummy hash checks for unknown/limited usernames
- [x] Administrator password reset with mandatory temporary-password change
- [x] 30-minute idle session expiry and session invalidation after password changes
- [x] Minimal audit trail without sensitive data
- [x] Versioned SQLite migrations and old-schema upgrade tests
- [x] Backup and restore with automated tests, integrity checks, and pre-restore safety copies
- [ ] Operational Task Scheduler execution, fresh backup validation, full synthetic-data restore test, and ACL review on the owner's actual Windows installation
- [ ] Data separation and access control between users/laboratories

## Phase 4 — Deployment readiness

- [ ] Production WSGI server and HTTPS configuration
- [ ] Production-grade secret management
- [ ] Rate limiting and abuse controls
- [ ] Monitoring, alerting, and incident response
- [ ] Independent penetration test and review
- [ ] Privacy assessment and data retention/deletion policy
- [ ] Legal requirements review for the intended country and use

## Release criterion

Do not release any version for public network exposure or real patient data until the controls relevant to that deployment scenario are complete and supported by reviewable evidence. Completing this roadmap does not itself create legal or clinical certification.
