# Teddy Engine 5.0

Teddy is a small GitHub intelligence and profile automation system. It keeps the existing Teddy artwork and guestbook, but separates repository refresh from service monitoring so one temporary outage cannot make the entire engine look broken.

## Automation jobs

| Job | Schedule | Responsibility | Commit policy |
|---|---|---|---|
| Repository intelligence | Daily | Fetch GitHub profile, repositories, public push activity and optional LeetCode data; render README and SVG assets | Only when verified data or generated content changes |
| Service patrol | Every 6 hours | Check configured demo URLs, retry temporary failures, track incident transitions and recovery | Only on a meaningful health-state transition or confirmed incident update |
| CI | Pull requests and relevant pushes | Compile Python and run unit/regression tests | Read-only |
| Guestbook | New issue + daily safety net | Sanitise and process guestbook entries | Only when a valid new entry is added |

## Health semantics

- `2xx` and `3xx` responses are considered healthy by default. A demo may override accepted codes with `success_codes` in `teddy.config.json`.
- `401`, `403`, and `429` are classified as degraded: the host answered, but the application is not considered healthy.
- `4xx` other than the configured success codes, `5xx`, timeouts, DNS errors and TLS errors are not healthy.
- Each check uses bounded retries. Consecutive failures are counted per patrol run, not per HTTP request.
- A recovered `2xx`/`3xx` response clears the failure counter. The public board never advertises an app while its last persisted patrol status is not `up`; the displayed age is the duration since the last status transition, not the exact time of every successful poll.
- A homepage check proves HTTP availability only. It does not prove database connectivity, authentication, AI generation, or other business workflows.

## Data freshness

GitHub and LeetCode sources are tracked independently in `data/state.json` under `sources`. If a fetch fails, Teddy keeps last-known-good values and marks that source `stale`; stale values are not described as freshly fetched. The snapshot timestamp changes only when source data or meaningful state changes, avoiding timestamp-only commits.

## Repository intelligence

The recent-repository table is selected from the GitHub API's actual `pushed_at` values. Forks, archived repositories, and the profile repository are excluded. Public push events may provide a short recent-activity feed; if GitHub does not return event data, Teddy does not invent activity.

The repository health score is a discoverability measure (description + at least three topics), not a count of projects built. The dashboard labels it accordingly.

## Learning records

`python -m teddy lesson` asks the owner to enter a real bug, root cause, and lesson. Teddy never invents learning milestones or changes technology claims automatically.

## Notifications and workflow status

Service incidents are written as generic GitHub Actions warnings and a job summary. This repository is public, so target names, URLs, and detailed errors are intentionally omitted from workflow logs; the current implementation does not claim to provide a private notification channel. An application outage is a monitoring result, not an engine crash, so the alert command does not force a nonzero process exit. Python errors, test failures, and exhausted Git push retries still fail their respective jobs.

## Run locally

```bash
python -m compileall -q teddy scripts
python -m unittest discover -s tests -v
python -m teddy render                 # offline render from saved state
python -m teddy patrol                # check services without persisting
python -m teddy patrol --persist      # persist incident/recovery transitions
python -m teddy build --no-patrol     # refresh GitHub data without service checks
python -m teddy lesson               # enter a real learning record
```

## Security and reliability

- Guestbook issue content is fetched through the GitHub API and sanitised before rendering; it is never interpolated into shell commands.
- Workflow permissions are scoped to the required contents/issues operations.
- Writers share a concurrency group to avoid racing README and state changes.
- Push retries are bounded and explicitly fail if all attempts fail.
- No commit is created when the staged content is unchanged.
