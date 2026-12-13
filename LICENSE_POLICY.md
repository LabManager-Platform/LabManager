# License and Third-Party Notices Policy

[Persian version](LICENSE_POLICY_FA.md)

## Project license

The original LabManager source code and project-authored documentation are released under the MIT License. The authoritative license text is in [LICENSE](LICENSE).

This grant applies only to material whose copyright is owned by the project author or for which the project author has authority to grant the license. It does not relicense third-party software, fonts, icons, models, datasets, screenshots, or other externally sourced material.

## Third-party dependencies

Python dependencies retain their own copyright and license terms. Seven direct runtime dependencies are declared with exact versions in `requirements.in`. The generated `requirements-lock.txt` records the resolved dependency set and SHA-256 hashes for permitted artifacts; CI installs it with `--require-hashes` on Ubuntu and Windows. The CI license inventory remains the source of truth for package metadata in a particular build.

The [License Compliance workflow](.github/workflows/license-compliance.yml) creates a machine-readable inventory of installed Python package licenses for each push and pull request. The inventory is uploaded as a workflow artifact for human review. A missing or unknown license declaration fails the check. The current validation uses version-pinned, human-reviewed overrides for package metadata that is reported as unknown; other license values are recorded from package metadata. See [the dependency license review](docs/DEPENDENCY_LICENSE_REVIEW.md) and [third-party notices](docs/THIRD_PARTY_NOTICES.md).

A successful inventory check is not legal advice and does not by itself establish that every license is compatible with every intended use. Before adding, upgrading, bundling, or redistributing a dependency:

1. Review the package's exact version, source, copyright holder, license text, and any NOTICE file.
2. Check obligations such as attribution, source-disclosure, patent, trademark, and redistribution conditions.
3. Preserve upstream license and NOTICE files when required.
4. Update [THIRD_PARTY_NOTICES.md](docs/THIRD_PARTY_NOTICES.md), this policy, and the project's SBOM/release inventory when distribution obligations change.
5. Do not copy third-party assets into the project unless their origin and permitted use are documented.

## External AI models and tools

Ollama and downloaded model artifacts (including model weights, tokenizer/configuration files, quantized variants, and bundled runtime components) are separate third-party components. Their licenses and acceptable-use terms must be reviewed independently. The MIT license for LabManager does not grant rights to those components.

The current default model identifier is `qwen2.5:7b`. The Qwen2.5 7B Instruct model family is published under Apache License 2.0. Ollama's source repository declares MIT; this does not mean every binary distribution or component bundled with it is exclusively MIT-licensed. The model and runtime are installed separately and are not bundled in the LabManager repository. See [Third-Party Notices](docs/THIRD_PARTY_NOTICES.md) for the recorded sources and release requirements.

## Scope and limitations

The project is an educational portfolio prototype. This policy is a compliance process, not a legal opinion, certification, or guarantee of compatibility. If the project is distributed as a bundled application, perform a release-specific dependency, model, runtime, and asset audit and include all required notices with that release.
