"""The Teddy engine: fetch -> patrol -> decide mood -> draw -> write README blocks."""
from __future__ import annotations

import os
from datetime import timedelta

from . import github as gh
from . import mood as moodlib
from . import patrol as patrollib
from . import readme as rd
from . import svg as widgets
from .util import IST, ROOT, iso, parse_iso, read_json, utcnow, write_json, write_text


def log(msg):
    print(f"teddy: {msg}")


def display_name(repo, aliases):
    return aliases.get(repo) or repo.replace("-", " ").replace("_", " ")


def visible_demos(patrol, now, days=7):
    """Public list = demos that answered correctly within the last N days. Everything else stays private."""
    keep = []
    for p in patrol or []:
        if p.get("last_ok_at") and now - parse_iso(p["last_ok_at"]) <= timedelta(days=days):
            keep.append(p)
    return keep


def collect_alerts(patrol, down_after=2):
    """Private alerts for the owner (delivered by GitHub Actions), never rendered on the public page."""
    return [{"name": p["name"], "url": p["url"], "fails": p["fails"], "error": p.get("error", "")}
            for p in patrol or [] if p.get("fails", 0) >= down_after]


def refresh_state(cfg, state, now, token, *, patrol=True, leetcode=True):
    """Pull fresh data. Any single failure keeps the previous value, so the profile never gets worse."""
    user = cfg["user"]

    def attempt(label, fn):
        try:
            return fn()
        except Exception as exc:
            log(f"{label} skipped ({type(exc).__name__}: {exc})")
            return None

    fresh = attempt("user", lambda: gh.slim_user(gh.get_user(user, token)))
    if fresh:
        state["user"] = fresh
    repos = attempt("repos", lambda: [gh.slim_repo(r) for r in gh.get_repos(user, token)])
    if repos:
        state["repos"] = repos
    events = attempt("events", lambda: gh.summarize_events(gh.get_events(user, token), now))
    if events:
        state["activity"] = events
    cal = attempt("calendar", lambda: gh.summarize_calendar(gh.get_calendar(user, token), now.date()))
    if cal:
        state["calendar"] = cal
    if leetcode and cfg.get("leetcode"):
        lc = attempt("leetcode", lambda: gh.get_leetcode(cfg["leetcode"]))
        if lc:
            state["leetcode"] = lc
    if patrol:
        state["patrol"] = patrollib.run(cfg.get("demos", []), state.get("patrol"), now, cfg.get("patrol", {}))
    return state


def teddy_chips(visible, repos, activity, documented, aliases, now):
    chips = []
    if visible:
        chips.append(("LIVE APPS", f"{len(visible)} verified"))
    recent = [r for r in repos if r.get("pushed_at") and now - parse_iso(r["pushed_at"]) <= timedelta(days=21)]
    if recent:
        latest = max(recent, key=lambda r: r["pushed_at"])
        chips.append(("NOW BUILDING", display_name(latest["name"], aliases)))
    pushes = activity.get("pushes_7d", 0)
    if pushes > 0:
        chips.append(("THIS WEEK", f"{pushes} push" + ("" if pushes == 1 else "es")))
    chips.append(("PROJECTS BUILT", str(documented)))
    return chips[:3] + [("UPDATED", now.astimezone(IST).strftime("%d %b, %I:%M %p IST"))]


def render_all(root, cfg, state, now):
    """Pure rendering from saved state, so it also works offline."""
    user, aliases = cfg["user"], cfg.get("aliases", {})
    live = root / "assets" / "live"
    repos = gh.own_repos(state.get("repos", []), exclude=[cfg.get("profile_repo", "")])
    visible = visible_demos(state.get("patrol", []), now, cfg.get("patrol", {}).get("show_for_days", 7))
    live_urls = {d["url"].rstrip("/") for d in visible}
    activity = state.get("activity", {})
    verdict = moodlib.decide(activity, now, cfg.get("mood"), live_count=len(visible))
    health = gh.repo_health(repos)
    documented = sum(1 for r in health["rows"] if r["ok"])
    cal = state.get("calendar") or {}
    lc = (state.get("leetcode") or {}).get("all")
    langs = gh.language_counts(repos)

    write_text(live / "teddy-live.svg", widgets.render_teddy_live(
        verdict, teddy_chips(visible, repos, activity, documented, aliases, now), now))
    write_text(live / "patrol.svg", widgets.render_patrol(visible, now))
    pulse_chips = [("PROJECTS BUILT", str(documented)), ("LIVE APPS", str(len(visible)) if visible else None),
                   ("CONTRIBUTIONS · 1Y", str(cal["total"]) if cal.get("total") else None),
                   ("BEST STREAK", f'{cal["longest"]} days' if cal.get("longest") else None),
                   ("LEETCODE SOLVED", str(lc) if lc else None), ("LANGUAGES", str(len(langs)) if langs else None)]
    write_text(live / "dashboard.svg", widgets.render_dashboard(pulse_chips, langs, gh.monthly_totals(cal.get("cells")), now))
    write_text(live / "stack.svg", widgets.render_stack(cfg.get("stack", {})))
    projects = cfg.get("projects", [])
    for p in projects:
        is_live = bool(p.get("live")) and p["live"].rstrip("/") in live_urls
        write_text(live / "cards" / f"{p['key']}.svg", widgets.render_project_card(p, is_live))
    write_text(root / "docs" / "REPO_HEALTH.md", render_health_doc(health))

    star = rd.spotlight(projects, now.isocalendar()[1])
    star_live = bool(star) and bool(star.get("live")) and star["live"].rstrip("/") in live_urls
    readme_path = root / "README.md"
    text = readme_path.read_text(encoding="utf-8").replace("\r\n", "\n")
    text = rd.replace_block(text, "spotlight", rd.render_spotlight(user, star, star_live))
    text = rd.replace_block(text, "projects", rd.render_projects(user, projects, live_urls))
    text = rd.replace_block(text, "lessons", rd.render_lessons(read_json(root / "data" / "lessons.json", [])))
    text = rd.replace_block(text, "guestbook", rd.render_guestbook(read_json(root / "data" / "guestbook.json", [])))
    write_text(readme_path, text)
    return verdict


def render_health_doc(health):
    lines = ["# Repo shelf health", "",
             "_Generated by Teddy. A repo is **healthy** when it explains itself (description) and can be found by search (3 or more topics)._", "",
             f"**Overall: {health['percent']}%**", "", "| Repo | Description | Topics | Status |", "|---|---|---|---|"]
    for r in sorted(health["rows"], key=lambda r: (r["ok"], r["name"].lower())):
        lines.append(f"| [{r['name']}]({r['url']}) | {'yes' if r['description'] else 'add one'} | {r['topics']} | {'ok' if r['ok'] else 'needs love'} |")
    lines += ["", "**How to fix:** open the repo, click the gear next to *About*, add a one-line description, a website (if deployed) and 3-8 topics.", ""]
    return "\n".join(lines)


def build(root=ROOT, *, token=None, network=True, patrol=True, leetcode=True, now=None):
    cfg = read_json(root / "teddy.config.json", {})
    state = read_json(root / "data" / "state.json", {})
    now = now or utcnow()
    token = token or os.environ.get("GITHUB_TOKEN")
    if network:
        refresh_state(cfg, state, now, token, patrol=patrol, leetcode=leetcode)
        if patrol:
            write_json(root / "data" / ".alerts.json", collect_alerts(state.get("patrol"), cfg.get("patrol", {}).get("down_after", 2)))
    verdict = render_all(root, cfg, state, now)
    state["updated_at"] = iso(now)
    write_json(root / "data" / "state.json", state)
    log(f"mood={verdict['mood']} | {verdict['reason']}")
    return verdict


def alerts(root=ROOT):
    """Private owner alerts. The CLI turns these into GitHub Actions warnings and a failed run (an email to the owner)."""
    return read_json(root / "data" / ".alerts.json", [])
