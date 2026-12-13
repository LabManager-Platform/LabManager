# Python dependency license review

Reviewed on 2026-12-13 against the package versions recorded in the CI license inventory and the version-pinned override file.

| Package | Version | Recorded license | Evidence |
|---|---:|---|---|
| Flask | 3.1.3 | BSD-3-Clause | [PyPI release metadata](https://pypi.org/project/Flask/3.1.3/) |
| MarkupSafe | 3.0.4 | BSD-3-Clause | [PyPI release metadata](https://pypi.org/project/MarkupSafe/3.0.4/) |
| Werkzeug | 3.1.9 | BSD-3-Clause | [PyPI release metadata](https://pypi.org/project/Werkzeug/3.1.9/) |
| click | 8.5.1 | BSD-3-Clause | [PyPI release metadata](https://pypi.org/project/click/8.5.1/) |

The package metadata emitted by the current inventory tool reported these four entries as `UNKNOWN`. The entries above are therefore explicit, version-pinned human-reviewed overrides based on package release metadata published by maintainers through PyPI. The override file records the exact version, SPDX identifier, and evidence URL. A version change intentionally causes validation to fail until the new release is reviewed.

This table is not a complete static lockfile and must not be interpreted as the full dependency graph for every installation. The License Compliance workflow's uploaded raw and reviewed inventory artifacts are the build-specific records of packages actually installed in that CI environment. Review any additional packages in those artifacts before redistributing a build.

This review records license identification only. It is not a legal compatibility opinion. Preserve required copyright and license notices when redistributing these dependencies. See [Third-Party Notices](THIRD_PARTY_NOTICES.md).
