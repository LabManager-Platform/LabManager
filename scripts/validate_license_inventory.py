"""Validate dependency license metadata, applying version-pinned human-reviewed evidence."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from urllib.parse import urlparse


def load_json(path: Path):
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        raise SystemExit(f"Cannot read {path}: {exc}") from exc


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("inventory", nargs="?", type=Path, default=Path("dependency-licenses.json"))
    parser.add_argument("--overrides", type=Path, default=Path("config/license-overrides.json"))
    parser.add_argument("--output", type=Path, default=Path("dependency-licenses-reviewed.json"))
    args = parser.parse_args()

    packages = load_json(args.inventory)
    overrides = load_json(args.overrides)
    if not isinstance(packages, list) or not packages:
        raise SystemExit("License inventory is empty or has an unexpected format.")
    if not isinstance(overrides, dict):
        raise SystemExit("License overrides must be a JSON object.")

    problems: list[str] = []
    used_overrides: set[str] = set()
    reviewed: list[dict] = []

    for package in packages:
        if not isinstance(package, dict):
            problems.append("Invalid package record")
            continue

        name = str(package.get("Name") or package.get("name") or "").strip()
        version = str(package.get("Version") or package.get("version") or "").strip()
        if not name or not version:
            problems.append(f"Package record missing name or version: {package!r}")
            continue

        record = dict(package)
        license_name = str(package.get("License") or package.get("license") or "").strip()
        normalized = license_name.lower()
        if not normalized or normalized in {"unknown", "unknown license", "n/a", "none"}:
            override = overrides.get(name)
            if not isinstance(override, dict):
                problems.append(f"{name} {version}: missing/unknown license and no reviewed override")
                continue

            expected_version = str(override.get("version", "")).strip()
            spdx_id = str(override.get("spdx_license", "")).strip()
            source = str(override.get("source", "")).strip()
            parsed_source = urlparse(source)
            if expected_version != version:
                problems.append(
                    f"{name} {version}: override is pinned to {expected_version or '<missing version>'}"
                )
                continue
            if not spdx_id or not source or parsed_source.scheme != "https" or not parsed_source.netloc:
                problems.append(f"{name} {version}: override requires an SPDX identifier and HTTPS source")
                continue

            record["License"] = spdx_id
            record["LicenseReview"] = "human-reviewed-version-pinned-override"
            record["LicenseSource"] = source
            used_overrides.add(name)
            print(f"Reviewed override: {name} {version} -> {spdx_id} ({source})")
        else:
            record["LicenseReview"] = "package-metadata"
        reviewed.append(record)

    unused = sorted(set(overrides) - used_overrides)
    if unused:
        print("Notice: overrides not used by this environment: " + ", ".join(unused))

    if problems:
        print("Dependency license metadata requires review:")
        for problem in problems:
            print(f"- {problem}")
        return 1

    args.output.write_text(json.dumps(reviewed, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"Validated license metadata for {len(reviewed)} installed packages.")
    print(f"Reviewed inventory written to {args.output}.")
    print("This check verifies metadata and recorded evidence only; it does not determine legal compatibility.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
