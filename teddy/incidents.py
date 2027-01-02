"""Failure learning system: structured incident validation and Markdown rendering."""
from __future__ import annotations

from pathlib import Path

REQUIRED_KEYS = ("id", "date", "failure", "root_cause", "impact", "resolution", "regression_test", "status")


def validate_incidents(records: list[dict]) -> list[str]:
    errors: list[str] = []
    if not isinstance(records, list):
        return ["Incidents file must contain a JSON list"]
    seen: set[str] = set()
    for item in records:
        if not isinstance(item, dict):
            errors.append("Incident record must be an object")
            continue
        for key in REQUIRED_KEYS:
            if not item.get(key):
                errors.append(f"Incident {item.get('id')!r} missing required field: {key}")
        inc_id = item.get("id")
        if inc_id:
            if inc_id in seen:
                errors.append(f"Duplicate incident id: {inc_id}")
            seen.add(inc_id)
    return errors


def render_incidents_md(records: list[dict]) -> str:
    lines = [
        "# Incident & Failure Learning Log",
        "",
        "_Structured postmortems of real failures observed in this repository, paired with root causes and regression tests._",
        "",
    ]
    for item in records:
        lines += [
            f"## {item['id']}: {item['failure']} ({item['status']})",
            "",
            f"- **Date:** {item['date']}",
            f"- **Root cause:** {item['root_cause']}",
            f"- **Impact:** {item['impact']}",
            f"- **Resolution:** {item['resolution']}",
            f"- **Regression test:** `{item['regression_test']}`",
            "",
        ]
    return "\n".join(lines).rstrip() + "\n"


def sync_incidents_doc(root: Path, records: list[dict]) -> str:
    errors = validate_incidents(records)
    if errors:
        raise ValueError("Incident validation failed: " + "; ".join(errors))
    return render_incidents_md(records)
