import json, re, shutil, tempfile, unittest
from unittest.mock import patch
from datetime import date, datetime, timedelta, timezone
from pathlib import Path
from xml.dom import minidom

from teddy import engine, github as gh, guestbook as gb, lessons, mood, patrol, readme as rd, svg as widgets
from teddy.util import ROOT, iso

NOW = datetime(2026, 12, 7, 12, 0, 0, tzinfo=timezone.utc)          # 17:30 in India (daytime)
NIGHT = datetime(2026, 12, 7, 19, 0, 0, tzinfo=timezone.utc)        # 00:30 in India
DEVANAGARI = re.compile("[\u0900-\u097F]")


class GuestbookCleaning(unittest.TestCase):
    def test_strips_links_html_markdown_and_mentions(self):
        raw = "Hi <script>alert(1)</script> [click](http://evil.com) @vivektyagi05 #1 **bold** www.spam.in `x` | pipe"
        out = gb.clean_text(raw, 200)
        for bad in ("<", ">", "[", "]", "http", "www", "evil", "@", "#", "*", "`", "|", "script>"):
            self.assertNotIn(bad, out)

    def test_keeps_unicode_letters_and_emoji(self):
        out = gb.clean_text("बहुत बढ़िया काम 🧸!", 50)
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
            self.assertEqual(len(sent), 2)
            self.assertEqual(sent[1][2]["state"], "closed")
        finally:
            shutil.rmtree(tmp)


class TeddyIsAlwaysHappy(unittest.TestCase):
    def test_mood_rules_in_priority_order(self):
        busy = {"pushes_7d": 9, "last_push_at": iso(NOW - timedelta(hours=1))}
        self.assertEqual(mood.decide(busy, NOW)["mood"], "excited")
        recent = {"pushes_7d": 2, "last_push_at": iso(NOW - timedelta(hours=5))}
        self.assertEqual(mood.decide(recent, NOW)["mood"], "building")
        quiet = {"pushes_7d": 0, "last_push_at": iso(NOW - timedelta(days=20))}
        self.assertEqual(mood.decide(quiet, NOW)["mood"], "happy")
        self.assertEqual(mood.decide(busy, NIGHT)["mood"], "sleepy")      # night wins

    def test_no_negative_mood_or_wording_exists(self):
        banned = ("sad", "worried", "down", "fail", "nap", "idle", "inconsistent", "streak")
        for act in ({}, {"pushes_7d": 0, "last_push_at": iso(NOW - timedelta(days=400))},
                    {"pushes_7d": 9, "last_push_at": iso(NOW)}):
            for when in (NOW, NIGHT):
                v = mood.decide(act, when, live_count=0)
                self.assertIn(v["mood"], ("happy", "excited", "building", "sleepy"))
                text = (v["title"] + " " + v["reason"]).lower()
                for word in banned:
                    self.assertNotIn(word, text)


class Patrol(unittest.TestCase):
    def test_classify(self):
        for code, expected in ((200, "up"), (302, "up"), (403, "degraded"), (429, "degraded"), (500, "down"), (404, "down")):
            self.assertEqual(patrol.classify(code), expected)

    def test_check_retries_then_recovers(self):
        calls = []

        def flaky(url, timeout):
            calls.append(1)
            if len(calls) == 1:
                raise TimeoutError("boom")
            return 200, 450

        res = patrol.check("http://x", fetch=flaky, sleep=lambda s: None)
        self.assertEqual((res["status"], len(calls)), ("up", 2))

    def test_slow_first_load_still_counts_as_up(self):
        self.assertEqual(patrol.check("http://x", fetch=lambda u, t: (200, 40000), sleep=lambda s: None)["status"], "up")
        self.assertEqual(patrol.check("http://x", fetch=lambda u, t: (429, 5), sleep=lambda s: None)["status"], "degraded")

    def test_run_tracks_failures_and_last_ok(self):
        def dead(url, timeout):
            raise OSError("down")

        demos = [{"name": "A", "url": "http://a"}]
        ok = patrol.run(demos, [], NOW, {"attempts": 1}, fetch=lambda u, t: (200, 100), sleep=lambda s: None)
        self.assertEqual((ok[0]["fails"], ok[0]["last_ok_at"]), (0, iso(NOW)))
        later = NOW + timedelta(hours=6)
        one = patrol.run(demos, ok, later, {"attempts": 1}, fetch=dead, sleep=lambda s: None)
        two = patrol.run(demos, one, later, {"attempts": 1}, fetch=dead, sleep=lambda s: None)
        self.assertEqual((one[0]["fails"], two[0]["fails"]), (1, 2))
        self.assertEqual(two[0]["last_ok_at"], iso(NOW))          # remembers the last good moment
        self.assertEqual(two[0]["fails"], 2)                      # cap at configured alert threshold
        recovered = patrol.run(demos, two, later + timedelta(hours=6), {"attempts": 1, "down_after": 2},
                               fetch=lambda u, t: (200, 90), sleep=lambda s: None)
        self.assertEqual((recovered[0]["status"], recovered[0]["fails"]), ("up", 0))

    def test_public_list_hides_trouble_and_alerts_track_threshold(self):
        fresh = {"name": "A", "url": "u", "status": "up", "last_ok_at": iso(NOW - timedelta(hours=3)), "fails": 0}
        failing_recently_ok = {"name": "B", "url": "u", "status": "down", "last_ok_at": iso(NOW - timedelta(hours=9)), "fails": 2, "error": "Timeout"}
        long_gone = {"name": "C", "url": "u", "last_ok_at": iso(NOW - timedelta(days=12)), "fails": 9, "error": "HTTP 500"}
        never = {"name": "D", "url": "u", "last_ok_at": None, "fails": 3, "error": "x"}
        shown = [p["name"] for p in engine.visible_demos([fresh, failing_recently_ok, long_gone, never], NOW, 7)]
        self.assertEqual(shown, ["A"])                             # never advertise a currently failing app
        self.assertEqual([a["name"] for a in engine.collect_alerts([fresh, failing_recently_ok, long_gone, never])], ["B", "C", "D"])


class GithubData(unittest.TestCase):
    def test_calendar_streaks_levels_and_months(self):
        days = [(f"2026-12-{d:02d}", c) for d, c in enumerate([0, 2, 3, 0, 1, 4, 4, 0], start=1)]
        out = gh.summarize_calendar({"total": 14, "days": days}, date(2026, 12, 8))
        self.assertEqual((out["longest"], out["total"]), (3, 14))
        self.assertEqual(out["cells"][5][2], 4)
        both = days + [("2027-01-02", 5)]
        cells = gh.summarize_calendar({"days": both})["cells"]
        self.assertEqual(gh.monthly_totals(cells), [("2026-12", 14), ("2027-01", 5)])

    def test_events_summary(self):
        ev = [{"type": "PushEvent", "created_at": "2026-12-06T10:00:00Z"},
              {"type": "PushEvent", "created_at": "2026-11-01T10:00:00Z"},
              {"type": "WatchEvent", "created_at": "2026-12-07T10:00:00Z"}]
        out = gh.summarize_events(ev, NOW)
        self.assertEqual((out["pushes_7d"], out["last_push_at"]), (1, "2026-12-06T10:00:00Z"))
        self.assertEqual(len(out["recent_pushes"]), 2)

    def test_recent_repositories_uses_real_push_time_and_excludes_forks(self):
        rows = [
            {"name": "old", "pushed_at": "2026-12-01T00:00:00Z", "fork": False},
            {"name": "new", "pushed_at": "2026-12-06T00:00:00Z", "fork": False},
            {"name": "fork", "pushed_at": "2026-12-07T00:00:00Z", "fork": True},
            {"name": "profile", "pushed_at": "2026-12-08T00:00:00Z", "fork": False},
        ]
        result = gh.recent_repositories(rows, 5, exclude=("profile",))
        self.assertEqual([r["name"] for r in result], ["new", "old"])
        rendered = rd.render_recent_repositories("vivektyagi05", result)
        self.assertIn("[new](https://github.com/vivektyagi05/new)", rendered)
        self.assertNotIn("fork", rendered)
        activity = rd.render_recent_activity("vivektyagi05", {"recent_pushes": [
            {"repo": "vivektyagi05/new", "at": "2026-12-06T00:00:00Z", "commit_count": 2, "message": "Add [real](https://example.com) *feature*"}]})
        self.assertIn("Add real feature", activity)
        self.assertNotIn("https://example.com", activity)

    def test_leetcode_parser(self):
        ok = {"data": {"matchedUser": {"submitStatsGlobal": {"acSubmissionNum": [
            {"difficulty": "All", "count": 42}, {"difficulty": "Easy", "count": 30}]}}}}
        self.assertEqual(gh.parse_leetcode(ok)["all"], 42)
        self.assertIsNone(gh.parse_leetcode({"data": {"matchedUser": None}}))

    def test_repo_health(self):
        repos = [{"name": "a", "html_url": "u", "description": "x", "topics": ["1", "2", "3"]},
                 {"name": "b", "html_url": "u", "description": "", "topics": []}]
        self.assertEqual(gh.repo_health(repos)["percent"], 50)


class ProfilePage(unittest.TestCase):
    cfg = json.loads((ROOT / "teddy.config.json").read_text(encoding="utf-8"))

    def test_replace_block_is_idempotent_and_local(self):
        text = "a\n<!-- teddy:x:start -->\nold\n<!-- teddy:x:end -->\nb\n"
        once = rd.replace_block(text, "x", "new \\1 value")
        self.assertIn("new \\1 value", once)
        self.assertEqual(rd.replace_block(once, "x", "new \\1 value"), once)
        self.assertEqual(rd.replace_block(text, "missing", "zzz"), text)

    def test_empty_content_hides_block(self):
        text = "<!-- teddy:l:start -->\nold\n<!-- teddy:l:end -->"
        self.assertEqual(rd.replace_block(text, "l", ""), "<!-- teddy:l:start -->\n<!-- teddy:l:end -->")

    def test_project_card_links_to_live_only_when_verified(self):
        projects = self.cfg["projects"]
        medicore = projects[0]
        off = rd.render_projects("me", projects, set())
        on = rd.render_projects("me", projects, {medicore["live"].rstrip("/")})
        self.assertNotIn("Live demo", off)
        self.assertIn(f'<a href="{medicore["live"]}"><img', on)
        self.assertEqual(on.count("<img"), len(projects))
        self.assertIn("docs/PROJECTS.md#medicore", on)

    def test_project_of_the_week_rotates(self):
        p = self.cfg["projects"]
        picks = {rd.spotlight(p, w)["key"] for w in range(len(p))}
        self.assertEqual(len(picks), len(p))
        self.assertEqual(rd.spotlight(p, 3), rd.spotlight(p, 3 + len(p)))

    def test_all_widgets_are_valid_svg(self):
        verdict = mood.decide({}, NOW)
        months = [("2026-10", 12), ("2026-11", 30), ("2026-12", 8)]
        rows = [{"name": "A & B <demo>", "url": "https://a.example/x", "last_ok_at": iso(NOW)}]
        chips = [("LIVE APPS", "4 verified"), ("PROJECTS BUILT", "17"), ("BEST STREAK", None)]
        pieces = [widgets.render_teddy_live(verdict, chips, NOW), widgets.render_teddy_live(verdict, [], NOW),
                  widgets.render_patrol(rows, NOW), widgets.render_patrol([], NOW),
                  widgets.render_dashboard(chips, [("Python", 3), ("Java", 1)], months, NOW),
                  widgets.render_dashboard([], [], [], NOW), widgets.render_stack(self.cfg["stack"])]
        pieces += [widgets.render_project_card(p, live) for p in self.cfg["projects"] for live in (True, False)]
        for piece in pieces:
            minidom.parseString(piece)
            self.assertNotIn("nan", piece.lower())

    def test_public_widgets_never_show_placeholders_or_trouble(self):
        chips = [("LIVE APPS", None), ("BEST STREAK", "-"), ("X", "")]
        piece = widgets.render_dashboard(chips, [("Java", 1)], [], NOW)
        for bad in (">-<", "pending", "DOWN", "WAKING", "failed", "streak 0"):
            self.assertNotIn(bad, piece)
        self.assertNotIn("DOWN", widgets.render_patrol([], NOW))

    def test_every_mood_draws(self):
        for m in ("happy", "excited", "building", "sleepy"):
            v = {"mood": m, "title": m, "reason": "r", "color": "#fff"}
            minidom.parseString(widgets.render_teddy_live(v, [], NOW))

    def test_no_hindi_anywhere_on_the_profile(self):
        files = [ROOT / "README.md", ROOT / "CHANGELOG.md", ROOT / "teddy.config.json"]
        files += list((ROOT / "assets").glob("*.svg")) + list((ROOT / "assets" / "live").rglob("*.svg")) + list((ROOT / "docs").glob("*.md"))
        for f in files:
            self.assertIsNone(DEVANAGARI.search(f.read_text(encoding="utf-8")), f"Hindi text found in {f.name}")

    def test_positioning(self):
        text = (ROOT / "README.md").read_text(encoding="utf-8")
        self.assertIn("**Software Engineer**", text)
        self.assertNotIn("full-stack developer", text.lower())
        self.assertLess(text.index("Java and Python"), text.index("React, Node.js and MongoDB"))
        intro = text.split('<a id="java">')[0].lower()
        self.assertNotIn("spring boot", intro)                  # not part of the headline positioning
        self.assertLessEqual(text.lower().count("spring boot"), 2)


class FullBuild(unittest.TestCase):
    def test_failed_source_is_marked_stale_without_erasing_last_good_data(self):
        state = {"user": {"followers": 12}, "repos": [{"name": "known-good"}]}
        with patch("teddy.engine.gh.get_user", side_effect=TimeoutError("GitHub unavailable")), \
             patch("teddy.engine.gh.get_repos", side_effect=TimeoutError("GitHub unavailable")), \
             patch("teddy.engine.gh.get_events", side_effect=TimeoutError("GitHub unavailable")):
            engine.refresh_state({"user": "vivektyagi05"}, state, NOW, None, patrol=False, leetcode=False)
        self.assertEqual(state["user"], {"followers": 12})
        self.assertEqual(state["sources"]["github_user"]["status"], "stale")
        self.assertIn("TimeoutError", state["sources"]["github_user"]["error"])

    def test_offline_build_and_lesson_loop(self):
        tmp = Path(tempfile.mkdtemp())
        try:
            for name in ("README.md", "teddy.config.json"):
                shutil.copy(ROOT / name, tmp / name)
            engine.build(tmp, network=False, now=NOW)
            for key in ("teddy-live", "patrol", "dashboard", "stack"):
                self.assertTrue((tmp / "assets" / "live" / f"{key}.svg").exists())
            self.assertTrue((tmp / "assets" / "live" / "cards" / "medicore.svg").exists())
            before = (tmp / "README.md").read_text(encoding="utf-8")
            self.assertIn("Project of the week", before)
            self.assertNotIn("Lessons I wrote down", before)
            lessons.add_lesson({"project": "MediCore", "bug": "401 on every call", "root_cause": "token header typo",
                                "lesson": "log the header first"}, root=tmp, now=NOW)
            engine.build(tmp, network=False, now=NOW)
            self.assertIn("log the header first", (tmp / "README.md").read_text(encoding="utf-8"))
            with self.assertRaises(ValueError):
                lessons.add_lesson({"bug": "x"}, root=tmp)
        finally:
            shutil.rmtree(tmp)

    def test_patrol_rebuilds_ignored_alert_file_on_every_run(self):
        tmp = Path(tempfile.mkdtemp())
        try:
            (tmp / "data").mkdir()
            cfg = {"demos": [], "patrol": {"down_after": 2}}
            (tmp / "teddy.config.json").write_text(json.dumps(cfg), encoding="utf-8")
            row = {"name": "Demo", "url": "https://example.com", "status": "down", "fails": 2, "error": "HTTP 503"}
            (tmp / "data" / "state.json").write_text(json.dumps({"patrol": [row]}), encoding="utf-8")
            with patch("teddy.engine.patrollib.run", return_value=[row]):
                engine.patrol_only(tmp, now=NOW)
            alerts = json.loads((tmp / "data" / ".alerts.json").read_text(encoding="utf-8"))
            self.assertEqual(alerts[0]["name"], "Demo")
        finally:
            shutil.rmtree(tmp)

    def test_readme_has_every_block(self):
        text = (ROOT / "README.md").read_text(encoding="utf-8")
        for name in ("spotlight", "projects", "recent-repositories", "recent-activity", "lessons", "guestbook"):
            self.assertIn(f"<!-- teddy:{name}:start -->", text)
            self.assertIn(f"<!-- teddy:{name}:end -->", text)


if __name__ == "__main__":
    unittest.main()
