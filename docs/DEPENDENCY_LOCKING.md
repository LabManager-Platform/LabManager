# Reproducible Python dependency locking

LabManager keeps direct runtime dependencies in `requirements.in` and a fully resolved, hash-verified lock in `requirements-lock.txt`.

## Refresh the lock

Use Python 3.12 in a clean virtual environment and the reviewed lock generator:

```bash
python -m pip install pip-tools==7.7.0
pip-compile --resolver=backtracking --generate-hashes --allow-unsafe --strip-extras --output-file=requirements-lock.txt requirements.in
python -m pip install --require-hashes -r requirements-lock.txt
```

Review every version change, transitive dependency, and generated SHA-256 hash before merging. Do not edit hashes manually. The repository workflow `Refresh dependency hash lock` performs this process on the dedicated automation branch and commits the generated lock. The pull request must pass the regular test, security, license, and SBOM workflows before merge.

## Install the application

After the hash lock has been merged, use:

```bash
python -m pip install --require-hashes -r requirements-lock.txt
```

`requirements.txt` remains the human-readable, version-pinned compatibility list used by the existing audit/inventory workflows until all consumers have been migrated. It is not a substitute for the hash lock.

## Scope

The lock targets Python 3.12 and includes hashes published for the resolved distributions. Validate installation on both Windows and Linux. Development-only tools (coverage, Bandit, pip-audit, pip-licenses, CycloneDX) remain isolated from the application runtime lock unless intentionally reviewed and added.
