"""Everything that talks to GitHub (and LeetCode) and turns raw API data into small summaries."""
from __future__ import annotations

from collections import Counter
from datetime import date, datetime, timedelta

from .util import http_json, parse_iso

API = "https://api.github.com"


# ----------------------------------------------------------------- fetchers
def get_user(login, token=None):
    return http_json(f"{API}/users/{login}", token=token)


def get_repos(login, token=None, pages=3):
    repos = []
    for page in range(1, pages + 1):
        chunk = http_json(f"{API}/users/{login}/repos?per_page=100&type=owner&sort=pushed&page={page}", token=token)
        repos.extend(chunk)
        if len(chunk) < 100:
            break
    return repos


def get_events(login, token=None):
    return http_json(f"{API}/users/{login}/events/public?per_page=100", token=token)


CAL_QUERY = """query($login:String!){user(login:$login){contributionsCollection{contributionCalendar{
totalContributions weeks{contributionDays{date contributionCount}}}}}}"""


def get_calendar(login, token):
    """Contribution calendar through GraphQL (needs a token, which GitHub Actions provides)."""
    if not token:
        return None
    payload = http_json(f"{API}/graphql", token=token, data={"query": CAL_QUERY, "variables": {"login": login}})
    cal = payload["data"]["user"]["contributionsCollection"]["contributionCalendar"]
    days = [(d["date"], d["contributionCount"]) for w in cal["weeks"] for d in w["contributionDays"]]
    return {"total": cal["totalContributions"], "days": days}


LC_QUERY = "query($u:String!){matchedUser(username:$u){submitStatsGlobal{acSubmissionNum{difficulty count}}}}"


def get_leetcode(username):
    payload = http_json(
        "https://leetcode.com/graphql", data={"query": LC_QUERY, "variables": {"u": username}},
        headers={"Referer": "https://leetcode.com", "Accept": "application/json"},
    )
    return parse_leetcode(payload)


def parse_leetcode(payload):
    try:
        rows = payload["data"]["matchedUser"]["submitStatsGlobal"]["acSubmissionNum"]
    except (KeyError, TypeError):
        return None
    out = {r["difficulty"].lower(): int(r["count"]) for r in rows}
    return out if "all" in out else None


# ---------------------------------------------------------------- summaries
def slim_repo(r):
    return {
        "name": r["name"], "html_url": r["html_url"], "description": r.get("description"),
        "language": r.get("language"), "pushed_at": r.get("pushed_at"), "fork": r.get("fork", False),
        "stars": r.get("stargazers_count", 0), "forks": r.get("forks_count", 0),
        "topics": r.get("topics", []), "homepage": r.get("homepage") or "", "archived": r.get("archived", False),
    }


def slim_user(u):
    return {"followers": u.get("followers", 0), "public_repos": u.get("public_repos", 0),
            "created_at": u.get("created_at"), "html_url": u.get("html_url")}


def summarize_events(events, now):
    """Summarise public pushes and retain a small, factual recent-activity feed."""
    pushes, last, recent = 0, None, []
    for ev in events or []:
        if ev.get("type") != "PushEvent":
            continue
        when = parse_iso(ev["created_at"])
        if last is None or when > last:
            last = when
        if timedelta(0) <= now - when <= timedelta(days=7):
            pushes += 1
        payload = ev.get("payload") or {}
        commits = payload.get("commits") or []
        recent.append({"repo": (ev.get("repo") or {}).get("name", ""),
                       "at": ev.get("created_at"), "commit_count": len(commits),
                       "message": (commits[-1].get("message", "")[:120] if commits else "")})
    recent.sort(key=lambda x: x.get("at") or "", reverse=True)
    return {"pushes_7d": pushes, "last_push_at": last.strftime("%Y-%m-%dT%H:%M:%SZ") if last else None,
            "recent_pushes": recent[:5]}


def recent_repositories(repos, limit=5, exclude=()):
    """Return non-fork owned repositories ordered by their real pushed_at timestamp."""
    excluded = {str(x).lower() for x in exclude}
    rows = [r for r in repos if not r.get("fork") and not r.get("archived")
            and r.get("name", "").lower() not in excluded and r.get("pushed_at")]
    return sorted(rows, key=lambda r: r.get("pushed_at") or "", reverse=True)[:max(0, int(limit))]


def own_repos(repos, exclude=()):
    skip = {x.lower() for x in exclude}
    return [r for r in repos if not r.get("fork") and r["name"].lower() not in skip]


def language_counts(repos):
    counts = Counter(r["language"] for r in repos if r.get("language"))
    return sorted(counts.items(), key=lambda kv: (-kv[1], kv[0]))


def summarize_calendar(cal, today=None):
    """Streaks and the 5-level heat map from raw (date, count) pairs."""
    if not cal or not cal.get("days"):
        return None
    days = sorted((d, int(c)) for d, c in cal["days"])
    today = today or date.today()
    peak = max(c for _, c in days) or 1

    def level(c):
        if c == 0:
            return 0
        ratio = c / peak
        return 1 if ratio <= 0.25 else 2 if ratio <= 0.5 else 3 if ratio <= 0.75 else 4

    longest = run = 0
    for _, c in days:
        run = run + 1 if c > 0 else 0
        longest = max(longest, run)
    current = 0
    series = days[:]
    if series and series[-1][1] == 0:       # today may simply not have a contribution yet
        series = series[:-1]
    for _, c in reversed(series):
        if c > 0:
            current += 1
        else:
            break
    return {"total": cal.get("total", sum(c for _, c in days)), "current": current, "longest": longest,
            "cells": [(d, c, level(c)) for d, c in days]}


def monthly_totals(cells, months=12):
    """Contributions per calendar month (smooth view of effort, last N months)."""
    totals = {}
    for d, c, _lvl in cells or []:
        totals[d[:7]] = totals.get(d[:7], 0) + c
    keys = sorted(totals)[-months:]
    return [(k, totals[k]) for k in keys]


def repo_health(repos):
    """Discoverability score: every repo should explain itself (description) and be findable (3+ topics)."""
    rows, points = [], 0
    for r in repos:
        has_desc = bool((r.get("description") or "").strip())
        has_topics = len(r.get("topics") or []) >= 3
        points += has_desc + has_topics
        rows.append({"name": r["name"], "url": r["html_url"], "description": has_desc,
                     "topics": len(r.get("topics") or []), "ok": has_desc and has_topics})
    pct = round(100 * points / (2 * len(rows))) if rows else 0
    return {"percent": pct, "rows": rows}
