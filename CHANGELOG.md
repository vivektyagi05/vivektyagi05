# Changelog

## 4.0.0: "Focus" (less noise, real proof)

### Positioning
- Title is now **Software Engineer**. Java and Python lead; React, Node.js and MongoDB are how I ship. Spring Boot appears once, honestly, as "learning by building".
- Short, strong intro. Hindi removed everywhere (header, social preview, README, docs).

### Projects
- Six flagship **clickable cards**, generated from `teddy.config.json`: MediCore HMS (live), AI News Intelligence (live), AI Generator (live), SmartAttend AI, PulseJam, CrowdSense.
- CRM moved to "Also built". Small tools, old exercises and the long table removed; architecture diagrams moved to `docs/PROJECTS.md`.
- New **Java & DSA** table, an honest **stack** card (learning items drawn dashed) and a **How I work** table where every claim links to proof.
- **Project of the week** rotates automatically.

### Teddy
- Always positive: sleeping (night), buzzing, building (hard hat), happy. No worried or sad state.
- No streak counter, no heat map, no followers or stars chips. Effort is shown as **monthly output** and totals.
- Live apps board lists only apps verified working in the last 7 days. Problems are alerted **privately** (failed Actions run emails the owner).
- Patrol targets are the four best deployed apps, including the MediCore live site.

### Removed
- Snake workflow, logbook table, mood table, system diagram, journey timeline, skill garden, speech bubble, dividers, shelf-health number on the public page.

### Quality
- Tests updated for the new rules (positive-only mood, public/private split, card generation, project of the week, no Hindi on the profile).

### After you push
1. Delete old files first (see the chat message), then push.
2. Actions tab: run **Teddy engine** once. Live badges appear after that run.
3. Do the repo clean-up in `docs/DISCOVERABILITY.md` (delete the fork, rename PulseJam, set the MediCore website).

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

## 5.0.0: "Reliable intelligence" (evidence over activity)

### Reliability
- Split daily repository intelligence from six-hour service patrol.
- Corrected health classification: authentication/rate-limit responses are degraded, not healthy.
- Added bounded incident counters, current-status filtering, and recovery transitions.
- Application incidents now produce generic Actions warnings without falsely failing engine execution; detailed targets are omitted from public logs.
- Push retries now fail explicitly when all attempts are exhausted.

### Repository intelligence
- Added a recent-repository feed based on GitHub's actual `pushed_at` timestamps.
- Added recent public push-event summaries to the state model.
- Renamed the misleading "projects built" metric to repository discoverability.
- Added per-source freshness status and stale-data retention semantics.

### Automation and presentation
- Daily refresh commits only when verified data or generated output changes.
- Six-hour patrol commits only meaningful incident/recovery state changes.
- Updated workflow actions to Node 24-compatible major versions.
- Preserved Teddy artwork and guestbook; removed the permanently sleeping footer pose.
- Added this engineering plan and updated system documentation.

### Guardrails
- No synthetic commits, generated learning claims, or fabricated technology changes.
- HTTP checks are explicitly documented as reachability checks, not proof of full business functionality.
