"""Enforce complete bilingual Markdown coverage and changelog discipline."""
from __future__ import annotations

import os
import re
import subprocess
import sys
from pathlib import Path
from urllib.parse import urlsplit

ROOT = Path(__file__).resolve().parents[1]
REQUIRED_PAIRS = (
    ("README.md", "README_FA.md"),
    ("ROADMAP.md", "ROADMAP_FA.md"),
    ("CHANGELOG.md", "CHANGELOG_FA.md"),
    ("docs/DOCUMENTATION_POLICY.md", "docs/DOCUMENTATION_POLICY_FA.md"),
)
IGNORED_DIRECTORIES = {
    ".git", ".venv", "venv", "__pycache__", "node_modules", "dist", "build"
}


def is_ignored_path(path: Path) -> bool:
    return any(
        part in IGNORED_DIRECTORIES or part.startswith(".venv-")
        for part in path.parts
    )


FUNCTIONAL_SUFFIXES = {
    ".py", ".html", ".htm", ".js", ".css", ".bat", ".cmd", ".ps1",
    ".yml", ".yaml", ".toml", ".ini", ".cfg", ".txt",
}
FUNCTIONAL_NAMES = {
    "requirements.in", "requirements-lock.txt", "pyproject.toml",
    "Pipfile", "Dockerfile", "Makefile",
}


def fail(message: str) -> None:
    print(f"Documentation check failed: {message}", file=sys.stderr)
    raise SystemExit(1)


def changed_files() -> set[str]:
    base_ref = os.environ.get("GITHUB_BASE_REF")
    if not base_ref:
        return set()
    subprocess.run(
        ["git", "fetch", "--no-tags", "origin", base_ref],
        cwd=ROOT,
        check=True,
        stdout=subprocess.DEVNULL,
    )
    result = subprocess.run(
        ["git", "diff", "--name-only", f"origin/{base_ref}...HEAD"],
        cwd=ROOT,
        check=True,
        capture_output=True,
        text=True,
    )
    return {line.strip().replace("\\", "/") for line in result.stdout.splitlines() if line.strip()}


def document_pairs() -> set[tuple[str, str]]:
    pairs: set[tuple[str, str]] = set()
    for candidate in ROOT.rglob("*.md"):
        if is_ignored_path(candidate):
            continue
        relative = candidate.relative_to(ROOT).as_posix()
        if candidate.stem.endswith("_FA"):
            english = candidate.with_name(candidate.stem[:-3] + candidate.suffix)
            if not english.is_file():
                fail(f"Persian document is missing its English counterpart: {relative} -> {english.relative_to(ROOT).as_posix()}")
            pairs.add((english.relative_to(ROOT).as_posix(), relative))
        else:
            persian = candidate.with_name(candidate.stem + "_FA" + candidate.suffix)
            if not persian.is_file():
                fail(f"English document is missing its Persian counterpart: {relative} -> {persian.relative_to(ROOT).as_posix()}")
            pairs.add((relative, persian.relative_to(ROOT).as_posix()))
    return pairs


def validate_screenshot_references() -> None:
    image_pattern = re.compile(r"!\[[^\]]*\]\(([^)]+)\)")
    for candidate in ROOT.rglob("*.md"):
        if is_ignored_path(candidate):
            continue
        document = candidate.read_text(encoding="utf-8")
        expected_suffix = "-fa" if candidate.stem.endswith("_FA") else "-en"
        for raw_target in image_pattern.findall(document):
            target = raw_target.strip().split()[0].strip("<>")
            parsed = urlsplit(target)
            if parsed.scheme or parsed.netloc:
                continue
            if "docs/screenshots/" not in parsed.path:
                continue
            image_path = ROOT / parsed.path
            if not image_path.is_file():
                fail(f"referenced screenshot does not exist: {candidate.relative_to(ROOT).as_posix()} -> {parsed.path}")
            if not image_path.stem.endswith(expected_suffix):
                fail(f"screenshot locale mismatch: {candidate.relative_to(ROOT).as_posix()} must use an image ending in {expected_suffix}: {parsed.path}")


def is_functional(path: str) -> bool:
    name = Path(path).name
    return name in FUNCTIONAL_NAMES or Path(path).suffix.lower() in FUNCTIONAL_SUFFIXES


def is_pure_github_actions_pin_update(changed: set[str]) -> bool:
    """Return True only when workflow changes replace existing action SHAs."""
    workflow_path = re.compile(r"^\.github/workflows/[^/]+\.(?:yml|yaml)$")
    action_change = re.compile(
        r"([+-])\s*uses:\s*"
        r"([A-Za-z0-9_.-]+/[A-Za-z0-9_./-]+)"
        r"@([0-9a-f]{40})(?:\s+#.*)?"
    )

    if not changed or not all(workflow_path.fullmatch(path) for path in changed):
        return False

    base_ref = os.environ.get("GITHUB_BASE_REF")
    if not base_ref:
        return False

    result = subprocess.run(
        [
            "git", "diff", "--unified=0",
            f"origin/{base_ref}...HEAD", "--", *sorted(changed),
        ],
        cwd=ROOT,
        check=True,
        capture_output=True,
        text=True,
    )

    removed = []
    added = []

    for line in result.stdout.splitlines():
        if line.startswith(("diff --git ", "index ", "--- ", "+++ ", "@@ ")):
            continue

        if not line.startswith(("+", "-")):
            continue

        match = action_change.fullmatch(line)
        if not match:
            return False

        operation, action, sha = match.groups()
        entry = (action, sha)

        if operation == "-":
            removed.append(entry)
        else:
            added.append(entry)

    if not removed or len(removed) != len(added):
        return False

    removed_actions = sorted(action for action, _ in removed)
    added_actions = sorted(action for action, _ in added)

    if removed_actions != added_actions:
        return False

    return sorted(removed) != sorted(added)


def main() -> None:
    pairs = document_pairs()
    validate_screenshot_references()
    for english, persian in REQUIRED_PAIRS:
        if not (ROOT / english).is_file():
            fail(f"required English document is missing: {english}")
        if not (ROOT / persian).is_file():
            fail(f"required Persian document is missing: {persian}")

    en_text = (ROOT / "CHANGELOG.md").read_text(encoding="utf-8")
    fa_text = (ROOT / "CHANGELOG_FA.md").read_text(encoding="utf-8")
    en_dates = set(re.findall(r"^## (\d{4}-\d{2}-\d{2})$", en_text, re.M))
    fa_dates = set(re.findall(r"^## (\d{4}-\d{2}-\d{2})$", fa_text, re.M))
    if not en_dates or en_dates != fa_dates:
        fail("CHANGELOG.md and CHANGELOG_FA.md must contain matching dated headings")

    changed = changed_files()
    if not changed:
        print(f"Bilingual documentation integrity check passed; verified {len(pairs)} Markdown pairs and localized screenshot references (no PR diff supplied).")
        return

    for english, persian in pairs:
        if english in changed and persian not in changed:
            fail(f"{english} changed without its Persian counterpart {persian}")
        if persian in changed and english not in changed:
            fail(f"{persian} changed without its English counterpart {english}")

    if is_pure_github_actions_pin_update(changed):
        print(
            "Pure GitHub Actions SHA-pin updates detected; "
            "changelog entries are not required for this change."
        )
    else:
        functional_changes = sorted(path for path in changed if is_functional(path))
        if functional_changes:
            for changelog in ("CHANGELOG.md", "CHANGELOG_FA.md"):
                if changelog not in changed:
                    fail(f"functional/infrastructure changes require updating {changelog}")
            print("Functional/infrastructure changes include both changelog updates.")

    print(f"Bilingual documentation check passed; inspected {len(changed)} changed paths and {len(pairs)} Markdown pairs.")


if __name__ == "__main__":
    main()
