# Teddy Engine 5.0 — Engineering Plan

## Product goal

Teddy is a lightweight GitHub intelligence and profile automation system. It must publish only verifiable information, detect service incidents accurately, recover cleanly, and avoid artificial activity.

## Product principles

1. Evidence before presentation: every displayed metric comes from a named source and has a freshness boundary.
2. No fabricated activity: no synthetic learning records, technology changes, or empty commits.
3. Stable automation: unchanged data must not create commits; failed pushes must fail the workflow.
4. Separate concerns: repository intelligence, service monitoring, rendering, notifications, and guestbook processing have independent outcomes.
5. Preserve identity: retain Teddy artwork, existing visual language, flagship project cards, and guestbook.
6. Honest status: HTTP reachability is not equivalent to feature correctness or full application health.

## Target architecture

- **Repository intelligence (daily):** GitHub user/repository metadata, recent pushed repositories, recent public push activity, primary languages, discoverability checks, and source freshness.
- **Service patrol (every six hours):** configured URL checks, bounded retries, explicit HTTP classification, consecutive-failure tracking, incident transitions, and recovery detection.
- **State layer:** versioned JSON state with per-source status. Last-known-good data may be retained, but stale data must never be labelled freshly verified.
- **Renderer:** deterministic README blocks and SVG assets. Rendering must not fabricate facts and must be idempotent for unchanged input.
- **Notifications:** generic GitHub Actions warnings/summary for confirmed incidents; because the profile repository is public, detailed incident data is omitted from logs. A truly private notification channel is a future integration, not a current capability.
- **Learning log:** only explicitly entered, user-authored lessons. No automatic generation of pretend learning progress.
- **CI:** compile, unit, regression, schema, marker, SVG, and workflow checks.

## Delivery phases

### Phase 0 — Baseline and audit
- Inventory all source, config, state, assets, workflows, docs, and tests.
- Run existing test suite and record baseline.
- Identify incorrect claims and state/config mismatches.

### Phase 1 — Reliability foundation
- Fix retry/push exit handling.
- Separate engine execution from application-health outcomes.
- Add source freshness and stale-data metadata.
- Correct HTTP status classification and incident recovery semantics.
- Add safe, bounded network timeouts.

### Phase 2 — Repository intelligence
- Render the configured number of recently pushed repositories from real GitHub API data.
- Add recent push activity summaries only when event data supports them.
- Correct the meaning of repository discoverability metrics.
- Do not infer technology changes from README text or fabricate learning.

### Phase 3 — Automation redesign
- Daily repository refresh and separate six-hour service patrol.
- Commit only meaningful changes; no timestamp-only commits.
- Use descriptive commit messages based on actual changed areas.
- Fail explicitly if push retries are exhausted.

### Phase 4 — Profile and Teddy experience
- Preserve existing artwork and guestbook.
- Remove permanently sleeping footer artwork; make static footer neutral/awake.
- Add concise recent repositories and freshness context.
- Keep the profile short and evidence-based.

### Phase 5 — Verification and release
- Run all unit/regression tests and static checks.
- Test offline rendering and idempotence.
- Validate generated SVG XML and README markers.
- Review secrets, permissions, untrusted issue content, and workflow triggers.
- Produce a release checklist; deployment remains unverified until GitHub Actions runs on the real repository.

## Acceptance criteria

- A healthy service returns a healthy status only for configured success codes.
- 401/403/429 are reachable but not marked healthy; 5xx/timeouts are failures.
- A recovered service clears its consecutive failure count.
- Failed Git push attempts cannot silently pass.
- Daily runs do not create commits when there is no meaningful content change.
- Recent repositories are selected from real `pushed_at` values and exclude forks/profile repo.
- Learning records are user-authored only.
- A data-source failure preserves last-known-good data but visibly marks that source stale.
- Existing guestbook sanitisation and Teddy visual identity remain intact.
