import json, shutil, tempfile, unittest
from datetime import date, datetime, timedelta, timezone
from pathlib import Path
from xml.dom import minidom

from teddy import engine, github as gh, guestbook as gb, lessons, mood, patrol, readme as rd, svg as widgets
from teddy.util import ROOT, iso

NOW = datetime(2026, 12, 7, 12, 0, 0, tzinfo=timezone.utc)


class GuestbookCleaning(unittest.TestCase):
    def test_strips_links_html_markdown_and_mentions(self):
        raw = "Hi <script>alert(1)</script> [click](http://evil.com) @vivektyagi05 #1 **bold** www.spam.in `x` | pipe"
        out = gb.clean_text(raw, 200)
        for bad in ("<", ">", "[", "]", "http", "www", "evil", "@", "#", "*", "`", "|", "script>"):
            self.assertNotIn(bad, out)

    def test_keeps_hindi_and_emoji(self):
        out = gb.clean_text("बहुत बढ़िया काम 🧸!", 50)
        self.assertIn("बहुत", out)
        self.assertIn("बढ़िया", out)
        self.assertIn("🧸", out)

    def test_length_limit(self):
        self.assertEqual(len(gb.clean_text("a" * 500, 200)), 200)

    def test_parse_issue_form(self):
        body = "### Your name\n\nAsha\n\n### Message\n\nGreat demos!\r\n"
        self.assertEqual(gb.parse_form(body), {"name": "Asha", "message": "Great demos!"})

    def test_judge_added_duplicate_empty_invalid(self):
        issue = {"user": {"login": "asha"}, "body": "### Your name\n\nAsha\n\n### Message\n\nNice work"}
        status, entry = gb.judge(issue, [], NOW)
        self.assertEqual((status, entry["login"], entry["name"]), ("added", "asha", "Asha"))
        self.assertEqual(gb.judge(issue, [entry], NOW + timedelta(hours=3))[0], "duplicate")
        self.assertEqual(gb.judge(issue, [entry], NOW + timedelta(hours=30))[0], "added")
        empty = {"user": {"login": "asha"}, "body": "### Your name\n\nA\n\n### Message\n\n_No response_"}
        self.assertEqual(gb.judge(empty, [], NOW)[0], "empty")
        self.assertEqual(gb.judge({"user": {"login": "bad login!"}, "body": ""}, [], NOW)[0], "invalid")

    def test_process_open_issues_end_to_end_with_fake_api(self):
        tmp = Path(tempfile.mkdtemp())
        try:
            sent = []

            def fake(url, **kw):
                if "state=open" in url:
                    return [
                        {"number": 1, "title": "🧸 Guestbook: hi", "user": {"login": "asha"},
                         "body": "### Your name\n\nAsha\n\n### Message\n\nLove it http://x.com"},
                        {"number": 2, "title": "unrelated bug", "user": {"login": "bob"}, "body": "x"},
                        {"number": 3, "title": "🧸 Guestbook: pr", "pull_request": {}, "user": {"login": "eve"}, "body": "x"},
                    ]
                sent.append((url, kw.get("method"), kw.get("data")))
                return {}

            pending = gb.process_open_issues("o/r", "t", NOW, root=tmp, fetch=fake)
            self.assertEqual([p["number"] for p in pending], [1])
            entries = json.loads((tmp / "data" / "guestbook.json").read_text(encoding="utf-8"))
            self.assertEqual(entries[0]["message"], "Love it")
            self.assertEqual(sent, [])                       # nothing is sent before the commit succeeds
            self.assertEqual(gb.send_replies("o/r", "t", root=tmp, fetch=fake), 1)
            self.assertEqual(len(sent), 2)                   # one comment and one close
            self.assertEqual(sent[1][2]["state"], "closed")
        finally:
            shutil.rmtree(tmp)


class MoodAndPatrol(unittest.TestCase):
    def demo(self, name, status="up", fails=0):
        return {"name": name, "status": status, "fails": fails}

    def test_worried_needs_two_failed_patrols(self):
        act = {"pushes_7d": 9, "last_push_at": iso(NOW)}
        self.assertEqual(mood.decide([self.demo("a", "down", 1)], act, NOW)["mood"], "excited")
        self.assertEqual(mood.decide([self.demo("a", "down", 2)], act, NOW)["mood"], "worried")

    def test_sleepy_and_happy(self):
        old = {"pushes_7d": 0, "last_push_at": iso(NOW - timedelta(days=9))}
        self.assertEqual(mood.decide([self.demo("a")], old, NOW)["mood"], "sleepy")
        calm = {"pushes_7d": 2, "last_push_at": iso(NOW - timedelta(days=1))}
        self.assertEqual(mood.decide([self.demo("a")], calm, NOW)["mood"], "happy")
        self.assertEqual(mood.decide([], {}, NOW)["mood"], "happy")

    def test_classify(self):
        self.assertEqual(patrol.classify(200, 300, 8000), "up")
        self.assertEqual(patrol.classify(200, 20000, 8000), "waking")
        self.assertEqual(patrol.classify(403, 300, 8000), "up")
        self.assertEqual(patrol.classify(500, 300, 8000), "down")
        self.assertEqual(patrol.classify(404, 300, 8000), "down")

    def test_check_retries_then_recovers(self):
        calls = []

        def flaky(url, timeout):
            calls.append(1)
            if len(calls) == 1:
                raise TimeoutError("boom")
            return 200, 450

        res = patrol.check("http://x", fetch=flaky, sleep=lambda s: None)
        self.assertEqual((res["status"], len(calls)), ("up", 2))

    def test_run_counts_consecutive_failures(self):
        def dead(url, timeout):
            raise OSError("down")

        demos = [{"name": "A", "url": "http://a"}]
        first = patrol.run(demos, [], NOW, {"attempts": 1}, fetch=dead, sleep=lambda s: None)
        second = patrol.run(demos, first, NOW, {"attempts": 1}, fetch=dead, sleep=lambda s: None)
        self.assertEqual((first[0]["fails"], second[0]["fails"]), (1, 2))
        recovered = patrol.run(demos, second, NOW, {"attempts": 1}, fetch=lambda u, t: (200, 100), sleep=lambda s: None)
        self.assertEqual(recovered[0]["fails"], 0)


class GithubData(unittest.TestCase):
    def test_calendar_streaks_and_levels(self):
        days = [(f"2026-12-{d:02d}", c) for d, c in enumerate([0, 2, 3, 0, 1, 4, 4, 0], start=1)]
        out = gh.summarize_calendar({"total": 14, "days": days}, date(2026, 12, 8))
        self.assertEqual((out["current"], out["longest"], out["total"]), (3, 3, 14))
        self.assertEqual(out["cells"][0][2], 0)
        self.assertEqual(out["cells"][5][2], 4)

    def test_events_summary(self):
        ev = [{"type": "PushEvent", "created_at": "2026-12-06T10:00:00Z"},
              {"type": "PushEvent", "created_at": "2026-11-01T10:00:00Z"},
              {"type": "WatchEvent", "created_at": "2026-12-07T10:00:00Z"}]
        out = gh.summarize_events(ev, NOW)
        self.assertEqual((out["pushes_7d"], out["last_push_at"]), (1, "2026-12-06T10:00:00Z"))

    def test_leetcode_parser(self):
        ok = {"data": {"matchedUser": {"submitStatsGlobal": {"acSubmissionNum": [
            {"difficulty": "All", "count": 42}, {"difficulty": "Easy", "count": 30}]}}}}
        self.assertEqual(gh.parse_leetcode(ok)["all"], 42)
        self.assertIsNone(gh.parse_leetcode({"data": {"matchedUser": None}}))

    def test_repo_health(self):
        repos = [{"name": "a", "html_url": "u", "description": "x", "topics": ["1", "2", "3"]},
                 {"name": "b", "html_url": "u", "description": "", "topics": []}]
        self.assertEqual(gh.repo_health(repos)["percent"], 50)


class ReadmeAndSvg(unittest.TestCase):
    def test_replace_block_is_idempotent_and_local(self):
        text = "a\n<!-- teddy:x:start -->\nold\n<!-- teddy:x:end -->\nb\n"
        once = rd.replace_block(text, "x", "new \\1 value")
        self.assertIn("new \\1 value", once)
        self.assertEqual(rd.replace_block(once, "x", "new \\1 value"), once)
        self.assertEqual(rd.replace_block(text, "missing", "zzz"), text)
        self.assertTrue(once.startswith("a\n") and once.endswith("b\n"))

    def test_empty_content_hides_block(self):
        text = "<!-- teddy:l:start -->\nold\n<!-- teddy:l:end -->"
        self.assertEqual(rd.replace_block(text, "l", ""), "<!-- teddy:l:start -->\n<!-- teddy:l:end -->")

    def test_guestbook_table_escapes_pipes(self):
        out = rd.render_guestbook([{"name": "A|B", "login": "asha", "message": "x | y", "date": "01 Dec 2026"}])
        self.assertNotIn("A|B", out)
        self.assertEqual(out.count("\n"), 2)

    def test_all_widgets_are_valid_svg(self):
        cells = [(f"2026-01-{d:02d}", d % 5, d % 5) for d in range(1, 29)]
        cal = {"total": 10, "current": 3, "longest": 5, "cells": cells}
        patrol_rows = [{"name": "A & B <demo>", "url": "https://a.example/x", "status": s, "code": 200, "ms": 1234}
                       for s in ("up", "waking", "down", "pending")]
        health = {"percent": 80, "rows": []}
        pieces = [
            widgets.render_teddy_live(mood.decide([], {}, NOW), {"demos": "1 / 2"}, NOW),
            widgets.render_patrol(patrol_rows, NOW), widgets.render_patrol([], NOW),
            widgets.render_dashboard({"followers": 3, "public_repos": 9}, [{"stars": 2}], [("Python", 3), ("Java", 1)], cal, {"all": 5}, health, NOW),
            widgets.render_dashboard(None, [], [], None, None, health, NOW),
        ]
        for piece in pieces:
            minidom.parseString(piece)
            self.assertNotIn("nan", piece.lower().replace("finance", ""))

    def test_every_mood_draws(self):
        for m in ("happy", "excited", "worried", "sleepy"):
            v = {"mood": m, "title": m, "reason": "r", "color": "#fff"}
            minidom.parseString(widgets.render_teddy_live(v, {}, NOW))


class FullBuild(unittest.TestCase):
    def test_offline_build_and_lesson_loop(self):
        tmp = Path(tempfile.mkdtemp())
        try:
            for name in ("README.md", "teddy.config.json"):
                shutil.copy(ROOT / name, tmp / name)
            engine.build(tmp, network=False, now=NOW)
            self.assertTrue((tmp / "assets" / "live" / "dashboard.svg").exists())
            before = (tmp / "README.md").read_text(encoding="utf-8")
            self.assertNotIn("Lessons Teddy wrote down", before)      # hidden while empty
            lessons.add_lesson({"project": "MediCore", "bug": "401 on every call", "root_cause": "token header typo",
                                "lesson": "log the header first"}, root=tmp, now=NOW)
            engine.build(tmp, network=False, now=NOW)
            after = (tmp / "README.md").read_text(encoding="utf-8")
            self.assertIn("log the header first", after)
            with self.assertRaises(ValueError):
                lessons.add_lesson({"bug": "x"}, root=tmp)
        finally:
            shutil.rmtree(tmp)

    def test_readme_has_every_block(self):
        text = (ROOT / "README.md").read_text(encoding="utf-8")
        for name in ("logbook", "lessons", "guestbook"):
            self.assertIn(f"<!-- teddy:{name}:start -->", text)
            self.assertIn(f"<!-- teddy:{name}:end -->", text)


if __name__ == "__main__":
    unittest.main()
