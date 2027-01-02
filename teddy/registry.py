"""Project Evidence Registry: canonical metadata and verifiable source-code pointers."""
from __future__ import annotations

from urllib.parse import urlsplit

REQUIRED_FIELDS = ("key", "name", "repository", "stack", "evidence", "limitations")


def validate_registry(registry: dict, cfg: dict) -> list[str]:
    """Validate registry completeness and 1-to-1 alignment with configured featured projects."""
    errors: list[str] = []
    if not isinstance(registry, dict):
        return ["Registry must be a JSON object"]
    entries = registry.get("projects")
    if not isinstance(entries, list):
        return ["Registry missing 'projects' list"]

    cfg_projects = cfg.get("projects", [])
    cfg_by_key = {p["key"]: p for p in cfg_projects if p.get("key")}
    seen: set[str] = set()

    for item in entries:
        for field in REQUIRED_FIELDS:
            if not item.get(field):
                errors.append(f"Registry entry {item.get('key')!r} missing required field: {field}")
        key = item.get("key")
        if not key:
            continue
        if key in seen:
            errors.append(f"Duplicate registry project key: {key}")
        seen.add(key)

        repo_url = item.get("repository", "")
        parsed = urlsplit(repo_url)
        if parsed.scheme != "https" or parsed.netloc.lower() != "github.com":
            errors.append(f"Registry entry {key!r} has non-GitHub URL: {repo_url}")

        if key in cfg_by_key:
            p = cfg_by_key[key]
            owner = p.get("owner") or cfg.get("user", "")
            expected_url = f"https://github.com/{owner}/{p['repo']}"
            if repo_url.rstrip("/") != expected_url.rstrip("/"):
                errors.append(f"Registry URL mismatch for {key}: {repo_url} != {expected_url}")

    missing_keys = set(cfg_by_key) - seen
    extra_keys = seen - set(cfg_by_key)
    if missing_keys:
        errors.append(f"Registry missing configured projects: {sorted(missing_keys)}")
    if extra_keys:
        errors.append(f"Registry has unconfigured projects: {sorted(extra_keys)}")

    return errors
