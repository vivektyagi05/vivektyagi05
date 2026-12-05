"""Teddy's Logbook updater.

Fetches your most recently pushed public repositories from the GitHub API and
rewrites the block between <!-- LOGBOOK:START --> and <!-- LOGBOOK:END --> in README.md.
Standard library only. Safe to run locally:  python scripts/update_logbook.py
"""
import json, os, re, sys, urllib.request
from datetime import datetime

USER = os.environ.get("GH_USER") or os.environ.get("GITHUB_REPOSITORY_OWNER") or "vivektyagi05"
README = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "README.md")
LIMIT = 5
START, END = "<!-- LOGBOOK:START -->", "<!-- LOGBOOK:END -->"


def fetch_repos():
    url = f"https://api.github.com/users/{USER}/repos?sort=pushed&direction=desc&per_page=100&type=owner"
    headers = {"Accept": "application/vnd.github+json", "User-Agent": "teddys-logbook"}
    token = os.environ.get("GITHUB_TOKEN")
    if token:
        headers["Authorization"] = f"Bearer {token}"
    with urllib.request.urlopen(urllib.request.Request(url, headers=headers), timeout=20) as r:
        return json.load(r)


def clean(text):
    return (text or "no description yet").replace("|", "/").replace("\n", " ").strip()


def build(repos):
    rows = [r for r in repos if not r.get("fork") and r["name"].lower() != USER.lower()][:LIMIT]
    if not rows:
        return "_Teddy is still waiting for the first entry..._"
    out = ["| 🧸 Repo | 📝 What it is | 🛠 Language | 🕒 Last touched |", "|---|---|---|---|"]
    for r in rows:
        when = datetime.strptime(r["pushed_at"], "%Y-%m-%dT%H:%M:%SZ").strftime("%d %b %Y")
        out.append(f"| [**{r['name']}**]({r['html_url']}) | {clean(r['description'])} | {r.get('language') or '-'} | {when} |")
    return "\n".join(out)


def main():
    try:
        block = build(fetch_repos())
    except Exception as exc:  # network problems must never break the workflow
        print(f"logbook: skipped ({exc})")
        return 0
    text = open(README, encoding="utf-8").read()
    pattern = re.compile(re.escape(START) + r".*?" + re.escape(END), re.S)
    if not pattern.search(text):
        print("logbook: markers not found in README.md")
        return 0
    new = pattern.sub(f"{START}\n{block}\n{END}", text)
    if new != text:
        open(README, "w", encoding="utf-8").write(new)
        print("logbook: README updated")
    else:
        print("logbook: nothing changed")
    return 0


if __name__ == "__main__":
    sys.exit(main())
