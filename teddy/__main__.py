"""python -m teddy <command>"""
from __future__ import annotations

import argparse
import os
import sys

from . import engine, git_ops, guestbook, lessons, patrol
from .util import ROOT, read_json, utcnow


def _utf8():
    for stream in (sys.stdout, sys.stderr):
        try:
            stream.reconfigure(encoding="utf-8", errors="replace")   # Windows consoles default to cp1252
        except (AttributeError, OSError, ValueError):
            pass


def main(argv=None):
    _utf8()
    p = argparse.ArgumentParser(prog="teddy", description="Teddy engine for the vivektyagi05 profile")
    sub = p.add_subparsers(dest="cmd", required=True)
    b = sub.add_parser("build", help="fetch live data, patrol demos, redraw widgets, update README")
    b.add_argument("--no-patrol", action="store_true")
    b.add_argument("--no-leetcode", action="store_true")
    b.add_argument("--offline", action="store_true", help="redraw from saved data only")
    sub.add_parser("render", help="redraw everything from saved data (no network)")
    sub.add_parser("validate", help="validate config, README integrity, links, and assets")
    patrol_parser = sub.add_parser("patrol", help="check the live demos and print the result")
    patrol_parser.add_argument("--persist", action="store_true", help="persist incident transitions and refresh public status")
    sub.add_parser("lesson", help="write one lesson into the learning loop")
    sub.add_parser("alerts", help="emit generic Actions warnings for confirmed service incidents")
    cm = sub.add_parser("commit-message", help="suggest a conventional commit message for staged files")
    cm.add_argument("--files", nargs="*", help="explicit file list instead of git diff --cached")
    g = sub.add_parser("guestbook", help="process / answer guestbook issues (used by GitHub Actions)")
    g.add_argument("action", choices=["process", "reply"])
    args = p.parse_args(argv)

    if args.cmd == "build":
        engine.build(network=not args.offline, patrol=not args.no_patrol, leetcode=not args.no_leetcode)
    elif args.cmd == "render":
        engine.build(network=False)
    elif args.cmd == "validate":
        errors = engine.validate_repo(ROOT)
        if errors:
            for err in errors:
                print(f"teddy: validation error: {err}", file=sys.stderr)
            sys.exit(1)
        print("teddy: validation passed")
    elif args.cmd == "patrol":
        if args.persist:
            rows = engine.patrol_only()
        else:
            cfg = read_json(ROOT / "teddy.config.json", {})
            previous = read_json(ROOT / "data" / "state.json", {}).get("patrol", [])
            rows = patrol.run(cfg.get("demos", []), previous, utcnow(), cfg.get("patrol", {}))
        for r in rows:
            print(f"{r['status'].upper():8} {r['code'] or '-':>4} {str(r['ms'] or '-'):>6} ms  {r['name']} (fails={r.get('fails', 0)})")
    elif args.cmd == "alerts":
        found = engine.alerts()
        if found:
            count = len(found)
            # This is a public repository: do not print target URLs or detailed incident data.
            print(f"::warning title=Teddy service patrol::{count} configured service(s) crossed the failure threshold. Details omitted from public logs.")
        summary = os.environ.get("GITHUB_STEP_SUMMARY")
        if found and summary:
            with open(summary, "a", encoding="utf-8") as fh:
                fh.write(
                    "### Teddy service warning\n\n"
                    f"{len(found)} configured service(s) crossed the failure threshold. "
                    "Target names, URLs and error details are intentionally omitted because this repository is public.\n"
                )
        # A monitored application outage is an alert, not an engine execution failure.
        sys.exit(0)
    elif args.cmd == "commit-message":
        files = args.files if args.files is not None and len(args.files) > 0 else git_ops.staged_files(ROOT)
        print(git_ops.classify_commit_message(files))
    elif args.cmd == "lesson":
        item = lessons.add_lesson(lessons.ask())
        engine.build(network=False)
        print(f"\nSaved: {item['lesson']}\nNow commit and push, and your README updates itself.")
    elif args.cmd == "guestbook":
        repo, token = guestbook.env_repo(), os.environ.get("GITHUB_TOKEN")
        if args.action == "process":
            pending = guestbook.process_open_issues(repo, token, utcnow())
            engine.build(network=False)
            print(f"guestbook: processed {len(pending)} issue(s)")
        else:
            print(f"guestbook: replied to {guestbook.send_replies(repo, token)} issue(s)")


if __name__ == "__main__":
    main()
