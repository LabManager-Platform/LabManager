# Python dependency license review

Reviewed on 2026-12-13 against the seven package versions recorded in the CI license inventory artifact for the PR #26 validation run.

| Package | Version | Recorded license | Review method / evidence |
|---|---:|---|---|
| Flask | 3.1.3 | BSD-3-Clause | Version-pinned human-reviewed override; [PyPI release metadata](https://pypi.org/project/Flask/3.1.3/) |
| Jinja2 | 3.1.6 | BSD License | Package metadata; [PyPI release metadata](https://pypi.org/project/Jinja2/3.1.6/) |
| MarkupSafe | 3.0.4 | BSD-3-Clause | Version-pinned human-reviewed override; [PyPI release metadata](https://pypi.org/project/MarkupSafe/3.0.4/) |
| Werkzeug | 3.1.9 | BSD-3-Clause | Version-pinned human-reviewed override; [PyPI release metadata](https://pypi.org/project/Werkzeug/3.1.9/) |
| blinker | 1.9.0 | MIT License | Package metadata; [PyPI release metadata](https://pypi.org/project/blinker/1.9.0/) |
| click | 8.5.1 | BSD-3-Clause | Version-pinned human-reviewed override; [PyPI release metadata](https://pypi.org/project/click/8.5.1/) |
| itsdangerous | 2.2.0 | BSD License | Package metadata; [PyPI release metadata](https://pypi.org/project/itsdangerous/2.2.0/) |

The raw inventory tool reported four entries (Flask, MarkupSafe, Werkzeug, and click) as `UNKNOWN`. These entries are covered by explicit, version-pinned human-reviewed overrides. The override file records each exact version, SPDX identifier, and evidence URL; a version change intentionally causes validation to fail until the new release is reviewed.

The other three packages (Jinja2, blinker, and itsdangerous) had license values in their package metadata and were retained as reported by the inventory tool. The raw and reviewed JSON files in the `python-dependency-license-inventory` CI artifact provide the inspectable evidence for this snapshot.

The exact package versions in this table are now pinned in `requirements.txt`, but this is not a hash-locked installation: package artifact hashes are not recorded. The License Compliance workflow's uploaded raw and reviewed inventory artifacts are still the build-specific records of packages actually installed in that CI environment. The License Compliance workflow's uploaded raw and reviewed inventory artifacts are the build-specific records of packages actually installed in that CI environment. Review any additional packages in those artifacts before redistributing a build.

This review records license identification only. It is not a legal compatibility opinion. Preserve required copyright and license notices when redistributing these dependencies. See [Third-Party Notices](THIRD_PARTY_NOTICES.md).
