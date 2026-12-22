# Security Policy

[نسخهٔ فارسی](SECURITY_FA.md)

## Supported versions

Security fixes are developed through pull requests targeting `main`. No release is currently designated as production-supported.

## Security contact

The primary security contact is the project maintainer, [@nimakhoshnoudfar](https://github.com/nimakhoshnoudfar). For sensitive reports, use GitHub Private Vulnerability Reporting in the repository Security tab when enabled; otherwise contact the maintainer through the GitHub profile and request a private disclosure channel.

## Reporting a vulnerability

Please do not report exploitable vulnerabilities in public issues, discussions, screenshots, or social media.

Use GitHub's **Private vulnerability reporting** feature in the repository Security tab when it is available. If it is unavailable, contact the repository maintainer through the GitHub profile and request a private disclosure channel.

Include:
- A concise impact statement and affected commit or version.
- Reproduction steps and the minimum proof of concept needed to validate the issue.
- Any suggested mitigation.

Do not include real patient information, credentials, API keys, session cookies, or other personal data. Use fictional test data.

## Response expectations

The maintainer will make a best effort to acknowledge a report, validate it, assess severity, coordinate a fix, and publish an advisory after a remediation is available. These are best-effort expectations, not a guaranteed service-level agreement.

## Scope and safe harbor

Only test systems and data you own or have explicit permission to assess. Do not access, modify, or delete other users' data, degrade service availability, or disclose a vulnerability before coordinated remediation.

## Important limitation

LabManager is an educational portfolio prototype with local authentication and role-based access controls. It is not approved for real patient data, clinical decisions, or public/network deployment. Authentication does not replace a production deployment review, tested backups, rate limiting, or an independent security assessment. Reporting a vulnerability does not imply regulatory certification or production readiness.
