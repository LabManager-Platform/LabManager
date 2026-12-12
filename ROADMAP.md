# LabManager Roadmap

This roadmap distinguishes implemented work from planned work.

## Foundation — v0.1.0

- Patient, sample, and result registration
- Initial dashboard and reference-range comparison
- Local Persian assistant powered by Ollama with read-only tools
- Persian RTL interface and automated tests

## Current development — v0.2.0-security-foundation

### Implemented
- Persistent session secret stored locally outside source control, with environment-variable override
- CSRF protection on all POST requests
- HttpOnly and SameSite=Lax session cookies, with an optional Secure flag for HTTPS
- Baseline security headers and request-size limit
- Automated tests for CSRF rejection, persistent secret, core routes, and security defaults
- Persian security review and implementation documentation

### Implemented after the security baseline
- Local username/password authentication with password hashing and session rotation on login
- Three roles: administrator, technician, and read-only viewer
- Administrator-only local account creation and self-service password change
- Role checks on write operations; unauthenticated access redirects to login

### Implemented reliability controls
- Structured JSON request logs with a 1 MB rotating file and three retained log files; request bodies, query strings, and user identities are excluded
- Seven routine backup snapshots and five pre-restore safety copies retained automatically
- Windows Task Scheduler installer/remover for daily backups
- Versioned SQLite migrations with legacy-schema upgrade tests
- Consistent SQLite backup, integrity validation, and guarded restore with automatic pre-restore safety backup

### Remaining work
- Backup retention/rotation policy and scheduled backup automation
- Complete installation, configuration, and recovery documentation

**Deployment boundary:** The application remains bound to loopback. Do not expose it to a public network or enter real patient information until idle-session controls, operational hardening, privacy review, and an independent deployment security assessment are complete.

## v0.3 — Reporting and analytics

- Result-trend charts and operational metrics
- Advanced search and filtering
- CSV/Excel exports, followed by PDF
- Access controls and sensitive-data minimization in exports

## v0.4 — Reliability and user experience

- Backup retention and scheduled rotation policy
- Data-layer observability and operational recovery improvements
- Accessibility, mobile layout, and form improvements
- Improved local Windows packaging

## v1.0 — Deployable product

- Documented web deployment architecture and secure configuration
- Monitoring, logging, secrets management, and data-retention policy
- Security and privacy assessment before multi-user operation
- Technical documentation, user guide, and synthetic demo dataset for the portfolio

## Intended use

LabManager is currently an educational portfolio project. It is not a diagnostic, treatment recommendation, or validated system for storing real health records. Clinical use or real health data would require separate design, evaluation, applicable legal and security controls, and validation for the intended use.
