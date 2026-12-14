# Reproducible Python dependency locking

LabManager keeps direct runtime dependencies in `requirements.in` and a fully resolved, hash-verified lock in `requirements-lock.txt`.

## Refresh the lock

Use Python 3.15 in a clean virtual environment and the reviewed lock generator:

```bash
python -m pip install pip-tools==7.7.0
pip-compile --resolver=backtracking --generate-hashes --allow-unsafe --strip-extras --output-file=requirements-lock.txt requirements.in
python -m pip install --require-hashes -r requirements-lock.txt
```

Review every version change, transitive dependency, and generated SHA-256 hash before merging. Do not edit hashes manually. The repository workflow `Refresh dependency hash lock` generates and commits an updated lock on the dedicated automation branch. On pull requests it regenerates the lock and fails if the committed file is stale; it does not silently push changes to a pull-request branch. The generated lock is then installed with mandatory hashes and the application tests run on Ubuntu and Windows. The regular Tests, Security (pip-audit), License Compliance, and SBOM workflows also consume this same runtime lock. The license inventory inspects only the locked runtime environment; its reporting tool is installed separately. The pull request must also pass these workflows and CodeQL before merge.

## Install the application

The hash lock is committed on `main`. Install with:

```bash
python -m pip install --require-hashes -r requirements-lock.txt
```

`requirements.txt` remains the human-readable, version-pinned compatibility list used by the existing audit/inventory workflows until all consumers have been migrated. It is not a substitute for the hash lock.

## Scope

The lock targets Python 3.15 and includes hashes published for the resolved distributions. Complete Python 3.15 installation and test validation on both Windows and Linux in CI before considering the migration complete. Development-only tools (coverage, Bandit, pip-audit, pip-licenses, CycloneDX) remain isolated from the application runtime lock unless intentionally reviewed and added.
