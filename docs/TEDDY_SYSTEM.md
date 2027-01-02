# Teddy Engine

Teddy is a standard-library Python automation, reliability, and validation engine. It separates background intelligence gathering and monitoring from a concise, visual-first public `README.md`.

## Automation jobs

| Job | Schedule | Responsibility | Commit policy |
|---|---|---|---|
| Repository intelligence | Daily (`20 3 * * *`) | Fetch GitHub user, owned/external project metadata, contribution calendar, and optional LeetCode stats; render SVG assets, incidents log, and managed README blocks | Only when verified data or generated content changes |
| Service patrol | Every 6 hours (`20 */6 * * *`) | Probe configured URLs, retry temporary failures, track incident/recovery durations, and update monitoring confidence | Only on meaningful health-state transitions or initial checks |
| CI | Pull requests and pushes to `main` | Compile Python, run `python -m teddy validate`, and run unit/regression tests | Read-only |
| Guestbook | New issue + daily safety net | Sanitise and store guestbook entries in `data/guestbook.json` | Only when a valid new entry is added |

## Reliability intelligence & health semantics

- `2xx` and `3xx` responses are considered `up` by default (configurable via `success_codes`).
- `401`, `403`, and `429` are classified as `degraded`: the host answered, but the application is not considered healthy.
- Other `4xx`, `5xx`, invalid URLs, timeouts, DNS errors, and TLS errors are classified as `down`.
- Consecutive failures are capped at `down_after` (`2`) per patrol run. Recovery resets `fails` to `0` and records `recovery_seconds`.
- Statistical confidence (`unverified`, `snapshot`, `low`, `medium`, `high`) reflects recorded observations. Teddy avoids fabricating uptime percentages from sparse checks.

## Evidence registry & incident learning

- [data/registry.json](../data/registry.json) tracks verifiable module paths, test runners, and explicit limitations for the four featured projects, validated 1-to-1 against `teddy.config.json`.
- [data/incidents.json](../data/incidents.json) captures real repository failures, root causes, and regression tests, rendered to [docs/INCIDENTS.md](INCIDENTS.md).
- Architecture Decision Records live under [docs/adr/](adr/README.md) and reproducible benchmarks under [docs/experiments/](experiments/README.md).

## README integrity

`python -m teddy validate` and `render_all()` verify:
- No obsolete `recent-repositories` or `recent-activity` blocks or headings exist.
- No personal academic resume clutter (e.g., CGPA, Education, Certifications) leaks back into the portfolio README.
- All marker blocks (`<!-- teddy:<name>:start/end -->`) are balanced and non-duplicated.
- All local file/image links in `README.md` resolve to existing repository files.
- All configured featured projects and repository URLs are present in `README.md`.

## Run locally

```bash
python -m compileall -q teddy scripts
python -m teddy validate
python -m unittest discover -s tests -v
python -m teddy render                 # offline render from saved state
python -m teddy patrol                 # check services without persisting
python -m teddy patrol --persist       # persist incident/recovery transitions
python -m teddy build --no-patrol      # refresh GitHub data without service checks
python scripts/benchmark_engine.py     # reproducible render benchmark
```
