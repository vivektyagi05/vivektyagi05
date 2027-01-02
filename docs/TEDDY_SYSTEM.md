# Teddy Engine

Teddy is a lightweight GitHub intelligence, service patrol, and profile validation system written in standard-library Python. It keeps the public `README.md` focused and clean while automating metadata sync, service health checks, and verified git operations in the background.

## Automation jobs

| Job | Schedule | Responsibility | Commit policy |
|---|---|---|---|
| Repository intelligence | Daily (`20 3 * * *`) | Fetch GitHub user, owned/external project metadata, contribution calendar, and optional LeetCode stats; render SVG assets and sync featured project block | Only when verified data or generated content changes |
| Service patrol | Every 6 hours (`20 */6 * * *`) | Check configured demo URLs, retry temporary failures, track incident transitions and recovery | Only on a meaningful health-state transition or confirmed incident update |
| CI | Pull requests and pushes to `main` | Compile Python, run `python -m teddy validate`, and run unit/regression tests | Read-only |
| Guestbook | New issue + daily safety net | Sanitise and store guestbook entries in `data/guestbook.json` | Only when a valid new entry is added |

## Health semantics

- `2xx` and `3xx` responses are considered `up` by default (configurable via `success_codes`).
- `401`, `403`, and `429` are classified as `degraded`: the host answered, but the application is not considered healthy.
- `4xx` other than configured success codes, `5xx`, invalid URLs, timeouts, DNS errors, and TLS errors are classified as `down`.
- Each check uses bounded retries. Consecutive failures are capped at `down_after` per patrol run.
- A recovered `2xx`/`3xx` response resets the failure counter to `0`.
- A homepage check proves HTTP reachability only; it does not prove database connectivity, authentication, or full application workflows.

## Data freshness and repository intelligence

GitHub and LeetCode sources are tracked independently in `data/state.json` under `sources`. If a fetch fails, Teddy retains last-known-good values and marks that source `stale`. The snapshot timestamp (`updated_at`) changes only when meaningful state changes, preventing timestamp-only commits.

Featured project metadata (including collaborative external repositories such as `SudarshanAg31/Collab-X`) is validated against `teddy.config.json` and recorded under `featured_projects` in `data/state.json`.

## README integrity

`python -m teddy validate` and `render_all()` verify:
- No obsolete `recent-repositories` or `recent-activity` blocks or headings exist.
- All marker blocks (`<!-- teddy:<name>:start/end -->`) are balanced and non-duplicated.
- All local file/image links in `README.md` resolve to existing repository files.
- All configured featured projects and repository URLs are present in `README.md`.

## Commit attribution

Automated workflows commit with `Vivek Kumar <185585908+vivektyagi05@users.noreply.github.com>` to `main` so commits carry verified account attribution, and verify remote branch state after pushing.

## Run locally

```bash
python -m compileall -q teddy scripts
python -m teddy validate
python -m unittest discover -s tests -v
python -m teddy render                 # offline render from saved state
python -m teddy patrol                 # check services without persisting
python -m teddy patrol --persist       # persist incident/recovery transitions
python -m teddy build --no-patrol      # refresh GitHub data without service checks
```
