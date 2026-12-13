# Software Bill of Materials (SBOM)

LabManager generates a CycloneDX 1.6 JSON SBOM for the resolved Python runtime environment.

## Automated generation

The GitHub Actions workflow `.github/workflows/sbom.yml` generates the SBOM on pull requests, pushes to `main`, and monthly on a schedule. The generator is pinned to `cyclonedx-bom==7.6.0` and runs in a separate virtual environment so the generator's own dependencies are not mixed into the application's runtime inventory.

The generated `sbom.cdx.json` is uploaded as a workflow artifact and retained for 90 days. It can be downloaded from the corresponding GitHub Actions run.

## Scope and limitations

- The SBOM describes the resolved Python packages installed from `requirements.txt` in the workflow environment.
- It does not inventory Ollama itself, downloaded model weights, operating-system packages, browser assets, or user-installed software.
- An SBOM is an inventory, not proof that every dependency's license is compatible with every use, nor a security certification.
- The dependency license workflow remains the control for checking package license metadata. Human review is still required for legal compatibility and third-party notices.
- `requirements.txt` now pins the seven reviewed runtime package versions exactly. Cryptographic artifact hashes are not yet pinned; a hash-locked file remains a follow-up before claiming byte-for-byte reproducible installs.

Do not treat the SBOM as evidence of medical-device, privacy, or regulatory compliance.
