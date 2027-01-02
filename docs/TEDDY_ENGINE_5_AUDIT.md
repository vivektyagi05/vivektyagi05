# Teddy Engine — Audit and release notes

## Baseline findings

1. Workflows committed as `teddy-bot <teddy-bot@users.noreply.github.com>`, breaking personal GitHub contribution attribution.
2. `README.md` failed `test_readme_has_every_block` due to removed `recent-repositories` / `recent-activity` markers while engine/config/tests still expected them.
3. `README.md` displayed oversized banners/dashboards and six projects instead of a clean developer portfolio with the four target projects (`MediCore HMS`, `CrowdSense`, `AI Generator`, `Collab-X`).
4. `http_json` and `patrol._fetch` did not explicitly close `HTTPError` streams or validate URL schemes cleanly.
5. No unified `validate` command checked config invariants, README integrity, local links/assets, or obsolete sections.

## Changes implemented

- Switched workflow commit attribution to `Vivek Kumar <185585908+vivektyagi05@users.noreply.github.com>` and added post-push remote verification.
- Removed `recent-repositories` and `recent-activity` from `README.md`, `teddy.config.json`, `teddy/engine.py`, `teddy/github.py`, `teddy/readme.py`, `tests/`, and documentation.
- Refactored `README.md` into a concise 8-section software developer portfolio featuring only `MediCore HMS`, `CrowdSense`, `AI Generator`, and `Collab-X`.
- Added `teddy/git_ops.py`, `python -m teddy validate`, `python -m teddy commit-message`, external repository metadata syncing, and strict README integrity checks.
- Fixed `HTTPError` stream closure in `teddy/util.py` and `teddy/patrol.py`, GraphQL error handling in `teddy/github.py`, and corrupt-JSON warnings in `teddy/util.py`.
