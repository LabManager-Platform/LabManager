# Branch Protection Standard

[نسخهٔ فارسی](BRANCH_PROTECTION_FA.md)

The default branch is `main`. The repository owner has created an active repository ruleset named `main-protection` targeting the default branch.

## Verified active controls

The ruleset was inspected through the GitHub API on 2026-12-13. It currently enforces:

- Pull requests before changes can be merged.
- Required status checks: `test`, `security`, and `license-inventory`.
- Branches must be up to date before merging.
- Deletion protection.
- Non-fast-forward protection (blocks force pushes).
- Review-thread resolution before merging.
- No bypass actors; the current user cannot bypass the ruleset.

The project has one maintainer, so the required approving review count is intentionally zero. Add independent review requirements when another trusted maintainer is available.

## Additional hardening still pending

The CodeQL and CycloneDX SBOM workflows are merged into `main`. The latest verified pull-request CI for the documentation baseline passed Tests, Security, License Compliance, CodeQL (Python and GitHub Actions), SBOM, and bilingual documentation validation. The default-branch ruleset still does not require CodeQL results or SBOM generation. The ruleset is now ready for the following additional controls, subject to owner action in GitHub Settings.

- **Require code scanning results** and select CodeQL.
- Add `generate-sbom` as a required status check. Its successful check context has been confirmed on `main`.
- Do not add a guessed `CodeQL` status-check name; use the dedicated code-scanning rule to require CodeQL results.
- **Require signed commits** only after a signing key is configured and a test commit appears as Verified.

These controls are not yet present in the active ruleset. Do not describe them as enabled until the ruleset has been updated and re-read from GitHub.

## Verification

Open **Settings → Rules → Rulesets → main-protection**. Confirm that the target is the default branch and the enforcement status is Active. After editing, verify the rule again in GitHub settings.

The repository integration used for automated maintenance can read rulesets but does not have permission to update repository administration settings. Ruleset changes must be made by the repository owner in GitHub Settings → Rules → Rulesets → main-protection, then re-read through GitHub before considering the work complete.
