# Incident & Failure Learning Log

_Structured postmortems of real failures observed in this repository, paired with root causes and regression tests._

## INC-001: Automated Teddy commits did not appear on owner's GitHub contribution graph (resolved)

- **Date:** 2027-01-01
- **Root cause:** Workflows configured git user.name='teddy-bot' and user.email='teddy-bot@users.noreply.github.com', which GitHub attributed to an unrelated external 'Teddy-bot' account.
- **Impact:** Daily repository intelligence and patrol commits were excluded from vivektyagi05's contribution history.
- **Resolution:** Switched ci/engine/patrol/guestbook workflows to Vivek Kumar <185585908+vivektyagi05@users.noreply.github.com> and added git_ops.check_attribution().
- **Regression test:** `tests/test_teddy.py::IntegrityAndAutomation.test_workflows_use_verified_user_attribution`

## INC-002: CI and Teddy Engine workflows failed after manual README edit (resolved)

- **Date:** 2027-01-01
- **Root cause:** Obsolete recent-repositories and recent-activity marker blocks were removed from README.md while engine.py, config, and test_readme_has_every_block still required them.
- **Impact:** CI runs 53163907198 and 53163907023 failed on commit a3a878e.
- **Resolution:** Removed obsolete recent-activity/repository generation across engine, github, readme, config, docs, and tests, and added validate_readme_integrity().
- **Regression test:** `tests/test_teddy.py::IntegrityAndAutomation.test_readme_integrity_catches_forbidden_and_broken_links`

## INC-003: HTTP error responses leaked unclosed sockets and auth/rate-limit codes looked healthy (resolved)

- **Date:** 2026-12-26
- **Root cause:** patrol._fetch and util.http_json caught HTTPError without closing the error response handle, and earlier versions did not separate 401/403/429 as degraded.
- **Impact:** Potential ResourceWarning socket leaks and misleading health classification under rate limiting or auth gates.
- **Resolution:** Explicitly closed HTTPError streams, validated URL schemes, and classified 401/403/429 as degraded with bounded down_after thresholds.
- **Regression test:** `tests/test_teddy.py::Patrol.test_classify`
