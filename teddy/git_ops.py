"""Git automation helpers: attribution checks and deterministic conventional commit messages."""
from __future__ import annotations

import subprocess
from pathlib import Path

EXPECTED_AUTHOR_NAME = "Vivek Kumar"
EXPECTED_AUTHOR_EMAIL = "185585908+vivektyagi05@users.noreply.github.com"


def check_attribution(name: str, email: str) -> list[str]:
    """Ensure automated commits use Vivek's verified GitHub account-specific identity."""
    errors: list[str] = []
    clean_name = (name or "").strip()
    clean_email = (email or "").strip().lower()
    if not clean_name or "bot" in clean_name.lower():
        errors.append(f"Invalid commit author name: {clean_name!r}")
    if clean_email != EXPECTED_AUTHOR_EMAIL:
        errors.append(
            f"Commit email {clean_email!r} does not match verified account noreply {EXPECTED_AUTHOR_EMAIL!r}"
        )
    return errors


def classify_commit_message(changed_files: list[str]) -> str:
    """Derive a concise conventional commit message from the actual staged file paths."""
    paths = {Path(p).as_posix() for p in changed_files if p.strip()}
    if not paths:
        raise ValueError("Cannot generate commit message with no changed files")
    if "data/guestbook.json" in paths:
        return "chore(guestbook): add verified visitor signature"
    if paths <= {"README.md", "docs/PROJECTS.md"}:
        return "docs(profile): update portfolio and project documentation"
    if any(p.startswith("teddy/") or p.startswith("tests/") for p in paths):
        return "fix(teddy): update automation engine and tests"
    if "docs/REPO_HEALTH.md" in paths or "data/state.json" in paths:
        if "README.md" in paths:
            return "chore(teddy): refresh repository intelligence and profile"
        return "chore(patrol): record verified state or health transition"
    return "chore(repo): update tracked automation outputs"


def staged_files(root: Path | None = None) -> list[str]:
    res = subprocess.run(
        ["git", "diff", "--cached", "--name-only"],
        cwd=str(root) if root else None,
        capture_output=True,
        text=True,
        check=True,
    )
    return [line.strip() for line in res.stdout.splitlines() if line.strip()]
