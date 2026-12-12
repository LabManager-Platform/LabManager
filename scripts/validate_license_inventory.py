"""Fail when the generated Python dependency license inventory is incomplete."""

from __future__ import annotations

import json
import sys
from pathlib import Path

inventory = Path(sys.argv[1] if len(sys.argv) > 1 else "dependency-licenses.json")

try:
    packages = json.loads(inventory.read_text(encoding="utf-8"))
except (OSError, json.JSONDecodeError) as exc:
    raise SystemExit(f"Cannot read license inventory: {exc}") from exc

if not isinstance(packages, list) or not packages:
    raise SystemExit("License inventory is empty or has an unexpected format.")

problems: list[str] = []
for package in packages:
    if not isinstance(package, dict):
        problems.append("Invalid package record")
        continue
    name = package.get("Name") or package.get("name") or "<unnamed>"
    license_name = package.get("License") or package.get("license")
    normalized = str(license_name or "").strip().lower()
    if not normalized or normalized in {"unknown", "unknown license", "n/a", "none"}:
        problems.append(f"{name}: missing or unknown license metadata")

if problems:
    print("Dependency license metadata requires review:")
    for problem in problems:
        print(f"- {problem}")
    raise SystemExit(1)

print(f"Validated license metadata for {len(packages)} installed packages.")
print("This check verifies metadata completeness only; it does not determine legal compatibility.")
