# Changelog

## 3.0.0: "Teddy engine" (real, running, connected)

### Why
Version 2 was beautiful but static, and its third-party widgets died with `402` errors.
Version 3 turns Teddy into a real system: everything on the page is produced by code in this repo.

### New: Teddy engine (Python, standard library only)
- **Watcher:** live-demo patrol every 6 h (retry once, alarm after 2 failed patrols, cold-start aware).
- **Mirror:** self-hosted SVG dashboard (repos, stars, followers, streaks, LeetCode, languages, contribution heat map).
- **Mood:** Teddy's expression and message are computed from patrol results and push activity.
- **Memory:** `python -m teddy lesson` writes a lesson that appears on the profile.
- **Host:** guestbook through a GitHub issue form, with strict sanitising, 24 h rate limit and loss-proof replies.
- **Shelf health:** `docs/REPO_HEALTH.md` lists repos missing a description or topics (discoverability).

### Changed
- README rewritten around the journey and Teddy's four jobs; removed filler (typing banner, trophy badges, view counter, skill-icon strip, third-party stat cards).
- Static art regenerated from the new mood-aware Teddy (`teddy/art.py`); added `assets/social-preview.png`.
- Old `update-logbook` workflow and `scripts/update_logbook.py` replaced by the engine.

### Quality
- 22 unit tests (sanitiser, mood matrix, patrol retries, streaks, README splicing, SVG validity, offline build, lesson loop).
- CI workflow runs compile check and tests; the engine workflow runs tests before touching the profile.
- Real run against the GitHub API verified: 30 repos read, widgets drawn, README logbook filled.

### After you push
1. Delete old files (see the message in chat), push this version.
2. Settings → Actions → General → Workflow permissions → **Read and write**.
3. Actions tab → run **Teddy engine**, **Generate contribution snake**.
4. Settings → Social preview → upload `assets/social-preview.png`.
5. Update your bio and pin repos (`docs/DISCOVERABILITY.md`).
