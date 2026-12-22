# Offline-First and Intelligence Architecture (Proposal)

**Status:** Proposed architecture; not implemented or validated. This document does not change the current deployment boundary.

## Product goals

LabManager should evolve toward an open-source laboratory operations platform that can run on:
1. A single laptop or workstation (standalone).
2. A private laboratory LAN (one managed server, multiple browser clients).
3. An organization-controlled server.

Core workflows must remain available without internet access. Internet connectivity may provide optional model downloads, update discovery, or cloud AI connectors, but must never be required for authentication, local records, workflows, backups, restore, or installed local AI.

## Target architecture

- **Core domain:** samples, tests, results, equipment, inventory, QC, users, permissions, audit events.
- **Application/API layer:** validated use cases; authorization enforced server-side for every operation.
- **Storage layer:** SQLite for single-user/low-concurrency standalone mode; a separately validated server database (for example PostgreSQL) before multi-user LAN/server production.
- **Workflow engine:** explicit, versioned workflows with deterministic transitions, retries, idempotency keys, and an audit trail.
- **Plugin boundary:** versioned manifests, declared permissions, compatibility constraints, isolated execution where practical, and signed packages for trusted distribution.
- **AI gateway:** provider-neutral interface routing to optional local models or explicitly configured remote providers.
- **Update service:** signed offline bundles, staged installation, schema migration orchestration, health checks, and rollback.
- **Deployment adapters:** Windows standalone, Linux service, and private-LAN/server packaging.

## Offline operating contract

An installation must not make runtime network calls unless an administrator explicitly enables a connector. Local assets, templates, translations, documentation, and required runtime dependencies must be bundled or installed from a verified offline package. First-run setup must not require package downloads.

The installer should support a complete offline bundle containing the application, pinned runtime dependencies, static assets, migration files, license notices, SBOM, and update verifier. Optional local AI models are separate, large, versioned assets with their own license and hardware requirements.

## Public registration and identity

Public registration means that any person who can reach the installation's configured interface may request an account; it does not mean public-internet exposure. In standalone mode, registration is local to that installation. In LAN/server mode, the administrator explicitly enables registration and chooses whether accounts are immediately active or require approval.

New accounts receive the least-privileged role (Viewer) by default. Administrator privileges are never self-assigned. Add configurable registration controls: invite-only or open registration, email verification only when an email service is deliberately configured, rate limits, password policy, account disablement, and audit events. Offline installations must offer a local verification/approval path rather than depend on email.

## AI integration and safety boundary

The AI gateway should support:
- Local inference (for example, an installed Ollama-compatible service or an embedded runtime).
- Optional remote providers, disabled by default and explicitly configured.
- Model capability/availability checks and graceful fallback when no model is installed.
- Retrieval from approved local documentation and explicitly authorized records, with source references in answers.
- Structured tool calls with schemas, role checks, input validation, timeouts, and audit records.

AI is advisory by default. It must not autonomously diagnose, validate a patient result, release a report, alter a reference interval, change QC acceptance limits, order materials, or operate equipment. Any write action requires a narrowly scoped permission and human confirmation. High-risk laboratory actions require a qualified human review and a documented SOP. Model output is untrusted input; never execute generated shell commands, SQL, Python, migrations, or plugin code.

AI must not be able to modify its own model binaries, application code, update trust roots, signing keys, permissions, or audit history. AI-assisted development suggestions go through the normal reviewed, tested, signed release pipeline.

## Secure self-update protocol

1. Discover an update from a configured local folder, removable media, private mirror, or optional internet source.
2. Read a signed manifest containing product/version, supported platform, minimum updater version, file hashes, dependency/SBOM metadata, schema compatibility, and release notes.
3. Verify the signature against a trust root installed independently of the update bundle. Reject unsigned, expired, revoked, downgraded, or incompatible packages unless an explicitly documented recovery procedure is used.
4. Verify every payload hash and package path; reject traversal, symlinks escaping the staging root, unexpected executables, and unlisted files.
5. Check disk space, application state, active jobs, and backup integrity. Acquire an exclusive update lock.
6. Create and verify a restorable backup. Never overwrite the only database copy.
7. Stage the new application in a versioned directory; do not mutate the active installation in place.
8. Run offline dependency, signature, migration dry-run, and health checks.
9. Apply a reversible database migration or retain a compatible pre-migration snapshot. Application rollback alone is insufficient if the schema has changed.
10. Switch the active version atomically where the platform supports it; launch smoke tests and monitor health.
11. Commit the new version only after successful checks. Otherwise restore the previous application and database snapshot, record the failure, and keep the previous version available.
12. Keep an append-only, privacy-minimal update audit log.

The updater should be a small, separately maintained trusted component. It must not accept update instructions from the AI assistant. Signing keys remain offline or in a protected release system; private keys are never shipped with the application.

## Laboratory integration and workflow scope

Prioritize standards-based adapters and explicit device support. Candidate interfaces include HL7/FHIR for appropriate healthcare interoperability, ASTM protocols where applicable, serial/USB adapters, and vendor APIs. Each adapter needs a capability declaration, simulator, conformance tests, error handling, and provenance records. Do not claim universal device compatibility.

Potential modules include sample lifecycle, equipment/calibration, inventory/lot/expiry, QC trend review, maintenance scheduling, document/SOP control, and report generation. Calculations and QC rules must be deterministic, versioned, traceable, and independently tested; AI may explain or flag patterns but must not silently change rules.

## Data integrity, security, and governance

- Tenant/site boundaries must be explicit before multi-organization support.
- Enforce authorization in the service layer, not only in the UI.
- Use encrypted transport for LAN/server deployments and protect secrets at rest.
- Define backup retention, restore drills, data export, deletion, and audit retention.
- Record provenance for imported/device-generated results and all edits.
- Provide migration compatibility tests and disaster-recovery rehearsals.
- Publish SBOM, dependency licenses, release signatures, and reproducible build evidence where feasible.
- Keep synthetic demo data separate from real operational data.

## Delivery sequence and acceptance gates

**Phase A — Architecture and threat model:** define standalone/LAN/server trust boundaries, user roles, data classification, offline contract, and abuse cases.

**Phase B — Offline packaging:** install and start on a clean machine with network access disabled; verify login, registration, workflows, backup, restore, and documentation.

**Phase C — Identity and LAN readiness:** add configurable open registration with safe defaults, least-privilege roles, network binding controls, server-grade database, TLS, and multi-client concurrency tests. Do not expose the current loopback-only build.

**Phase D — AI gateway:** implement provider abstraction, local model discovery, read-only retrieval/tools, source attribution, and permission-gated human-confirmed actions.

**Phase E — Update engine:** implement signed offline package format, trust-root management, staging, migration compatibility, rollback, and fault-injection tests (power loss, disk full, corrupt package, invalid signature, failed migration).

**Phase F — Laboratory modules and integrations:** add each module behind validated workflows, simulated devices, and domain-expert review.

A phase is not complete because a demo works. It must pass automated tests, security review, offline tests on clean machines, backup/restore drills, and documented acceptance criteria.

## Current implementation boundary

As of this proposal, the repository describes an educational application using Flask and SQLite, loopback-only networking, and an optional local Ollama assistant with narrowly scoped read-only tools. The current build is not a validated multi-user LAN/server product or a clinical/regulated laboratory information system. This proposal is a target design, not a claim that these capabilities already exist.
