# 🧸 The Teddy system: why it exists and how it works

Teddy began as a joke (a rubber duck, but fluffier). He became a real system because every job below
solves a problem I actually hit. If a feature does not solve a real problem, it is not here.

## The four jobs

| Job | Real problem | Mechanism | Safe failure |
|---|---|---|---|
| 🩺 **Watcher** | Free-tier demos (Render, Vercel) sleep or break, and visitors click dead links | `teddy/patrol.py` opens every URL in `teddy.config.json`, retries once, classifies `up / waking / down` | One bad moment never raises an alarm: **down** needs 2 failed patrols in a row |
| 📊 **Mirror** | Third-party stat widgets die (the earlier version showed `402` errors) | `teddy/github.py` reads the GitHub API, `teddy/svg.py` draws SVG cards inside this repo | Any failed API call keeps the last good value from `data/state.json` |
| 🧠 **Memory** | I fix a bug and forget what it taught me | `python -m teddy lesson` stores 4 short answers in `data/lessons.json`, the README block renders them | The section stays **hidden** until the first lesson exists |
| 📖 **Host** | A profile is one-way | A GitHub issue form is sanitised by `teddy/guestbook.py` and rendered into the README | Replies and closing happen only **after** the commit is pushed, so no entry is lost |

## Mood = computed, never typed

Priority order in `teddy/mood.py`:

1. **worried**: any demo with `fails >= 2`
2. **sleepy**: last push 7 or more days ago
3. **excited**: 5 or more pushes in the last 7 days
4. **happy**: otherwise

Thresholds live in `teddy.config.json`, so the behaviour can be tuned without touching code.

## Data flow

```mermaid
flowchart TB
  CRON["⏰ Actions schedule (every 6 h)"] --> ENG["python -m teddy build"]
  ENG --> A["github.py: user, repos, events, calendar"]
  ENG --> B["patrol.py: live demos"]
  ENG --> C["LeetCode GraphQL (optional)"]
  A --> ST[("data/state.json")]
  B --> ST
  C --> ST
  ST --> R["render_all()"]
  L[("data/lessons.json")] --> R
  G[("data/guestbook.json")] --> R
  R --> SV["assets/live/*.svg"]
  R --> RD["README.md blocks"]
  R --> HD["docs/REPO_HEALTH.md"]
  ISS["📮 Guestbook issue"] --> GBK["guestbook.py: sanitise"] --> G
```

`render_all()` is a pure function of saved state, so `python -m teddy render` works offline and the unit tests can run it.

## Guestbook security model

Visitors' text is **untrusted input**. The rules:

- The workflow never puts issue text into a shell command; Python fetches it through the API.
- Text is reduced to letters, digits, combining marks (so Hindi works), emoji and `. , ! ? ' - : ; ( )`.
- Links, domains, `@mentions`, `#refs`, HTML, markdown and table pipes cannot survive that filter.
- Name max 30 chars, message max 200, one entry per GitHub user per 24 hours, last 50 entries kept.
- All of this is covered by unit tests (`tests/test_teddy.py`).

## Concurrency

All three writing workflows share one concurrency group (`teddy-writes`), so only one commits at a time.
A guestbook run scans **all open guestbook issues**, so even if GitHub cancels a queued run, the next run picks up the leftovers.

## Run it yourself

```bash
python -m unittest discover -s tests -v   # 22 tests
python -m teddy render                     # redraw from saved data, offline
python -m teddy patrol                     # check the live demos from your machine
python -m teddy lesson                     # add a lesson, README block updates
GITHUB_TOKEN=... python -m teddy build     # full refresh (token enables the contribution heat map)
```

## Adding a new live demo

Add one object to `demos` in `teddy.config.json`. That is the whole change: the patrol board, the
mood and the counters pick it up on the next run.
