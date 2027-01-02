"""README block splicing, Teddy Engine block rendering, and README integrity validation."""
from __future__ import annotations

import re
from pathlib import Path

FORBIDDEN_BLOCKS = ("recent-repositories", "recent-activity", "projects", "spotlight")
FORBIDDEN_HEADINGS = (
    "## recent repositories",
    "## recent activity",
    "## featured projects",
    "## featured systems",
    "## engineering stack",
    "## about me",
    "## education",
    "## relevant certifications",
    "## experience",
)
FORBIDDEN_TERMS = (
    "medicore",
    "crowdsense",
    "ai generator",
    "ai_generator",
    "collab-x",
    "cgpa",
    "img.shields.io",
    "assets/live/stack.svg",
    "assets/live/cards/",
    "assets/live/dashboard.svg",
)
MARKER_RE = re.compile(r"<!--\s*teddy:([a-z0-9-]+):(start|end)\s*-->")
MD_LINK_RE = re.compile(r"\[[^\]]*\]\(([^)#\s]+)(?:#[^)\s]*)?\)")
HTML_SRC_RE = re.compile(r'(?:src|href)="([^"#\s]+)(?:#[^"]*)?"')


def markers(name):
    return f"<!-- teddy:{name}:start -->", f"<!-- teddy:{name}:end -->"


def replace_block(text, name, content):
    start, end = markers(name)
    pattern = re.compile(re.escape(start) + r".*?" + re.escape(end), re.S)
    if not pattern.search(text):
        return text
    body = content.strip()
    block = f"{start}\n{body}\n{end}" if body else f"{start}\n{end}"
    return pattern.sub(lambda _m: block, text, count=1)


def cell(text):
    return (text or "").replace("|", "/").replace("\r", " ").replace("\n", " ").strip()


def repo_url(user, repo, owner=None):
    return f"https://github.com/{owner or user}/{repo}"


def render_projects(user, projects, live_urls=()):
    """Retained helper for internal/test rendering; not embedded in public README."""
    cells = []
    for p in projects:
        owner = p.get("owner") or user
        code = repo_url(user, p["repo"], owner=owner)
        live_link = (p.get("live") or "").strip()
        is_live = bool(live_link) and live_link.rstrip("/") in live_urls
        target = live_link if is_live else code
        links = [f'<a href="{code}">Repository</a>']
        if is_live:
            links.append(f'<a href="{live_link}">Live demo</a>')
        links.append(f'<a href="docs/PROJECTS.md#{p["key"]}">Architecture</a>')
        if p.get("adr"):
            links.append(f'<a href="{p["adr"]}">ADR</a>')
        cells.append(
            f'<td width="50%" valign="top">'
            f'<a href="{target}"><img src="assets/live/cards/{p["key"]}.svg" width="100%" alt="{cell(p["name"])}: {cell(p["tagline"])}" /></a>'
            f'<br/><sub>{" · ".join(links)}</sub></td>'
        )
    rows = ["<tr>" + "".join(cells[i:i + 2]) + "</tr>" for i in range(0, len(cells), 2)]
    return "<table>\n" + "\n".join(rows) + "\n</table>"


def render_engine_section(
    reliability: dict,
    fresh_count: int,
    total_sources: int,
    verified_count: int,
    total_projects: int,
) -> str:
    """Render the compact Teddy Engine visual plus honest telemetry and documentation links."""
    status_parts = []
    if reliability.get("up"):
        status_parts.append(f"{reliability['up']} up")
    if reliability.get("degraded"):
        status_parts.append(f"{reliability['degraded']} degraded")
    if reliability.get("down"):
        status_parts.append(f"{reliability['down']} down")
    if reliability.get("unmonitored"):
        status_parts.append(f"{reliability['unmonitored']} pending")
    patrol_summary = ", ".join(status_parts) if status_parts else "unverified"
    confidence = reliability.get("confidence", "unverified")
    freshness = f"{fresh_count}/{total_sources} fresh" if total_sources else "offline"

    return (
        '<img src="assets/live/teddy-live.svg" width="100%" alt="Teddy Engine telemetry summary card." />\n\n'
        f"**Telemetry:** Patrol `{patrol_summary}` (confidence: `{confidence}`) · "
        f"Sources `{freshness}` · Registry `{verified_count}/{total_projects} verified`\n\n"
        "[System Architecture](docs/TEDDY_SYSTEM.md) · "
        "[Evidence Registry](data/registry.json) · "
        "[Live Status](assets/live/patrol.svg) · "
        "[Architecture Decision Records](docs/adr/README.md) · "
        "[Incident Reports](docs/INCIDENTS.md) · "
        "[Engineering Experiments](docs/experiments/README.md)"
    )


def spotlight(projects, week):
    return projects[week % len(projects)] if projects else None


def render_spotlight(user, project, live):
    if not project:
        return ""
    code = repo_url(user, project["repo"], owner=project.get("owner"))
    links = f"[Code]({code})" + (f" · [Live demo]({project['live']})" if live else "")
    return f"> **Project of the week: {project['name']}.** {project['tagline']} {links}"


def render_lessons(lessons, limit=3):
    if not lessons:
        return ""
    out = [
        "### Lessons I wrote down",
        "",
        "| Date | Project | The bug | Root cause | Lesson |",
        "|---|---|---|---|---|",
    ]
    for item in list(reversed(lessons))[:limit]:
        out.append(
            f"| {cell(item['date'])} | {cell(item.get('project')) or '-'} | "
            f"{cell(item['bug'])} | {cell(item['root_cause'])} | **{cell(item['lesson'])}** |"
        )
    return "\n".join(out)


def render_guestbook(entries, limit=5):
    if not entries:
        return "_No signatures yet._"
    out = ["| Visitor | Message | Date |", "|---|---|---|"]
    for e in list(reversed(entries))[:limit]:
        out.append(
            f"| **{cell(e['name'])}** · [{e['login']}](https://github.com/{e['login']}) | "
            f"{cell(e['message'])} | {e['date']} |"
        )
    return "\n".join(out)


def validate_readme_integrity(root: Path, text: str, projects=None, user="vivektyagi05") -> list[str]:
    """Return a list of integrity errors in README.md (empty list means valid)."""
    errors: list[str] = []
    lower = text.lower()

    for forbidden in FORBIDDEN_BLOCKS:
        if f"teddy:{forbidden}:" in lower:
            errors.append(f"Forbidden marker block present: {forbidden}")
    for heading in FORBIDDEN_HEADINGS:
        if heading in lower:
            errors.append(f"Forbidden heading present in README.md: {heading}")
    for term in FORBIDDEN_TERMS:
        if term in lower:
            errors.append(f"Forbidden term or oversized asset reference in README.md: {term}")

    if projects:
        for p in projects:
            if p.get("name", "").lower() in lower or p.get("repo", "").lower() in lower:
                errors.append(f"Monitored project name/repo must not appear in README.md: {p['name']}")

    seen_starts: dict[str, int] = {}
    seen_ends: dict[str, int] = {}
    for name, kind in MARKER_RE.findall(text):
        target = seen_starts if kind == "start" else seen_ends
        target[name] = target.get(name, 0) + 1
    for name in sorted(set(seen_starts) | set(seen_ends)):
        if seen_starts.get(name, 0) != 1 or seen_ends.get(name, 0) != 1:
            errors.append(f"Unbalanced or duplicate marker block '{name}'")
        else:
            s_idx = text.index(f"<!-- teddy:{name}:start -->")
            e_idx = text.index(f"<!-- teddy:{name}:end -->")
            if e_idx < s_idx:
                errors.append(f"Reversed marker block '{name}'")

    headings = [line.strip().lower() for line in text.splitlines() if line.startswith("## ")]
    if len(headings) != len(set(headings)):
        errors.append("Duplicate level-2 headings detected in README.md")

    for target in set(MD_LINK_RE.findall(text) + HTML_SRC_RE.findall(text)):
        if target.startswith(("http://", "https://", "mailto:")):
            continue
        resolved = (root / target).resolve()
        try:
            resolved.relative_to(root.resolve())
        except ValueError:
            errors.append(f"Local README reference escapes repository root: {target}")
            continue
        if not resolved.exists():
            errors.append(f"Broken local README link or asset: {target}")

    return errors
