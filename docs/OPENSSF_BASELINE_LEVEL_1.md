# OpenSSF OSPS Baseline Level 1 — Evidence Assessment

[Persian version](OPENSSF_BASELINE_LEVEL_1_FA.md) · [Official baseline](https://baseline.openssf.org/versions/2026-08-28.html)

**Assessment snapshot:** 2026-12-22  
**Baseline version:** 2026.08.28  
**Scope:** Public repository `LabManager-Platform/LabManager`, default branch `main`.

## Assessment rules

This is an evidence-based self-assessment, not an independent certification. A control is marked **Met** only when the evidence applies to the current default branch or a verifiable repository setting. Changes in open pull requests are marked **Pending** and do not count as implemented on `main`. **Unverified** means the available evidence is insufficient. **Not Met** means a known gap remains. **N/A** is used only when the control demonstrably does not apply.

The official Level 1 catalog for version 2026.08.28 contains 24 controls. This assessment intentionally does not substitute Level 2 or Level 3 controls.

## Control register

| Control | Requirement summary | Status on main | Evidence / remaining action |
| --- | --- | --- | --- |
| OSPS-AC-01.01 | Require MFA for sensitive repository resources. | Unverified | Account-level MFA/passkey enforcement was not independently confirmed for every maintainer with sensitive access. Verify GitHub organization and account security settings. |
| OSPS-AC-02.01 | Assign new collaborators manually or default to the lowest privilege. | Met | GitHub organization invitation flow was inspected: new members receive the lowest default permission and the inviter selects an explicit role. Re-check if organization defaults change. |
| OSPS-AC-03.01 | Prevent direct commits to the primary branch. | Met | Active repository ruleset `main-protection` requires pull requests for the default branch. |
| OSPS-AC-03.02 | Prevent accidental deletion of the primary branch. | Met | Active `main-protection` ruleset includes the deletion restriction. |
| OSPS-BR-01.01 | Sanitize and validate untrusted CI/CD metadata. | Pending | PR [#83](https://github.com/LabManager-Platform/LabManager/pull/83) moves dynamic values into environment variables and validates workflow-derived inputs. Merge and retain passing CI before marking Met. |
| OSPS-BR-01.03 | Prevent untrusted code snapshots from accessing privileged CI/CD credentials/assets. | Pending | PR [#81](https://github.com/LabManager-Platform/LabManager/pull/81) separates the write-enabled lock refresh from read-only PR validation and disables persisted checkout credentials across PR workflows. The latest CI run for PR #81's current head completed successfully across all reported workflows on 2026-12-22. The control remains Pending until the PR is merged and the protection is verified on main. |
| OSPS-BR-03.01 | Deliver official project channels only over encrypted channels. | Met | Public project and repository channels are HTTPS. The HTTP URLs found in source are loopback-only application endpoints, not official external project channels. |
| OSPS-BR-03.02 | Protect official software distribution channels with authenticated encrypted transport. | Met | The public GitHub release/distribution endpoint is HTTPS. |
| OSPS-BR-07.01 | Prevent unintentional storage of unencrypted secrets/credentials in version control. | Pending | `.gitignore` excludes common local secrets and data. PR [#80](https://github.com/LabManager-Platform/LabManager/pull/80) replaces the license-gated Gitleaks Action with the standalone CLI. Confirm the new scan passes and remains a required check after merge. |
| OSPS-DO-01.01 | Provide user guides for all basic functionality after release. | Pending | A bilingual user guide is added in this documentation PR. It must be merged and checked against the application before marking Met. |
| OSPS-DO-02.01 | Provide a guide for reporting defects. | Pending | PR [#82](https://github.com/LabManager-Platform/LabManager/pull/82) adds bilingual defect-reporting guidance. Merge before marking Met. |
| OSPS-GV-02.01 | Provide a public mechanism for discussions about changes and usage obstacles. | Met | GitHub Issues are enabled on the public repository. |
| OSPS-GV-03.01 | Explain the contribution process or state that public contributions are not accepted. | Met | `CONTRIBUTING.md` and `CONTRIBUTING_FA.md` describe the contribution and pull-request process. |
| OSPS-LE-02.01 | License source code under an OSI- or FSF-approved license. | Met | The repository declares the MIT License. |
| OSPS-LE-02.02 | License released software assets under an OSI- or FSF-approved license. | Met | The published LabManager source release is covered by the project's MIT license. Third-party components retain their own licenses. |
| OSPS-LE-03.01 | Keep the source-code license in an accepted repository license location. | Met | Root `LICENSE` contains the MIT license text. |
| OSPS-LE-03.02 | Include the license with released source/assets. | Unverified | The release asset is published, but the contents of the attached ZIP were not independently inspected in this assessment. Verify that it contains the applicable `LICENSE` file or that the license is otherwise included alongside the asset. |
| OSPS-QA-01.01 | Make the source repository publicly readable at a stable URL. | Met | The repository is public at https://github.com/LabManager-Platform/LabManager. |
| OSPS-QA-01.02 | Preserve a public history of changes, authors, and timestamps. | Met | The public Git repository exposes commit history and metadata. |
| OSPS-QA-02.01 | Provide a direct dependency list when supported by the package manager. | Met | `requirements.in` lists direct Python runtime dependencies; `requirements-lock.txt` records the resolved, hash-locked dependency set. |
| OSPS-QA-04.01 | Document all codebases when the project has multiple repositories. | N/A | The authenticated GitHub repository listing filtered to organization `LabManager-Platform` returns only `LabManager-Platform/LabManager`; no additional organization repository/codebase was found in the accessible organization listing. Reassess if another codebase is added. |
| OSPS-QA-05.01 | Do not store generated executable artifacts in version control. | Met | The current tracked tree contains no executable or compiled artifact extensions (for example EXE, DLL, SO, MSI, JAR, or PYC). |
| OSPS-QA-05.02 | Do not store unreviewable binary artifacts in version control. | Met | The tracked binary assets are the two reviewable PNG interface screenshots; no opaque executable/archive binaries are tracked. |
| OSPS-VM-02.01 | Include security contacts in project documentation. | Pending | PR [#82](https://github.com/LabManager-Platform/LabManager/pull/82) adds an explicit named security contact to the English and Persian policies. Merge before marking Met. |

## Snapshot totals\n\n- **Met:** 15 controls\n- **Pending:** 6 controls (implementation exists in open pull requests or this documentation pull request)\n- **Unverified:** 2 controls (MFA enforcement and release-asset license inclusion)\n- **N/A:** 1 control (single source repository confirmed)\n\n## Current verified repository protections

The active `main-protection` ruleset applies to the default branch and currently requires:
- Pull requests, resolved review conversations, and no bypass actors.
- Required status checks: `test`, `security`, `license-inventory`, and `generate-sbom`.
- Signed commits.
- CodeQL code-scanning results at the configured thresholds.
- No branch deletion or non-fast-forward updates.

The ruleset currently requires zero approving reviews. Level 1 requires a mechanism preventing direct commits; it does not itself require human approval. A non-author approval is a Level 3 control and is not claimed here.

## Open pull requests relevant to Level 1

- [#80 — OpenSSF assurance and free secret scanning](https://github.com/LabManager-Platform/LabManager/pull/80)
- [#81 — Isolate write-enabled dependency automation and PR credentials](https://github.com/LabManager-Platform/LabManager/pull/81)
- [#82 — Defect reporting and security contact](https://github.com/LabManager-Platform/LabManager/pull/82)
- [#83 — Validate Python migration workflow metadata](https://github.com/LabManager-Platform/LabManager/pull/83)

Open pull requests are not evidence of compliance on `main`. Do not claim full Level 1 alignment until all Pending and Unverified controls have been resolved and the evidence has been refreshed.

## Reassessment checklist

1. Confirm MFA for all maintainers with sensitive repository access.
2. Merge only after review and passing checks; then re-evaluate PR-related controls on `main`.
3. Verify that the release ZIP includes the applicable license text.
4. Confirm whether LabManager has any additional source repositories.
5. Re-run the public tree, workflow, ruleset, and security-scan checks.
6. Update this register with the date, evidence links, and exact baseline version.

