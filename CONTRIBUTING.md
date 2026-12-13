# Contributing to LabManager

[فارسی](CONTRIBUTING_FA.md)

Thank you for considering a contribution.

## Before opening a pull request

1. Open an issue first for substantial changes so scope and design can be discussed.
2. Keep changes focused and preserve the local-only default unless network exposure is explicitly designed and reviewed.
3. Never commit secrets, real patient data, database files, local model data, logs, or generated virtual environments.
4. Use fictional records in tests and screenshots.
5. Do not add telemetry, external AI services, network listeners, or new permissions without documenting the privacy and security impact.

## Development checks

Run:

```bash
python -m unittest discover -s tests -v
```

Security workflows additionally run dependency auditing, Bandit static analysis, and secret scanning.

## Pull request checklist

- [ ] The change has tests for expected and invalid input.
- [ ] SQL uses parameterized statements.
- [ ] User-controlled output is safely rendered.
- [ ] State-changing routes retain CSRF protection.
- [ ] New dependencies are justified and reviewed.
- [ ] No secrets or personal/clinical data are included.
- [ ] Persian and English documentation is updated when behavior changes.
- [ ] Limitations and remaining risks are stated honestly.

## Security reports

Do not open a public issue for a suspected vulnerability. Follow [SECURITY.md](SECURITY.md).
