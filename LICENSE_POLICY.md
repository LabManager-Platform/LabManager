# License and Third-Party Notices Policy

## Project license

The original LabManager source code and project-authored documentation are released under the MIT License. The authoritative license text is in [LICENSE](LICENSE).

This grant applies only to material whose copyright is owned by the project author or for which the project author has authority to grant the license. It does not relicense third-party software, fonts, icons, models, datasets, screenshots, or other externally sourced material.

## Third-party dependencies

Python dependencies retain their own copyright and license terms. The current direct runtime dependency is Flask, declared in `requirements.txt`; its transitive dependencies must also be included in the review.

The [License Compliance workflow](.github/workflows/license-compliance.yml) creates a machine-readable inventory of installed Python package licenses for each push and pull request. The inventory is uploaded as a workflow artifact for human review. A missing or unknown license declaration fails the check.

A successful inventory check is not legal advice and does not by itself establish that every license is compatible with every intended use. Before adding, upgrading, bundling, or redistributing a dependency:

1. Review the package's exact version, source, copyright holder, license text, and any NOTICE file.
2. Check obligations such as attribution, source-disclosure, patent, trademark, and redistribution conditions.
3. Preserve upstream license and NOTICE files when required.
4. Update this policy and the project's third-party notices when distribution obligations change.
5. Do not copy third-party assets into the project unless their origin and permitted use are documented.

## External AI models and tools

Ollama and any downloaded model (including model weights and associated tokenizer/configuration files) are separate third-party components. Their licenses and acceptable-use terms must be reviewed independently. The MIT license for LabManager does not grant rights to those components.

## Scope and limitations

The project is an educational portfolio prototype. This policy is a compliance process, not a legal opinion, certification, or guarantee of compatibility. If the project is distributed as a bundled application, perform a release-specific dependency and asset audit and include all required notices with that release.
