# Third-Party Notices

[نسخهٔ فارسی](THIRD_PARTY_NOTICES_FA.md)

This file identifies third-party software and model components referenced by LabManager. It does not replace the license text or notices distributed by their respective authors.

## Project-authored code

LabManager's original code and project-authored documentation are licensed under the MIT License. See the repository-root LICENSE.

## Python runtime dependencies

Seven direct runtime dependencies are declared with exact versions in requirements.in. The generated requirements-lock.txt records the resolved dependency set and SHA-256 hashes for permitted artifacts; CI installs it with --require-hashes. The current reviewed package baseline is:

| Component | Reviewed version | License reported/reviewed | Upstream source |
|---|---:|---|---|
| Flask | 3.1.3 | BSD-3-Clause | https://pypi.org/project/Flask/3.1.3/ |
| Jinja2 | 3.1.6 | BSD License | https://pypi.org/project/Jinja2/3.1.6/ |
| MarkupSafe | 3.0.4 | BSD-3-Clause | https://pypi.org/project/MarkupSafe/3.0.4/ |
| Werkzeug | 3.1.9 | BSD-3-Clause | https://pypi.org/project/Werkzeug/3.1.9/ |
| blinker | 1.9.0 | MIT License | https://pypi.org/project/blinker/1.9.0/ |
| click | 8.5.1 | BSD-3-Clause | https://pypi.org/project/click/8.5.1/ |
| itsdangerous | 2.2.0 | BSD License | https://pypi.org/project/itsdangerous/2.2.0/ |

Four packages (Flask, MarkupSafe, Werkzeug, and click) require version-pinned human-reviewed overrides because the raw inventory tool reports their license metadata as UNKNOWN. Jinja2, blinker, and itsdangerous are reported from package metadata. The dependency license review records this distinction and the review evidence.

For each build, download the python-dependency-license-inventory artifact from the License Compliance workflow run for the same commit. The lockfile provides artifact hashes; the license inventory artifact must still be inspected for the exact build. The repository does not currently vendor these Python packages.

## Optional local AI runtime

| Component | Version or identifier | License status | Upstream source |
|---|---|---|---|
| Ollama | User-installed local runtime; version is not pinned by LabManager | The Ollama source repository declares MIT. This does not establish that every binary or bundled component is MIT-only. | https://github.com/ollama/ollama |
| Qwen2.5 7B Instruct | Default Ollama identifier: qwen2.5:7b | The Qwen2.5 7B family and official 7B Instruct repository are released under Apache License 2.0. Verify the manifest and license for the exact downloaded artifact. | https://huggingface.co/Qwen/Qwen2.5-7B-Instruct and https://huggingface.co/Qwen/Qwen2.5-7B-Instruct-GGUF |

Ollama and model weights are optional components downloaded and installed separately by the user; they are not included in the LabManager source distribution. The project's MIT license does not relicense Ollama, Qwen weights, tokenizers, model configuration files, or other model artifacts.

If a future release bundles Ollama, Qwen, or another artifact, the release owner must record the upstream repository, model tag, immutable digest or revision, version, download source, and exact license; include required license and notice files; inspect installer/runtime components separately; and update this file and the release SBOM.

## Other assets

No separately licensed third-party font, icon, image, dataset, or frontend package is declared in the runtime dependency inventory. This statement is limited to tracked files and declared dependencies. Any new external asset must be documented with its author, source, license, and required attribution before it is committed.

## Release review

This inventory is informational and is not legal advice. License compatibility depends on the exact artifact, use, and distribution model. Perform a fresh dependency, model, and asset review for any release that bundles or redistributes third-party components.
