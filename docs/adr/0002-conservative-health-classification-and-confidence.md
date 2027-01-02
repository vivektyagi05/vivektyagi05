# ADR-0002: Conservative Health Classification and Confidence Gating

## Context
Cold-starting free-tier deployments return transient timeouts or `503`s, while WAFs or rate limiters return `401`/`403`/`429`. Treating any non-exception HTTP code as healthy or showing `"100% uptime"` from a single probe misleads engineers.

## Decision
1. Classify `2xx`/`3xx` (or per-demo `success_codes`) as `up`, `401`/`403`/`429` as `degraded`, and all other responses or network errors as `down`.
2. Require `down_after` (`2`) consecutive failures for incident alerts, and show `LIVE` on public project cards only when the latest persisted status is `up`.
3. Track observation counts (`observations`) and gate reliability confidence (`unverified`, `snapshot`, `low`, `high`) without computing uptime percentages from `< 3` observations.

## Alternatives Considered
- **Treat `403`/`429` as `up`:** rejected because the application is rejecting requests.
- **Persist check timestamps on every 6-hour run:** rejected because it creates noisy no-op commits when status has not transitioned.

## Trade-offs & Verification
- **Trade-off:** Observation counts increment only on state transitions or initial checks, keeping git history clean while keeping statistical confidence explicit.
- **Verification:** Verified via `Patrol.test_classify`, `Patrol.test_run_tracks_failures_and_last_ok`, and `Patrol.test_public_list_hides_trouble_and_alerts_track_threshold`.
