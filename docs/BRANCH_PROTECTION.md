# Branch Protection Standard

[نسخهٔ فارسی](BRANCH_PROTECTION_FA.md)

The default branch is `main`. The repository owner maintains an active repository ruleset named `main-protection` targeting the default branch.

## Verified active controls

The ruleset was re-read from the GitHub API on 2026-12-18. It is active and enforces:

- Pull requests before changes can be merged.
- Required status checks: `test`, `security`, `license-inventory`, and `generate-sbom`.
- Branches must be up to date before merging.
- Deletion protection.
- Non-fast-forward protection (blocks force pushes).
- Review-thread resolution before merging.
- Code scanning results from CodeQL, with the configured alert thresholds.
- Signed commits.
- No bypass actors; bypass is set to `never`.

The required approving review count is zero because this repository currently has a single maintainer. Independent review should be required when another trusted maintainer is available.

## Verification record

- Ruleset: `main-protection` (ID `29384001`).
- Enforcement: `active`.
- Last verified: 2026-12-18.
- The eight checks on main commit `59ce0de30c8d9aed3058d76eb7ab46c9b48089c9` completed successfully: tests, security, Windows tests, CodeQL for Actions and Python, license inventory, SBOM, and bilingual documentation.

## Remaining operational work

Repository protection does not replace host validation. The owner must still verify the Windows scheduled backup task, perform a synthetic-data restore drill, and review local filesystem ACLs. See [Windows operations](WINDOWS_OPERATIONS.md) and its Persian counterpart.

## Reverification

Open **Settings → Rules → Rulesets → main-protection**. Recheck the target branch, active enforcement, required checks, CodeQL rule, signed-commit rule, and bypass actors after any future policy change.
