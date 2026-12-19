#!/usr/bin/env python3
"""Prepare a controlled LabManager runtime-baseline migration."""
from __future__ import annotations
import re
import sys
from pathlib import Path

if len(sys.argv) != 2:
    raise SystemExit("Usage: migrate_python_baseline.py MAJOR.MINOR.PATCH")
target = sys.argv[1]
if not re.fullmatch(r"3\.\d{1,2}\.\d+", target):
    raise SystemExit(f"Refusing invalid Python version: {target}")
version_file = Path(".python-version")
current = version_file.read_text(encoding="utf-8").strip()
if not re.fullmatch(r"3\.\d{1,2}\.\d+", current):
    raise SystemExit(f"Invalid current .python-version: {current}")
if current == target:
    print(f"Python baseline already {target}; nothing to migrate.")
    raise SystemExit(0)

current_minor = ".".join(current.split(".")[:2])
target_minor = ".".join(target.split(".")[:2])
paths = [
    "README.md", "README_FA.md", "ROADMAP.md", "ROADMAP_FA.md", "run.bat",
    "docs/DEPENDENCY_LOCKING.md", "docs/DEPENDENCY_LOCKING_FA.md",
    "docs/WINDOWS_OPERATIONS.md", "docs/WINDOWS_OPERATIONS_FA.md",
    ".github/workflows/tests.yml", ".github/workflows/security.yml",
    ".github/workflows/sbom.yml", ".github/workflows/license-compliance.yml",
    ".github/workflows/windows-compatibility.yml",
    ".github/workflows/refresh-dependency-lock.yml",
    ".github/workflows/localized-screenshots.yml",
]
changed = []
if current_minor != target_minor:
    for name in paths:
        path = Path(name)
        text = path.read_text(encoding="utf-8")
        updated, count = re.subn(
            r"(?<![0-9.])" + re.escape(current_minor) + r"(?![0-9.])",
            target_minor,
            text,
        )
        if count:
            path.write_text(updated, encoding="utf-8", newline="\n")
            changed.append(f"{name}: {count} replacement(s)")
version_file.write_text(target + "\n", encoding="utf-8", newline="\n")

from datetime import date
today = date.today().isoformat()
en_path, fa_path = Path("CHANGELOG.md"), Path("CHANGELOG_FA.md")
en, fa = en_path.read_text(encoding="utf-8"), fa_path.read_text(encoding="utf-8")
if f"Python {target}" not in en:
    en_path.write_text(en + f"\n## {today} — Python runtime baseline\n\n- Prepared an automated migration from Python {current} to {target}; dependency hashes are regenerated and cross-platform tests are required before merge.\n", encoding="utf-8", newline="\n")
if f"Python {target}" not in fa:
    fa_path.write_text(fa + f"\n## {today} — مهاجرت نسخهٔ پایهٔ Python\n\n- مهاجرت خودکار نسخهٔ پایه از Python {current} به {target} آماده شد؛ هش وابستگی‌ها بازتولید می‌شود و ادغام منوط به موفقیت آزمون‌های چندسکویی است.\n", encoding="utf-8", newline="\n")
print(f"Prepared Python {current} -> {target}")
for item in changed:
    print(item)
