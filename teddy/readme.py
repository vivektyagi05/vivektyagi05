"""README block splicing and the markdown for the auto-generated sections."""
from __future__ import annotations

import re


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


def repo_url(user, repo):
    return f"https://github.com/{user}/{repo}"


def markdown_text(value):
    """Keep API-sourced text on one line and neutralise Markdown/HTML syntax."""
    value = cell(value)
    value = re.sub(r"https?://\S+|www\.\S+", "", value, flags=re.IGNORECASE)
    for char in ("\\", "`", "*", "_", "[", "]", "<", ">", "!", "#", "(", ")"):
        value = value.replace(char, "")
    return " ".join(value.split())


def render_projects(user, projects, live_urls):
    """Two-column grid of clickable cards. A card links to the live app only while Teddy has verified it."""
    cells = []
    for p in projects:
        code = repo_url(user, p["repo"])
        live = p.get("live", "").rstrip("/") in live_urls and bool(p.get("live"))
        target = p["live"] if live else code
        links = [f'<a href="{code}">Code</a>']
        if live:
            links.append(f'<a href="{p["live"]}">Live demo</a>')
        links.append(f'<a href="docs/PROJECTS.md#{p["key"]}">Architecture</a>')
        cells.append(f'<td width="50%" valign="top"><a href="{target}"><img src="assets/live/cards/{p["key"]}.svg" width="100%" alt="{p["name"]}: {p["tagline"]}" /></a><br/>'
                     f'<sub>{" · ".join(links)}</sub></td>')
    rows = ["<tr>" + "".join(cells[i:i + 2]) + "</tr>" for i in range(0, len(cells), 2)]
    return "<table>\n" + "\n".join(rows) + "\n</table>"


def spotlight(projects, week):
    return projects[week % len(projects)] if projects else None


def render_spotlight(user, project, live):
    if not project:
        return ""
    links = f"[Code]({repo_url(user, project['repo'])})" + (f" · [Live demo]({project['live']})" if live else "")
    return f"> ⭐ **Project of the week: {project['name']}.** {project['tagline']} {links}"


def render_lessons(lessons, limit=3):
    if not lessons:
        return ""
    out = ["### Lessons I wrote down", "",
           "| Date | Project | The bug | Root cause | Lesson |", "|---|---|---|---|---|"]
    for item in list(reversed(lessons))[:limit]:
        out.append(f"| {cell(item['date'])} | {cell(item.get('project')) or '-'} | {cell(item['bug'])} | {cell(item['root_cause'])} | **{cell(item['lesson'])}** |")
    return "\n".join(out)


def render_guestbook(entries, limit=5):
    if not entries:
        return "_No signatures yet. Be the first to make Teddy smile 🧸_"
    out = ["| Visitor | Message | Date |", "|---|---|---|"]
    for e in list(reversed(entries))[:limit]:
        out.append(f"| 🧸 **{cell(e['name'])}** · [{e['login']}](https://github.com/{e['login']}) | {cell(e['message'])} | {e['date']} |")
    return "\n".join(out)


def render_recent_repositories(user, repos, aliases=None, limit=5):
    """Compact repository feed based only on GitHub's pushed_at metadata."""
    aliases = aliases or {}
    rows = []
    for repo in repos[:limit]:
        name = aliases.get(repo["name"], repo["name"].replace("-", " ").replace("_", " "))
        pushed = (repo.get("pushed_at") or "")[:10]
        language = cell(repo.get("language") or "") or "—"
        description = markdown_text(repo.get("description") or "")
        if len(description) > 100:
            description = description[:97] + "..."
        rows.append(f'| [{cell(name)}]({repo_url(user, repo["name"])}) | {language} | {pushed or "—"} | {description or "No description yet"} |')
    if not rows:
        return "_No repository push activity is available from the latest GitHub API snapshot._"
    return "| Repository | Primary language | Last push (UTC) | Description |\n|---|---|---|---|\n" + "\n".join(rows)


def render_recent_activity(user, events, limit=5):
    """Render recent public pushes only when GitHub event payloads provide real evidence."""
    rows = []
    for event in (events or {}).get("recent_pushes", [])[:limit]:
        repo = cell(event.get("repo") or "")
        if not repo or "/" not in repo:
            continue
        short = repo.split("/", 1)[-1]
        message = markdown_text(event.get("message") or "Push event") or "Push event"
        if len(message) > 100:
            message = message[:97] + "..."
        date = cell((event.get("at") or "")[:10]) or "—"
        count = max(0, int(event.get("commit_count") or 0))
        rows.append(f'| [{cell(short)}](https://github.com/{repo}) | {date} | {count} | {message} |')
    if not rows:
        return "_No recent public push events were returned by GitHub._"
    return "| Repository | Date (UTC) | Commits in event | Latest event message |\n|---|---|---:|---|\n" + "\n".join(rows)
