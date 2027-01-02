"""README block splicing, project rendering, and README integrity validation."""
from __future__ import annotations

import re
from pathlib import Path

FORBIDDEN_BLOCKS = ("recent-repositories", "recent-activity")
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
    """Render clean, factual Markdown cards for the configured featured projects."""
    blocks = []
    for index, p in enumerate(projects, start=1):
        owner = p.get("owner") or user
        code = repo_url(user, p["repo"], owner=owner)
        live_link = (p.get("live") or "").strip()
        is_live = bool(live_link) and live_link.rstrip("/") in live_urls
        links = [f"[Repository]({code})"]
        if is_live:
            links.append(f"[Live Demo]({live_link})")
        links.append(f"[Architecture](docs/PROJECTS.md#{p['key']})")

        stack = ", ".join(p.get("tech", []))
        role_note = f" · _{cell(p['role'])}_" if p.get("role") else ""
        lines = [
            f"### {index}. {cell(p['name'])}{role_note}",
            "",
            f"{cell(p['tagline'])}",
            "",
            f"**Stack:** {stack}  ",
            f"**Links:** {' · '.join(links)}",
        ]
        highlights = p.get("highlights") or []
        if highlights:
            lines.append("")
            for item in highlights:
                lines.append(f"- {item}")
        blocks.append("\n".join(lines))
    return "\n\n".join(blocks)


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
    if "## recent repositories" in lower or "## recent activity" in lower:
        errors.append("Forbidden recent repositories/activity heading present in README.md")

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

    if projects is not None:
        for p in projects:
            expected_url = repo_url(user, p["repo"], owner=p.get("owner"))
            if p["name"] not in text:
                errors.append(f"Missing featured project title in README.md: {p['name']}")
            if expected_url not in text:
                errors.append(f"Missing featured project URL in README.md: {expected_url}")

    return errors
