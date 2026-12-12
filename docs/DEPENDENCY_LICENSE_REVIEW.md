# Python dependency license review

Reviewed on 2026-12-13 against the exact package versions present in the CI inventory.

| Package | Version | Recorded license | Evidence |
|---|---:|---|---|
| Flask | 3.1.3 | BSD-3-Clause | [PyPI release metadata](https://pypi.org/project/Flask/3.1.3/) |
| MarkupSafe | 3.0.4 | BSD-3-Clause | [PyPI release metadata](https://pypi.org/project/MarkupSafe/3.0.4/) |
| Werkzeug | 3.1.9 | BSD-3-Clause | [PyPI release metadata](https://pypi.org/project/Werkzeug/3.1.9/) |
| click | 8.5.1 | BSD-3-Clause | [PyPI release metadata](https://pypi.org/project/click/8.5.1/) |

The package metadata emitted by the current inventory tool reported these four entries as `UNKNOWN`. The entries above are therefore explicit, version-pinned human-reviewed overrides based on the package release metadata published by the maintainers through PyPI. The override file records the exact version, SPDX identifier, and evidence URL. A version change intentionally causes the validation to fail until the new release is reviewed.

This review records license identification only. It is not a legal compatibility opinion. Preserve required copyright and license notices when redistributing these dependencies.
