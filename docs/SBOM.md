# Software Bill of Materials (SBOM)

[نسخهٔ فارسی](SBOM_FA.md)

LabManager generates a CycloneDX 1.6 JSON SBOM for the resolved Python runtime environment.

## Automated generation

The GitHub Actions workflow .github/workflows/sbom.yml generates the SBOM on pull requests, pushes to main, and monthly on a schedule. The generator is pinned to cyclonedx-bom==7.6.0 and runs in a separate virtual environment so the generator's own dependencies are not mixed into the application's runtime inventory.

The generated sbom.cdx.json is uploaded as a workflow artifact and retained for 90 days. It can be downloaded from the corresponding GitHub Actions run.

## Scope and limitations

- The SBOM describes the resolved Python packages installed from requirements-lock.txt in the workflow environment.
- Runtime installation uses the committed SHA-256 hash lock with pip's --require-hashes option; the lock freshness workflow checks that the committed lock matches requirements.in.
- The SBOM does not inventory Ollama itself, downloaded model weights, operating-system packages, browser assets, or user-installed software.
- An SBOM is an inventory, not proof that every dependency's license is compatible with every use, nor a security certification.
- The dependency license workflow checks package license metadata. Human review is still required for legal compatibility and third-party notices.
- A release must retain the SBOM artifact generated from the exact release commit.

Do not treat the SBOM as evidence of medical-device, privacy, or regulatory compliance.
