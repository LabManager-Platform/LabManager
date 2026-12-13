# Third-Party Notices

This file identifies third-party software and model components referenced by LabManager. It does not replace the license text or notices distributed by their respective authors.

## Project-authored code

LabManager's original code and project-authored documentation are licensed under the MIT License. See the repository-root [LICENSE](../LICENSE).

## Python runtime dependencies

The direct runtime requirement is Flask. Its resolved transitive dependencies must also be considered. The following package versions have been explicitly reviewed and recorded in [the dependency license review](DEPENDENCY_LICENSE_REVIEW.md):

| Component | Reviewed version | License | Upstream source |
|---|---:|---|---|
| Flask | 3.1.3 | BSD-3-Clause | https://pypi.org/project/Flask/3.1.3/ |
| MarkupSafe | 3.0.4 | BSD-3-Clause | https://pypi.org/project/MarkupSafe/3.0.4/ |
| Werkzeug | 3.1.9 | BSD-3-Clause | https://pypi.org/project/Werkzeug/3.1.9/ |
| click | 8.5.1 | BSD-3-Clause | https://pypi.org/project/click/8.5.1/ |

These are reviewed package versions, not a promise that every future environment resolves to the same versions. For each build, consult the `python-dependency-license-inventory` artifact produced by the License Compliance workflow. That artifact records the packages actually installed in that CI run. A release must retain the applicable upstream license and copyright notices for every dependency it redistributes. This repository does not currently vendor these Python packages.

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
