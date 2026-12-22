## 2026-12-22

### Narrow GitHub Actions permissions and pin test tooling

- Move the `security-events: write` permission from workflow-wide defaults into only the Security and CodeQL jobs that upload SARIF, keeping other jobs read-only by default.
- Remove the unnecessary unpinned pip self-upgrade from the security workflow.
- Pin the CI coverage tool to version 7.17.2 for reproducible test setup.

## 2026-12-22

### Repair Python migration workflow YAML indentation

- Corrected the indentation of the multiline pull-request body in the scheduled Python migration workflow to prevent YAML parsing failures.
