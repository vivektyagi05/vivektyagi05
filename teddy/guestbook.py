"""Visitor guestbook: a GitHub issue form goes in, a sanitised README row comes out.

Security model: issue text is untrusted. It is never put into a shell, never rendered as markdown/HTML,
and is reduced to letters, numbers, emoji and a few punctuation marks before it is stored.
"""
from __future__ import annotations

import os
import re
import unicodedata
from datetime import timedelta

from .util import ROOT, http_json, iso, parse_iso, read_json, write_json

TITLE_PREFIX = "🧸 Guestbook"
SAFE_PUNCT = set(".,!?'-:;()")
LOGIN_RE = re.compile(r"^[A-Za-z0-9](?:[A-Za-z0-9-]{0,38})$")
LINKISH = re.compile(
    r"(?i)\b(?:https?|ftp)\b\S*|\bwww\b\S*|\b[\w-]+\.(?:com|net|org|io|dev|in|co|me|app|xyz|ru|cn|tk|ly|gg|info|biz|site|online|link|click|top|ai|to|cc|ws|us|uk|de|fr)\b\S*"
)
MAX_NAME, MAX_MESSAGE, KEEP, COOLDOWN_HOURS = 30, 200, 50, 24


def clean_text(text, max_len):
    """Keep letters, digits, combining marks (Hindi matras), emoji and a handful of punctuation marks."""
    s = unicodedata.normalize("NFKC", text or "")
    s = re.sub(r"\s+", " ", s)
    s = LINKISH.sub(" ", s)
    kept = []
    for ch in s:
        cat = unicodedata.category(ch)
        if ch == " " or cat[0] in "LNM" or ch in SAFE_PUNCT or cat == "So":
            kept.append(ch)
    return re.sub(r"\s+", " ", "".join(kept)).strip()[:max_len].strip()


def parse_form(body):
    """Read GitHub issue-form output ('### Label' sections) into a dict."""
    sections, current = {}, None
    for line in (body or "").replace("\r\n", "\n").split("\n"):
        m = re.match(r"^###\s+(.*\S)\s*$", line)
        if m:
            current = m.group(1).strip().lower()
            sections[current] = []
        elif current is not None:
            sections[current].append(line)
    flat = {k: "\n".join(v).strip() for k, v in sections.items()}
    return {"name": flat.get("your name", ""), "message": flat.get("message", "")}


def judge(issue, entries, now):
    """Return (status, entry|None). status: added | empty | duplicate | invalid."""
    login = (issue.get("user") or {}).get("login", "")
    if not LOGIN_RE.match(login):
        return "invalid", None
    form = parse_form(issue.get("body"))
    message = clean_text(form["message"], MAX_MESSAGE)
    if len(message) < 2 or form["message"].strip() in ("_No response_", ""):
        return "empty", None
    for e in reversed(entries):
        if e["login"].lower() == login.lower() and now - parse_iso(e["at"]) < timedelta(hours=COOLDOWN_HOURS):
            return "duplicate", None
    name = clean_text(form["name"], MAX_NAME) or login
    return "added", {"login": login, "name": name, "message": message, "date": now.strftime("%d %b %Y"), "at": iso(now)}


def is_guestbook_issue(issue):
    return "pull_request" not in issue and (issue.get("title") or "").startswith(TITLE_PREFIX)


def process_open_issues(repo, token, now, root=ROOT, fetch=http_json):
    """Handle every open guestbook issue, oldest first. Replies are sent later, after the commit is pushed."""
    data_path = root / "data" / "guestbook.json"
    entries = read_json(data_path, [])
    issues = fetch(f"https://api.github.com/repos/{repo}/issues?state=open&per_page=50&sort=created&direction=asc", token=token)
    pending = []
    for issue in issues:
        if not is_guestbook_issue(issue):
            continue
        status, entry = judge(issue, entries, now)
        if entry:
            entries.append(entry)
        pending.append({"number": issue["number"], "status": status, "name": (entry or {}).get("name", "")})
    entries = entries[-KEEP:]
    write_json(data_path, entries)
    write_json(root / "data" / ".pending.json", pending)
    return pending


REPLIES = {
    "added": ("Thank you, {name}! 🧸 Your message is saved and will appear in my profile README guestbook within a minute. Teddy says hi!", "completed"),
    "duplicate": ("Teddy keeps one signature per person per day, so I've left your earlier note in place. Come back tomorrow! 🧸", "not_planned"),
    "empty": ("Teddy couldn't find a valid message. Links and special characters are removed for safety, so please try again with plain text. 🧸", "not_planned"),
    "invalid": ("Teddy couldn't read this issue, so it was not added. 🧸", "not_planned"),
}


def send_replies(repo, token, root=ROOT, fetch=http_json):
    pending = read_json(root / "data" / ".pending.json", [])
    for item in pending:
        text, reason = REPLIES[item["status"]]
        base = f"https://api.github.com/repos/{repo}/issues/{item['number']}"
        try:
            fetch(base + "/comments", token=token, data={"body": text.format(name=item.get("name") or "friend")})
            fetch(base, token=token, method="PATCH", data={"state": "closed", "state_reason": reason})
        except Exception as exc:
            print(f"guestbook: could not reply to #{item['number']} ({exc})")
    write_json(root / "data" / ".pending.json", [])
    return len(pending)


def env_repo():
    return os.environ.get("GITHUB_REPOSITORY", "vivektyagi05/vivektyagi05")
