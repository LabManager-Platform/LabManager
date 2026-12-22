# Free Security Assurance and Certification Roadmap

[Persian version](FREE_SECURITY_ASSURANCE_FA.md)

## Purpose

This plan records no-cost, independently recognizable assurance activities available to this public open-source repository. It does **not** claim that LabManager is certified, accredited, production-ready, or approved for clinical use.

## What is available at no cost

| Program | What it provides | Current state |
| --- | --- | --- |
| OpenSSF Scorecard | Automated checks of open-source supply-chain security practices; public repositories can use the official GitHub Action for free | Workflow added in this change; score and badge remain pending a successful run |
| OpenSSF Best Practices Badge | Voluntary, no-cost project self-assessment against published FLOSS best practices | Not yet registered or awarded; maintainer must complete and substantiate the assessment |
| GitHub public-repository security features | Code scanning/CodeQL and supported secret-scanning capabilities for public repositories | CodeQL and repository security workflows exist; account/repository settings still require manual verification |
| Dependency and supply-chain evidence | Dependency audit, pinned Actions, hash-locked Python dependencies, and CycloneDX SBOM | Automation exists; each release must retain evidence from its exact commit |

Official program references:
- OpenSSF Scorecard: https://scorecard.dev/
- Official Scorecard Action: https://github.com/ossf/scorecard-action
- OpenSSF Best Practices Badge: https://www.bestpractices.dev/en
- GitHub security features: https://docs.github.com/en/code-security/getting-started/github-security-features

## Scorecard workflow

The workflow at `.github/workflows/scorecard.yml` follows the official OpenSSF public-repository example:
- Runs on pushes to `main`, the default-branch protection-rule event, and a weekly schedule.
- Pins every third-party Action to a full commit SHA.
- Requests only the permissions needed to publish signed Scorecard results and upload SARIF.
- Publishes results to the Scorecard API so a public score and badge can become available after a successful run.

After this pull request is merged, verify the workflow under GitHub Actions and check the published result at:

https://scorecard.dev/viewer/?uri=github.com/nimakhoshnoudfar/LabManager

Do not add a numeric score or badge claim until a successful result is publicly visible. Scorecard is a point-in-time automated assessment, not a penetration test or certification.

## OpenSSF Best Practices Badge — maintainer action required

The badge is a free voluntary self-certification process. Start a project entry at https://www.bestpractices.dev/en and answer criteria only when supported by repository evidence. Begin with the OpenSSF Baseline criteria, then work toward the Passing criteria.

Do not claim the badge until the website awards it. Do not mark a criterion complete merely because a policy document exists; the described practice must actually be implemented and followed.

## GitHub repository settings — manual verification

A repository administrator should review **Settings → Security → Code security and analysis** and enable available free features for this public repository where appropriate:
- Dependency graph and Dependabot alerts.
- Secret scanning alerts and push protection where available.
- Code scanning / CodeQL.

Some features are enabled by default on public repositories; others require an administrator to enable them. This repository's workflow files alone do not prove that every account-level setting is enabled.

## Formal certifications and accreditation

The following are not free badges and cannot be self-awarded:
- ISO/IEC 27001 certification of an organization's information security management system.
- ISO 9001 certification of an organization's quality management system.
- ISO 15189 accreditation of a medical laboratory.
- ISO/IEC 17025 accreditation of a testing or calibration laboratory.

They require a defined organizational or laboratory scope, an implemented management system, records, independent assessment, and fees to an appropriately accredited certification/accreditation body. A software repository cannot claim that a customer laboratory is accredited merely because it uses LabManager.

EU GDPR obligations depend on actual processing roles, purposes, data flows, and deployment. Documentation and technical controls help but do not constitute a GDPR certificate.

EU MDR/IVDR applicability depends on the software's intended purpose and functionality. If LabManager is developed or marketed for medical diagnosis, treatment, monitoring, or other regulated purposes, obtain qualified regulatory advice and conduct the applicable conformity-assessment route before making claims or placing it on the market.

## Current intended-use boundary

Until independent validation and regulatory review are complete:
- Use fictional/demo data only.
- Do not use LabManager for real patient data, clinical decisions, or regulated laboratory operations.
- Keep the server bound to loopback; do not expose it to a LAN, reverse proxy, tunnel, or public internet.
- Do not advertise universal instrument connectivity, clinical validation, ISO compliance, CE marking, or certification.

## Evidence required for each release

Retain, linked to the exact release commit:
1. Passing CI and Windows smoke-test results.
2. CodeQL, dependency-audit, secret-scan, and Scorecard results.
3. CycloneDX SBOM and dependency-license review.
4. Backup/restore rehearsal and migration test evidence.
5. Human security review and documented unresolved findings.
6. Release checksums and provenance/attestation where supported.

A green workflow is evidence for the checks it ran only; it is not proof of overall security, legal compliance, or certification.
