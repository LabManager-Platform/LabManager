# LabManager Security Review

[Persian version](SECURITY_REVIEW_FA.md)

This document summarizes the security posture of the current default branch, main. Detailed findings and evidence are recorded in [the security audit](SECURITY_AUDIT.md) and [the implementation guide](SECURITY_IMPLEMENTATION.md).

## Current posture

The current version includes shared input validators, boundary tests, assistant data minimization, and consistent database paths across application and backup tools.

LabManager is an educational portfolio prototype built with Flask and SQLite. It binds to loopback by default. Local authentication and baseline role-based access control are implemented; however, the application is still intended only for local execution with synthetic data. Do not expose it through a LAN, reverse proxy, tunnel, or the internet.

### Implemented controls

- Stable session key outside the repository, with secure environment injection support
- CSRF protection for POST requests
- HttpOnly and SameSite=Lax session cookies, with Secure option for HTTPS
- Security headers, request-size limits, and shared input validators for text, dates, IDs, and numbers; CSP restricts resources to the same origin, blocks objects and disallows framing
- Parameterized SQLite queries in reviewed routes
- Loopback binding and Host allowlist
- Ollama restricted to a local endpoint, redirects rejected, environment proxy bypassed, and response size limited
- Read-only assistant tools and minimization of personal data returned by record search
- Local password-hash authentication, session rotation at login, and administrator/technician/viewer roles
- Record creation and changes limited to administrators and technicians; account management is admin-only
- Protection against disabling or demoting the last active administrator
- GitHub Actions pinned to commit SHAs, automated tests, and security scanning workflow
- Dependabot update proposals for dependencies and GitHub Actions
- MIT license on the default branch

### Open and higher-risk items

- Login throttling is per username, with expired-record cleanup and dummy hash checks for unknown/limited usernames. No independent IP rate limit exists in the loopback-only version; revisit this for multi-user deployment.
- Audit event coverage, retention, and tamper resistance need operational assessment.
- Actual Windows Task Scheduler and restore have not been verified on a real Windows installation; automated database tests exist.
- Active main-protection ruleset requires PRs, review-thread resolution, and successful test, security, and license-inventory checks.
- CodeQL and SBOM workflows are merged; CodeQL and SBOM are not yet required ruleset controls.
- Native GitHub Secret Scanning and Code Scanning settings cannot be confirmed from the current integration; Gitleaks runs in the project workflow.
- Independent penetration testing, deployment-host assessment, host ACL review, and legal compliance assessment have not been performed.

## Release decision

This version is suitable only for synthetic data and local execution. Do not use real patient data, identifiable health information, or clinical decisions. No claim is made of compliance with GDPR, HIPAA, ISO 27001, ISO 27799, or medical-device standards.

See the [security remediation roadmap](SECURITY_REMEDIATION_ROADMAP.md) for next steps.
