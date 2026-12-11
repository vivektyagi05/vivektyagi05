# The Teddy system

Teddy began as a rubber-duck debugging buddy. He became a small system because each job below solves a real problem.
If a feature does not solve a problem, it is not here.

## Jobs

| Job | Problem | Mechanism |
|---|---|---|
| **Watcher** | Free-tier demos sleep or break, and visitors click dead links | `teddy/patrol.py` opens every URL in `teddy.config.json` every 6 hours and remembers when each last answered correctly |
| **Mirror** | Third-party stat widgets die (an earlier version showed `402` errors) | `teddy/github.py` reads the GitHub API, `teddy/svg.py` draws the cards inside this repo |
| **Curator** | A profile goes stale | Project cards, the project of the week and the stack are generated from `teddy.config.json` |
| **Memory** | Bugs are fixed and the lessons are forgotten | `python -m teddy lesson` stores a lesson that appears on the profile |
| **Host** | A profile is one-way | A GitHub issue form is sanitised by `teddy/guestbook.py` and rendered into the README |

## Teddy is always in a good mood

The public page only ever shows positive, factual states. The first matching rule wins (`teddy/mood.py`):

| Mood | When |
|---|---|
| sleeping | it is night in India (22:00 to 05:00 IST) |
| buzzing | 5 or more pushes in the last 7 days |
| building (hard hat) | a push in the last 48 hours |
| happy | everything else |

There is no sad or worried state, and no streak counter. Effort is shown as **monthly output** and totals, which are fair
to a normal life with busy weeks.

## Problems stay private

- The **public live-apps board** lists only apps that answered correctly within the last 7 days, with a "verified N hours ago" label.
  An app that is temporarily down is simply not listed. Nothing red, nothing alarming.
- When an app fails **two checks in a row**, `python -m teddy alerts` fails the Actions run with a warning.
  GitHub emails the repository owner. That is the only place the problem appears.
- A slow first load on free hosting counts as working. Any answer from the server (even a login page) counts as alive.

## Data flow

```mermaid
flowchart TB
  CRON["Actions schedule, every 6 h"] --> ENG["python -m teddy build"]
  ENG --> A["github.py: user, repos, events, calendar"]
  ENG --> B["patrol.py: live apps"]
  ENG --> C["LeetCode (optional)"]
  A --> ST[("data/state.json")]
  B --> ST
  C --> ST
  ST --> R["render_all()"]
  CFG[("teddy.config.json")] --> R
  L[("data/lessons.json")] --> R
  G[("data/guestbook.json")] --> R
  R --> SV["assets/live: cards, stack, widgets"]
  R --> RD["README blocks"]
  B -. "2 failed checks" .-> AL["private alert email"]
  ISS["Guestbook issue"] --> GBK["guestbook.py: sanitise"] --> G
```

`render_all()` is a pure function of saved state, so `python -m teddy render` works offline and the tests can run it.

## Guestbook security

- Issue text is untrusted. The workflow never puts it into a shell; Python reads it through the API.
- Text is reduced to letters, digits, combining marks, emoji and `. , ! ? ' - : ; ( )`.
- Links, domains, mentions, `#refs`, HTML, markdown and table pipes cannot survive that filter.
- Name max 30 characters, message max 200, one entry per GitHub user per 24 hours, last 50 kept.
- Replies and closing the issue happen only after the commit is pushed, so no entry is lost.

## Concurrency

All writing workflows share one concurrency group, so only one commits at a time. A guestbook run scans every open
guestbook issue, so a cancelled run never loses an entry.

## Run it

```bash
python -m unittest discover -s tests -v   # automated tests
python -m teddy render                     # redraw from saved data, offline
python -m teddy patrol                     # check the live apps from your machine
python -m teddy lesson                     # add a lesson, the README updates
GITHUB_TOKEN=... python -m teddy build     # full refresh (the token enables contribution data)
```

## Change what the page shows

Edit **`teddy.config.json`** only: `projects` (cards), `demos` (live checks), `stack`, `aliases`, thresholds.
No code changes needed.
