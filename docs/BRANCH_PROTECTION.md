# Branch Protection Standard

The default branch is `main`. Repository administrators should configure the following GitHub ruleset or branch protection rule for `main`:

- Require a pull request before merging.
- Require the `test`, `security`, and `license-inventory` status checks to pass.
- Require branches to be up to date before merging, where supported.
- Block force pushes.
- Block branch deletion.
- Do not require an approving review from another person while the project has a single maintainer; enable reviews when additional maintainers are appointed.
- Do not grant bypass permissions except to a documented emergency administrator.

The repository integration used for automated maintenance may not have GitHub Administration permission. In that case, the owner must apply the settings in **Settings → Branches** or **Settings → Rules → Rulesets** and verify that the rule is active.

A workflow existing in the repository does not mean branch protection is enabled. Verify the rule in GitHub settings after configuration.
