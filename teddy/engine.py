"""The Teddy engine: fetch -> patrol -> decide mood -> draw -> write README blocks."""
from __future__ import annotations

import os
import copy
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
    """Show only demos whose last persisted patrol result is healthy; label it as last recorded status."""
    keep = []
    for p in patrol or []:
        healthy = p.get("status") == "up" and p.get("last_ok_at")
        legacy_healthy = "status" not in p and p.get("fails", 0) == 0 and p.get("last_ok_at")
        if healthy or legacy_healthy:
            keep.append(p)
    return keep


def collect_alerts(patrol, down_after=2):
    """Incident details are retained locally; public workflow output deliberately redacts target details."""
    return [{"name": p["name"], "url": p["url"], "fails": p["fails"], "error": p.get("error", "")}
            for p in patrol or [] if p.get("fails", 0) >= down_after]


def refresh_state(cfg, state, now, token, *, patrol=True, leetcode=True):
    """Pull fresh data. Any single failure keeps the previous value, so the profile never gets worse."""
    user = cfg["user"]

    sources = state.setdefault("sources", {})

    def attempt(label, fn, key):
        try:
            value = fn()
            if value is not None:
                old_value = state.get(key)
                if value != old_value:
                    state[key] = value
                    sources[label] = {"status": "fresh", "last_changed_at": iso(now)}
                else:
                    previous = sources.get(label, {})
                    sources[label] = {"status": "fresh", **{
                        k: v for k, v in previous.items() if k == "last_changed_at"
                    }}
            return value
        except Exception as exc:
            previous = sources.get(label, {})
            sources[label] = {"status": "stale", "error": f"{type(exc).__name__}: {str(exc)[:180]}",
                              **{k: v for k, v in previous.items() if k == "last_changed_at"}}
            log(f"{label} stale; retaining last-known-good data ({type(exc).__name__}: {exc})")
            return None

    attempt("github_user", lambda: gh.slim_user(gh.get_user(user, token)), "user")
    attempt("github_repositories", lambda: [gh.slim_repo(r) for r in gh.get_repos(user, token)], "repos")
    attempt("github_activity", lambda: gh.summarize_events(gh.get_events(user, token), now), "activity")
    if token:
        attempt("github_contributions", lambda: gh.summarize_calendar(gh.get_calendar(user, token), now.date()), "calendar")
    if leetcode and cfg.get("leetcode"):
        attempt("leetcode", lambda: gh.get_leetcode(cfg["leetcode"]), "leetcode")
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
    chips.append(("REPO DISCOVERABILITY", f"{documented}/{len(repos)}"))
    return chips[:3] + [("UPDATED", now.astimezone(IST).strftime("%d %b, %I:%M %p IST"))]


def render_all(root, cfg, state, now):
    """Pure rendering from saved state, so it also works offline."""
    user, aliases = cfg["user"], cfg.get("aliases", {})
    live = root / "assets" / "live"
    repos = gh.own_repos(state.get("repos", []), exclude=[cfg.get("profile_repo", "")])
    recent = gh.recent_repositories(repos, cfg.get("recent_repos", 5))
    visible = visible_demos(state.get("patrol", []), now, cfg.get("patrol", {}).get("show_for_days", 7))
    live_urls = {d["url"].rstrip("/") for d in visible}
    activity = state.get("activity", {})
    verdict = moodlib.decide(activity, now, cfg.get("mood"), live_count=len(visible))
    health = gh.repo_health(repos)
    documented = sum(1 for r in health["rows"] if r["ok"])
    cal = state.get("calendar") or {}
    lc = (state.get("leetcode") or {}).get("all")
    langs = gh.language_counts(repos)

    display_now = parse_iso(state["updated_at"]) if state.get("updated_at") else now
    write_text(live / "teddy-live.svg", widgets.render_teddy_live(
        verdict, teddy_chips(visible, repos, activity, documented, aliases, display_now), display_now))
    write_text(live / "patrol.svg", widgets.render_patrol(visible, display_now))
    pulse_chips = [("REPO DISCOVERABILITY", f"{documented}/{len(health['rows'])}"), ("LIVE APPS", str(len(visible)) if visible else None),
                   ("CONTRIBUTIONS · 1Y", str(cal["total"]) if cal.get("total") else None),
                   ("BEST STREAK", f'{cal["longest"]} days' if cal.get("longest") else None),
                   ("LEETCODE SOLVED", str(lc) if lc else None), ("LANGUAGES", str(len(langs)) if langs else None)]
    write_text(live / "dashboard.svg", widgets.render_dashboard(pulse_chips, langs, gh.monthly_totals(cal.get("cells")), display_now))
    write_text(live / "stack.svg", widgets.render_stack(cfg.get("stack", {})))
    projects = cfg.get("projects", [])
    for p in projects:
        is_live = bool(p.get("live")) and p["live"].rstrip("/") in live_urls
        write_text(live / "cards" / f"{p['key']}.svg", widgets.render_project_card(p, is_live))
    write_text(root / "docs" / "REPO_HEALTH.md", render_health_doc(health, state.get("sources", {})))

    star = rd.spotlight(projects, now.isocalendar()[1])
    star_live = bool(star) and bool(star.get("live")) and star["live"].rstrip("/") in live_urls
    readme_path = root / "README.md"
    text = readme_path.read_text(encoding="utf-8").replace("\r\n", "\n")
    text = rd.replace_block(text, "spotlight", rd.render_spotlight(user, star, star_live))
    text = rd.replace_block(text, "projects", rd.render_projects(user, projects, live_urls))
    text = rd.replace_block(text, "recent-repositories", rd.render_recent_repositories(
        user, recent, aliases, cfg.get("recent_repos", 5)))
    text = rd.replace_block(text, "recent-activity", rd.render_recent_activity(
        user, activity, cfg.get("recent_activity", 5)))
    text = rd.replace_block(text, "lessons", rd.render_lessons(read_json(root / "data" / "lessons.json", [])))
    text = rd.replace_block(text, "guestbook", rd.render_guestbook(read_json(root / "data" / "guestbook.json", [])))
    write_text(readme_path, text)
    return verdict


def render_health_doc(health, sources=None):
    lines = ["# Repository discoverability audit", "",
             "_Generated by Teddy. This measures repository presentation (description + at least three topics); it is not a measure of software quality or projects built._", "",
             f"**Overall: {health['percent']}%**", "", "| Repo | Description | Topics | Status |", "|---|---|---|---|"]
    for r in sorted(health["rows"], key=lambda r: (r["ok"], r["name"].lower())):
        lines.append(f"| [{r['name']}]({r['url']}) | {'yes' if r['description'] else 'add one'} | {r['topics']} | {'ok' if r['ok'] else 'needs love'} |")
    lines += ["", "**How to fix:** open the repo, click the gear next to *About*, add a one-line description, a website (if deployed) and 3-8 topics.", ""]
    if sources:
        lines += ["## Data source freshness", "", "| Source | Status | Last data change (UTC) |", "|---|---|---|"]
        for name, info in sorted(sources.items()):
            lines.append(f"| {name} | {info.get('status', 'unknown')} | {info.get('last_changed_at', 'not recorded')} |")
        lines.append("")
        lines.append("A `stale` source means the latest fetch failed; retained values are last-known-good data, not a fresh response.")
    return "\n".join(lines)


def build(root=ROOT, *, token=None, network=True, patrol=True, leetcode=True, now=None):
    cfg = read_json(root / "teddy.config.json", {})
    state = read_json(root / "data" / "state.json", {})
    original = copy.deepcopy(state)
    now = now or utcnow()
    token = token or os.environ.get("GITHUB_TOKEN")
    if network:
        refresh_state(cfg, state, now, token, patrol=patrol, leetcode=leetcode)
        if patrol:
            write_json(root / "data" / ".alerts.json", collect_alerts(state.get("patrol"), cfg.get("patrol", {}).get("down_after", 2)))
    # The snapshot timestamp changes only when source data or meaningful state changes.
    comparable = copy.deepcopy(state)
    previous = copy.deepcopy(original)
    comparable.pop("updated_at", None)
    previous.pop("updated_at", None)
    if comparable != previous:
        state["updated_at"] = iso(now)
    elif original.get("updated_at"):
        state["updated_at"] = original["updated_at"]
    verdict = render_all(root, cfg, state, now)
    write_json(root / "data" / "state.json", state)
    log(f"mood={verdict['mood']} | {verdict['reason']}")
    return verdict


def alerts(root=ROOT):
    """Return local incident details; the CLI deliberately redacts them from public workflow logs."""
    return read_json(root / "data" / ".alerts.json", [])


def patrol_only(root=ROOT, now=None):
    """Run service checks independently from the daily repository/profile refresh."""
    cfg = read_json(root / "teddy.config.json", {})
    state = read_json(root / "data" / "state.json", {})
    now = now or utcnow()
    previous = copy.deepcopy(state.get("patrol", []))
    state["patrol"] = patrollib.run(cfg.get("demos", []), previous, now, cfg.get("patrol", {}))
    # The runner is ephemeral and .alerts.json is gitignored; rebuild it on every run.
    write_json(root / "data" / ".alerts.json", collect_alerts(
        state["patrol"], cfg.get("patrol", {}).get("down_after", 2)))
    if state["patrol"] != previous:
        state["updated_at"] = iso(now)
        render_all(root, cfg, state, now)
        write_json(root / "data" / "state.json", state)
    return state.get("patrol", [])
