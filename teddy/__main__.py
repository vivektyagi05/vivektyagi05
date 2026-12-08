"""python -m teddy <command>"""
from __future__ import annotations

import argparse
import os
import sys

from . import engine, guestbook, lessons, patrol
from .util import ROOT, read_json, utcnow


def _utf8():
    for stream in (sys.stdout, sys.stderr):
        try:
            stream.reconfigure(encoding="utf-8", errors="replace")   # Windows consoles default to cp1252
        except Exception:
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
    sub.add_parser("patrol", help="check the live demos and print the result")
    sub.add_parser("lesson", help="write one lesson into the learning loop")
    g = sub.add_parser("guestbook", help="process / answer guestbook issues (used by GitHub Actions)")
    g.add_argument("action", choices=["process", "reply"])
    args = p.parse_args(argv)

    if args.cmd == "build":
        engine.build(network=not args.offline, patrol=not args.no_patrol, leetcode=not args.no_leetcode)
    elif args.cmd == "render":
        engine.build(network=False)
    elif args.cmd == "patrol":
        cfg = read_json(ROOT / "teddy.config.json", {})
        for r in patrol.run(cfg["demos"], [], utcnow(), cfg.get("patrol", {})):
            print(f"{r['status'].upper():7} {r['code'] or '-':>4} {str(r['ms'] or '-'):>6} ms  {r['name']}")
    elif args.cmd == "lesson":
        item = lessons.add_lesson(lessons.ask())
        engine.build(network=False)
        print(f"\n🧸 Saved: {item['lesson']}\nNow commit and push, and your README updates itself.")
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
