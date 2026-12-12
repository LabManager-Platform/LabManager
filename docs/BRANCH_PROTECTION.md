# Branch Protection Standard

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

## Additional hardening to enable after the related workflows are merged

- **Require signed commits** under Commit metadata. Ensure the maintainer's Git signing key is configured and commits show as Verified before enabling this rule.
- **Require code scanning results** and select CodeQL after the CodeQL workflow has been merged to `main` and a successful default-branch analysis is visible.
- Add the `CodeQL` status check as a required check after confirming it appears following the CodeQL workflow merge.
- Add `generate-sbom` as a required check after the CycloneDX workflow is merged and its successful check appears.

These two settings are not currently present in the active ruleset. Do not describe them as enabled until the ruleset has been updated and re-read from GitHub.

## Verification

Open **Settings → Rules → Rulesets → main-protection**. Confirm that the target is the default branch and the enforcement status is Active. After editing, verify the rule again in GitHub settings.

The repository integration used for automated maintenance can read rulesets but does not have permission to update repository administration settings. If the owner changes the ruleset in the UI, re-check it through GitHub before considering the work complete.
