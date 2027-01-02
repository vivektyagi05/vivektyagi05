"""The Teddy engine: validate -> fetch -> patrol -> registry -> render -> verify README."""
from __future__ import annotations

import copy
import os
from pathlib import Path

from . import github as gh
from . import incidents as inc_lib
from . import mood as moodlib
from . import patrol as patrollib
from . import readme as rd
from . import registry as reg_lib
from . import svg as widgets
from .util import IST, ROOT, iso, parse_iso, read_json, utcnow, write_json, write_text


def log(msg):
    print(f"teddy: {msg}")


def display_name(repo, aliases):
    return aliases.get(repo) or repo.replace("-", " ").replace("_", " ")


def visible_demos(patrol, now, days=7):
    """Show only demos whose last persisted patrol result is healthy."""
    keep = []
    for p in patrol or []:
        healthy = p.get("status") == "up" and p.get("last_ok_at")
        legacy_healthy = "status" not in p and p.get("fails", 0) == 0 and p.get("last_ok_at")
        if healthy or legacy_healthy:
            keep.append(p)
    return keep


def collect_alerts(patrol, down_after=2):
    """Incident details are retained locally; public workflow output deliberately redacts target details."""
    return [
        {"name": p["name"], "url": p["url"], "fails": p["fails"], "error": p.get("error", "")}
        for p in patrol or []
        if p.get("fails", 0) >= down_after
    ]


def validate_config(cfg: dict) -> list[str]:
    """Validate teddy.config.json structure and prevent duplicate project/demo entries."""
    errors: list[str] = []
    if not isinstance(cfg, dict):
        return ["Configuration must be a JSON object"]
    if not cfg.get("user"):
        errors.append("Missing 'user' in teddy.config.json")
    for obsolete in ("recent_repos", "recent_activity"):
        if obsolete in cfg:
            errors.append(f"Obsolete config key present: {obsolete}")

    projects = cfg.get("projects", [])
    keys, repos = set(), set()
    for p in projects:
        key = p.get("key")
        repo_id = f"{p.get('owner') or cfg.get('user')}/{p.get('repo')}".lower()
        if not key or not p.get("name") or not p.get("repo"):
            errors.append(f"Project entry missing key/name/repo: {p}")
            continue
        if key in keys:
            errors.append(f"Duplicate project key: {key}")
        if repo_id in repos:
            errors.append(f"Duplicate project repository: {repo_id}")
        keys.add(key)
        repos.add(repo_id)

    demo_urls = set()
    for d in cfg.get("demos", []):
        url = (d.get("url") or "").rstrip("/")
        if not d.get("name") or not url.startswith(("http://", "https://")):
            errors.append(f"Invalid demo entry: {d}")
        elif url in demo_urls:
            errors.append(f"Duplicate demo URL: {url}")
        demo_urls.add(url)
    return errors


def sync_featured_projects(cfg: dict, own_repo_list: list[dict], external_map: dict[str, dict]) -> list[dict]:
    """Build factual metadata snapshots for configured featured projects without inventing fields."""
    user = cfg.get("user", "")
    by_name = {r["name"].lower(): r for r in own_repo_list or []}
    snapshots = []
    for p in cfg.get("projects", []):
        owner = p.get("owner") or user
        full = f"{owner}/{p['repo']}".lower()
        raw = external_map.get(full) if owner.lower() != user.lower() else by_name.get(p["repo"].lower())
        snapshots.append({
            "key": p["key"],
            "name": p["name"],
            "full_name": f"{owner}/{p['repo']}",
            "url": rd.repo_url(user, p["repo"], owner=owner),
            "verified": raw is not None,
            "language": raw.get("language") if raw else None,
            "stars": raw.get("stars") if raw else None,
            "pushed_at": raw.get("pushed_at") if raw else None,
            "archived": raw.get("archived") if raw else None,
        })
    return snapshots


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
                    sources[label] = {
                        "status": "fresh",
                        **{k: v for k, v in previous.items() if k == "last_changed_at"},
                    }
            return value
        except Exception as exc:
            previous = sources.get(label, {})
            sources[label] = {
                "status": "stale",
                "error": f"{type(exc).__name__}: {str(exc)[:180]}",
                **{k: v for k, v in previous.items() if k == "last_changed_at"},
            }
            log(f"{label} stale; retaining last-known-good data ({type(exc).__name__}: {exc})")
            return None

    attempt("github_user", lambda: gh.slim_user(gh.get_user(user, token)), "user")
    attempt("github_repositories", lambda: [gh.slim_repo(r) for r in gh.get_repos(user, token)], "repos")
    attempt("github_activity", lambda: gh.summarize_events(gh.get_events(user, token), now), "activity")

    external_targets = [
        (p.get("owner"), p["repo"])
        for p in cfg.get("projects", [])
        if p.get("owner") and p["owner"].lower() != user.lower()
    ]
    if external_targets:
        def fetch_external():
            out = {}
            for owner, repo_name in external_targets:
                out[f"{owner}/{repo_name}".lower()] = gh.slim_repo(gh.get_repo(owner, repo_name, token))
            return out

        attempt("external_repositories", fetch_external, "external_repos")

    if token:
        attempt("github_contributions", lambda: gh.summarize_calendar(gh.get_calendar(user, token), now.date()), "calendar")
    if leetcode and cfg.get("leetcode"):
        attempt("leetcode", lambda: gh.get_leetcode(cfg["leetcode"]), "leetcode")
    if patrol:
        state["patrol"] = patrollib.run(cfg.get("demos", []), state.get("patrol"), now, cfg.get("patrol", {}))

    if isinstance(state.get("activity"), dict):
        state["activity"].pop("recent_pushes", None)

    state["featured_projects"] = sync_featured_projects(
        cfg, state.get("repos", []), state.get("external_repos", {})
    )
    return state


def teddy_chips(reliability, fresh_count, total_sources, verified_count, total_projects, now):
    checked = reliability.get("checked", 0)
    if checked == 0:
        patrol_chip = "unverified"
    else:
        patrol_chip = f"{reliability.get('up', 0)}/{checked} up"
        if reliability.get("down", 0) > 0:
            patrol_chip += f" · {reliability['down']} down"

    sources_chip = f"{fresh_count}/{total_sources} fresh" if total_sources else "offline"
    registry_chip = f"{verified_count}/{total_projects} verified"
    return [
        ("PATROL", patrol_chip),
        ("SOURCES", sources_chip),
        ("REGISTRY", registry_chip),
        ("UPDATED", now.astimezone(IST).strftime("%d %b, %I:%M %p IST")),
    ]


def _sync_project_card_svgs(cards_dir: Path, projects: list[dict], live_urls: set[str], evidence_by_key: dict[str, dict]) -> None:
    expected_files = {f"{p['key']}.svg" for p in projects}
    if cards_dir.exists():
        for existing in cards_dir.glob("*.svg"):
            if existing.name not in expected_files:
                existing.unlink()
    for p in projects:
        is_live = bool(p.get("live")) and p["live"].rstrip("/") in live_urls
        write_text(cards_dir / f"{p['key']}.svg", widgets.render_project_card(p, is_live, evidence_by_key.get(p["key"])))


def render_all(root, cfg, state, now):
    """Pure rendering from saved state, so it also works offline."""
    root = Path(root)
    user = cfg["user"]
    live = root / "assets" / "live"
    repos = gh.own_repos(state.get("repos", []), exclude=[cfg.get("profile_repo", "")])
    patrol_rows = state.get("patrol", [])
    visible = visible_demos(patrol_rows, now, cfg.get("patrol", {}).get("show_for_days", 7))
    live_urls = {d["url"].rstrip("/") for d in visible}
    activity = state.get("activity", {})
    verdict = moodlib.decide(activity, now, cfg.get("mood"), live_count=len(visible))
    health = gh.repo_health(repos)
    documented = sum(1 for r in health["rows"] if r["ok"])
    cal = state.get("calendar") or {}
    lc = (state.get("leetcode") or {}).get("all")
    langs = gh.language_counts(repos)

    projects = cfg.get("projects", [])
    featured_snaps = state.get("featured_projects") or sync_featured_projects(
        cfg, state.get("repos", []), state.get("external_repos", {})
    )
    evidence_by_key = {item["key"]: item for item in featured_snaps}
    verified_count = sum(1 for item in featured_snaps if item.get("verified"))

    sources = state.get("sources", {})
    total_sources = len(sources)
    fresh_count = sum(1 for info in sources.values() if info.get("status") == "fresh")
    reliability = patrollib.summarize_reliability(patrol_rows, expected_demos=len(cfg.get("demos", [])))
    rel_note = f"confidence: {reliability['confidence']}"
    if reliability.get("avg_up_ms") is not None:
        rel_note += f" · avg {reliability['avg_up_ms']}ms"

    display_now = parse_iso(state["updated_at"]) if state.get("updated_at") else now
    write_text(
        live / "teddy-live.svg",
        widgets.render_teddy_live(
            verdict,
            teddy_chips(reliability, fresh_count, total_sources, verified_count, len(projects), display_now),
            display_now,
            reliability=rel_note,
        ),
    )
    write_text(live / "patrol.svg", widgets.render_patrol(visible, display_now))
    pulse_chips = [
        ("REPO DISCOVERABILITY", f"{documented}/{len(health['rows'])}"),
        ("LIVE APPS", str(len(visible)) if visible else None),
        ("CONTRIBUTIONS · 1Y", str(cal["total"]) if cal.get("total") else None),
        ("BEST STREAK", f'{cal["longest"]} days' if cal.get("longest") else None),
        ("LEETCODE SOLVED", str(lc) if lc else None),
        ("LANGUAGES", str(len(langs)) if langs else None),
    ]
    write_text(live / "dashboard.svg", widgets.render_dashboard(pulse_chips, langs, gh.monthly_totals(cal.get("cells")), display_now))
    write_text(live / "stack.svg", widgets.render_stack(cfg.get("stack", {})))
    _sync_project_card_svgs(live / "cards", projects, live_urls, evidence_by_key)
    write_text(root / "docs" / "REPO_HEALTH.md", render_health_doc(health, sources))

    inc_path = root / "data" / "incidents.json"
    if inc_path.exists():
        inc_records = read_json(inc_path, [])
        write_text(root / "docs" / "INCIDENTS.md", inc_lib.sync_incidents_doc(root, inc_records))

    readme_path = root / "README.md"
    text = readme_path.read_text(encoding="utf-8").replace("\r\n", "\n")
    star = rd.spotlight(projects, now.isocalendar()[1])
    star_live = bool(star) and bool(star.get("live")) and star["live"].rstrip("/") in live_urls
    text = rd.replace_block(text, "spotlight", rd.render_spotlight(user, star, star_live))
    text = rd.replace_block(text, "projects", rd.render_projects(user, projects, live_urls))
    text = rd.replace_block(
        text,
        "engine",
        rd.render_engine_section(reliability, fresh_count, total_sources, verified_count, len(projects)),
    )
    text = rd.replace_block(text, "lessons", rd.render_lessons(read_json(root / "data" / "lessons.json", [])))
    text = rd.replace_block(text, "guestbook", rd.render_guestbook(read_json(root / "data" / "guestbook.json", [])))

    integrity_errors = rd.validate_readme_integrity(root, text, projects=projects, user=user)
    if integrity_errors:
        raise ValueError("README integrity check failed: " + "; ".join(integrity_errors))
    write_text(readme_path, text)
    return verdict


def render_health_doc(health, sources=None):
    lines = [
        "# Repository discoverability audit",
        "",
        "_Generated by Teddy. This measures repository presentation (description + at least three topics); it is not a measure of software quality or projects built._",
        "",
        f"**Overall: {health['percent']}%**",
        "",
        "| Repo | Description | Topics | Status |",
        "|---|---|---|---|",
    ]
    for r in sorted(health["rows"], key=lambda r: (r["ok"], r["name"].lower())):
        lines.append(f"| [{r['name']}]({r['url']}) | {'yes' if r['description'] else 'add one'} | {r['topics']} | {'ok' if r['ok'] else 'needs love'} |")
    lines += [
        "",
        "**How to fix:** open the repo, click the gear next to *About*, add a one-line description, a website (if deployed) and 3-8 topics.",
        "",
    ]
    if sources:
        lines += ["## Data source freshness", "", "| Source | Status | Last data change (UTC) |", "|---|---|---|"]
        for name, info in sorted(sources.items()):
            lines.append(f"| {name} | {info.get('status', 'unknown')} | {info.get('last_changed_at', 'not recorded')} |")
        lines.append("")
        lines.append("A `stale` source means the latest fetch failed; retained values are last-known-good data, not a fresh response.")
    return "\n".join(lines) + "\n"


def validate_repo(root=ROOT) -> list[str]:
    """Validate configuration, project evidence registry, incident log, and README integrity."""
    root = Path(root)
    cfg = read_json(root / "teddy.config.json", None)
    errors = validate_config(cfg)

    reg_path = root / "data" / "registry.json"
    if reg_path.exists() and isinstance(cfg, dict):
        registry = read_json(reg_path, None)
        errors.extend(reg_lib.validate_registry(registry, cfg))

    inc_path = root / "data" / "incidents.json"
    if inc_path.exists():
        incidents = read_json(inc_path, None)
        errors.extend(inc_lib.validate_incidents(incidents))

    readme_path = root / "README.md"
    if not readme_path.exists():
        errors.append("README.md is missing")
    elif isinstance(cfg, dict):
        text = readme_path.read_text(encoding="utf-8").replace("\r\n", "\n")
        errors.extend(rd.validate_readme_integrity(root, text, projects=cfg.get("projects", []), user=cfg.get("user", "vivektyagi05")))
    return errors


def build(root=ROOT, *, token=None, network=True, patrol=True, leetcode=True, now=None):
    root = Path(root)
    cfg = read_json(root / "teddy.config.json", {})
    cfg_errors = validate_config(cfg)
    if cfg_errors:
        raise ValueError("Configuration validation failed: " + "; ".join(cfg_errors))
    state = read_json(root / "data" / "state.json", {})
    original = copy.deepcopy(state)
    now = now or utcnow()
    token = token or os.environ.get("GITHUB_TOKEN")
    if network:
        refresh_state(cfg, state, now, token, patrol=patrol, leetcode=leetcode)
        if patrol:
            write_json(
                root / "data" / ".alerts.json",
                collect_alerts(state.get("patrol"), cfg.get("patrol", {}).get("down_after", 2)),
            )
    else:
        if isinstance(state.get("activity"), dict):
            state["activity"].pop("recent_pushes", None)
        state["featured_projects"] = sync_featured_projects(
            cfg, state.get("repos", []), state.get("external_repos", {})
        )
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
    return read_json(Path(root) / "data" / ".alerts.json", [])


def patrol_only(root=ROOT, now=None):
    """Run service checks independently from the daily repository/profile refresh."""
    root = Path(root)
    cfg = read_json(root / "teddy.config.json", {})
    state = read_json(root / "data" / "state.json", {})
    now = now or utcnow()
    previous = copy.deepcopy(state.get("patrol", []))
    state["patrol"] = patrollib.run(cfg.get("demos", []), previous, now, cfg.get("patrol", {}))
    # The runner is ephemeral and .alerts.json is gitignored; rebuild it on every run.
    write_json(
        root / "data" / ".alerts.json",
        collect_alerts(state["patrol"], cfg.get("patrol", {}).get("down_after", 2)),
    )
    if state["patrol"] != previous:
        state["updated_at"] = iso(now)
        render_all(root, cfg, state, now)
        write_json(root / "data" / "state.json", state)
    return state.get("patrol", [])
