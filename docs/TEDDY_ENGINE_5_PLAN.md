# Teddy Engine — Engineering Plan

## Product goal

Teddy is a lightweight GitHub intelligence, service monitoring, and profile validation system. It publishes only verifiable information, detects service incidents accurately, maintains README integrity, and avoids artificial activity.

## Product principles

1. Evidence before presentation: every displayed metric and project detail comes from verified source repositories or APIs.
2. No fabricated activity: no synthetic learning records, technology changes, or empty commits.
3. Stable automation: unchanged data must not create commits; failed pushes must fail the workflow.
4. Correct attribution: automated commits use the repository owner's verified GitHub noreply identity (`185585908+vivektyagi05@users.noreply.github.com`).
5. Clean public profile: `README.md` presents a focused developer portfolio without internal monitoring dashboards or obsolete activity feeds.
6. Honest status: HTTP reachability is not equivalent to feature correctness or full application health.

## Architecture summary

- **Repository intelligence (daily):** GitHub user, owned/external repository metadata, contribution calendar, and optional LeetCode stats, with per-source `fresh`/`stale` tracking.
- **Service patrol (every six hours):** Configured URL checks, bounded retries, explicit HTTP classification (`up`/`degraded`/`down`), consecutive-failure tracking, and recovery detection.
- **Validation & git automation:** `python -m teddy validate` verifies config, README markers, links/assets, and featured project consistency; `teddy/git_ops.py` enforces attribution and classifies conventional commit messages.
- **CI:** Compile check, config/README validation, and automated unit/regression tests.
