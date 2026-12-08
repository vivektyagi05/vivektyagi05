"""README block splicing and the markdown for the auto-generated sections."""
from __future__ import annotations

import re

from .util import parse_iso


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


def render_logbook(repos, exclude=(), limit=5):
    skip = {x.lower() for x in exclude}
    rows = [r for r in repos if not r.get("fork") and r["name"].lower() not in skip and r.get("pushed_at")]
    rows.sort(key=lambda r: r["pushed_at"], reverse=True)
    rows = rows[:limit]
    if not rows:
        return "_Teddy is still waiting for the first entry..._"
    out = ["| Repo | What it is | Language | Last push |", "|---|---|---|---|"]
    for r in rows:
        when = parse_iso(r["pushed_at"]).strftime("%d %b %Y")
        out.append(f"| [**{cell(r['name'])}**]({r['html_url']}) | {cell(r.get('description')) or '-'} | {r.get('language') or '-'} | {when} |")
    return "\n".join(out)


def render_lessons(lessons, limit=3):
    if not lessons:
        return ""
    out = ["### 🧠 Lessons Teddy wrote down", "",
           "> Every fixed bug ends with one honest sentence. Added with `python -m teddy lesson`.", "",
           "| Date | Project | The bug | Root cause | Lesson |", "|---|---|---|---|---|"]
    for item in list(reversed(lessons))[:limit]:
        out.append(f"| {cell(item['date'])} | {cell(item.get('project')) or '-'} | {cell(item['bug'])} | {cell(item['root_cause'])} | **{cell(item['lesson'])}** |")
    return "\n".join(out)


def render_guestbook(entries, limit=8):
    if not entries:
        return "_No signatures yet. Be the first to make Teddy smile 🧸_"
    out = ["| Visitor | Message | Date |", "|---|---|---|"]
    for e in list(reversed(entries))[:limit]:
        out.append(f"| 🧸 **{cell(e['name'])}** · [{e['login']}](https://github.com/{e['login']}) | {cell(e['message'])} | {e['date']} |")
    return "\n".join(out)
