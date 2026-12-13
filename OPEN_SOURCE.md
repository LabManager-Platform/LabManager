# Open-source project guide

LabManager is a public, community-readable educational portfolio project. Its purpose is to demonstrate a small laboratory workflow application and the engineering practices used to build, test, document, and secure it.

## Project license

- The original LabManager code and project-authored documentation are licensed under the [MIT License](LICENSE).
- The MIT license permits use, modification, redistribution, sublicensing, and commercial use, provided the copyright and license notice are retained.
- The license is not a warranty, safety certification, clinical validation, or permission to use third-party components outside their own terms.
- Dependencies, Ollama, model weights, and externally sourced assets retain their own licenses. Review [LICENSE_POLICY.md](LICENSE_POLICY.md) and [Third-party notices](docs/THIRD_PARTY_NOTICES.md) before redistribution.

## Project scope and safety boundary

LabManager is an educational prototype and portfolio project. It is intended for local use with fictional data. It is not designed, validated, or approved for real patient information, clinical decisions, regulated laboratory operation, or public/network deployment.

The application binds to loopback by default. Do not expose it through a LAN, reverse proxy, tunnel, or public internet. A future network deployment would require a separately designed architecture, threat model, independent review, and operational controls.

## How to participate

Contributions are welcome in areas such as:
- Security hardening and test coverage.
- Accessibility, Persian RTL usability, and documentation.
- Maintainability, packaging, and reproducible development workflows.
- Privacy-preserving local AI integration.

Before substantial work, open an issue to discuss the problem and proposed approach. For small fixes, a focused pull request with tests is welcome.

Read [CONTRIBUTING.md](CONTRIBUTING.md) for development setup and pull-request expectations. Keep changes narrow, explain trade-offs, and update both Persian and English documentation when behavior changes.

## Contribution requirements

Contributors must:
- Use fictional data only; never submit patient records, names, identifiers, screenshots, logs, or database files containing personal or clinical information.
- Never commit credentials, API keys, session secrets, local model files, database files, backups, or generated environments.
- Preserve the loopback-only security boundary unless a network architecture is explicitly proposed and reviewed.
- Use parameterized SQL, validate untrusted input, preserve CSRF on state-changing routes, and add tests for security-relevant behavior.
- Disclose new dependencies, external services, telemetry, permissions, and third-party assets with their privacy, security, and license impact.
- Ensure submitted work is original or appropriately licensed and retain required copyright and attribution notices.

## Review and release process

- Changes should be submitted through pull requests against `main`.
- Required CI checks and branch protection apply; passing CI is necessary but does not constitute a security audit or production approval.
- Maintainers may request changes, tests, documentation, or license clarification before merging.
- Releases and version tags should describe the tested commit and include applicable third-party notices and an SBOM.
- No release is currently designated as production-supported.

## Security vulnerability disclosure

Do not publish exploitable details in public issues. Follow [SECURITY.md](SECURITY.md) and use GitHub Private Vulnerability Reporting when available. Never include real patient data, secrets, cookies, or credentials in a report.

## Governance and maintainer discretion

The repository owner currently acts as the project maintainer and is responsible for scope, review, releases, and security coordination. Maintainer decisions should prioritize user safety, privacy, license compliance, and project maintainability. This guide does not create a service-level agreement or guarantee that contributions will be accepted or supported.

## Community conduct

Be respectful, constructive, and focused on the technical work. Harassment, discrimination, doxxing, threats, and disclosure of private information are not acceptable. Project discussions should remain professional and safe for contributors with different backgrounds and experience levels.

## Support expectations

This is a volunteer/portfolio project without guaranteed response times, uptime, support, or compatibility commitments. Bug reports and focused contributions are welcome, but users should independently assess suitability before use.

## Useful project documents

- [English README](README.md)
- [Persian README](README_FA.md)
- [Contributing guide](CONTRIBUTING.md)
- [Security policy](SECURITY.md)
- [Security review](docs/SECURITY_REVIEW_FA.md)
- [Security remediation roadmap](docs/SECURITY_REMEDIATION_ROADMAP_FA.md)
- [License policy](LICENSE_POLICY.md)
- [Third-party notices](docs/THIRD_PARTY_NOTICES.md)
- [English roadmap](ROADMAP.md)
- [Persian roadmap](ROADMAP_FA.md)
