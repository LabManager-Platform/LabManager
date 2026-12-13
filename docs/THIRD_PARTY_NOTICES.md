# Third-Party Notices

This file identifies third-party software and model components referenced by LabManager. It does not replace the license text or notices distributed by their respective authors.

## Project-authored code

LabManager's original code and project-authored documentation are licensed under the MIT License. See the repository-root [LICENSE](../LICENSE).

## Python runtime dependencies

The runtime dependency set is explicitly pinned in `requirements.txt`: Flask 3.1.3 and six transitive packages. The latest inspected CI inventory for this repository contained the same seven installed packages. Exact version pins stabilize dependency resolution, but package artifact hashes are not currently pinned. The table below records the exact versions and license identifiers reported by the reviewed inventory:

| Component | Reviewed version | License reported by inventory | Upstream source |
|---|---:|---|---|
| Flask | 3.1.3 | BSD-3-Clause | https://pypi.org/project/Flask/3.1.3/ |
| Jinja2 | 3.1.6 | BSD License | https://pypi.org/project/Jinja2/3.1.6/ |
| MarkupSafe | 3.0.4 | BSD-3-Clause | https://pypi.org/project/MarkupSafe/3.0.4/ |
| Werkzeug | 3.1.9 | BSD-3-Clause | https://pypi.org/project/Werkzeug/3.1.9/ |
| blinker | 1.9.0 | MIT License | https://pypi.org/project/blinker/1.9.0/ |
| click | 8.5.1 | BSD-3-Clause | https://pypi.org/project/click/8.5.1/ |
| itsdangerous | 2.2.0 | BSD License | https://pypi.org/project/itsdangerous/2.2.0/ |

Four packages (Flask, MarkupSafe, Werkzeug, and click) required version-pinned human-reviewed overrides because the raw inventory tool reported their license metadata as `UNKNOWN`. Jinja2, blinker, and itsdangerous were reported directly from package metadata. The [dependency license review](DEPENDENCY_LICENSE_REVIEW.md) records this distinction and the review evidence.

The package versions are pinned in `requirements.txt`, but artifact hashes are not. This is a reviewed version set, not a cryptographically hash-locked installation or a guarantee that every package index serves identical artifacts. For each build, consult the `python-dependency-license-inventory` artifact produced by the License Compliance workflow. A release must retain the applicable upstream license and copyright notices for every dependency it redistributes. This repository does not currently vendor these Python packages.

## Optional local AI runtime

| Component | Referenced version / identifier | License status | Upstream source |
|---|---|---|---|
| Ollama | User-installed local runtime; version is not pinned by LabManager | The Ollama source repository declares MIT. This does not establish that every separately packaged binary or bundled component is exclusively MIT-licensed. | https://github.com/ollama/ollama |
| Qwen2.5 7B Instruct | Default Ollama model identifier: `qwen2.5:7b` | Apache License 2.0 for the Qwen2.5 7B model family and official 7B Instruct model repository. Verify the exact model manifest and upstream license for the artifact actually downloaded. | https://huggingface.co/Qwen/Qwen2.5-7B-Instruct · https://huggingface.co/Qwen/Qwen2.5-7B-Instruct-GGUF |

Ollama and model weights are optional external components downloaded and installed separately by the user. They are not included in the LabManager source distribution. LabManager's MIT license does not relicense Ollama, Qwen model weights, tokenizer files, model configuration, or other model artifacts.

If a future LabManager release bundles Ollama, a Qwen model, or any other model/runtime artifact, the release owner must:
1. Record the exact upstream repository, model tag, immutable digest/revision, version, and download source.
2. Re-check the license and any model-specific acceptable-use or attribution terms for that exact artifact.
3. Include the complete applicable license text and all required copyright, NOTICE, and attribution files in the distributed package.
4. Review the licenses of components bundled inside the runtime installer or model package separately.
5. Update this notice and the release SBOM before publishing.

## Other assets

No separate third-party font, icon, image, dataset, or frontend package is currently declared as a runtime dependency in `requirements.txt`. This statement is limited to the tracked project files and declared Python dependency list; any future externally sourced asset must be documented here with its creator, source, license, and required attribution before it is committed.

## Release review

This inventory is informational and is not legal advice. License compatibility depends on the exact artifact, how it is used, and how the application is distributed. Perform a fresh dependency, model, and asset review for every release that bundles or redistributes third-party components.
