# Teddy Engine 5.0 — Audit and release notes

## Baseline findings

The uploaded repository snapshot passed its original 28 unit tests, but the audit found several production risks:

1. The engine ran every six hours and embedded current timestamps into generated assets, encouraging timestamp-only commits.
2. The workflow push loop could finish successfully after all push attempts failed because the final `sleep` command returned zero.
3. The guestbook workflow used the same unsafe retry pattern.
4. HTTP 401, 403, and 429 were treated as healthy application responses.
5. The public live-app board could continue listing an app after its latest saved patrol result had become unhealthy.
6. Repository discoverability was labelled as "projects built", which overstated what the metric measured.
7. The configured recent-repository limit was not rendered.
8. Source fetch failures retained old values without recording whether the source was stale.
9. The static footer forced Teddy into a sleeping pose at every hour.
10. The workflow summary described alerts as private even though this repository is public and Actions logs/summaries are visible to people with repository access.

## Changes implemented

- Daily GitHub/repository intelligence workflow plus an independent six-hour service patrol.
- Real recent-repository feed ordered by GitHub `pushed_at`, excluding forks, archived repositories, and the profile repository.
- Recent public push-event feed, with API-sourced text neutralised before Markdown rendering.
- Per-source `fresh`/`stale` metadata and last-known-good data retention.
- Conservative HTTP classification, bounded retries, failure threshold cap, and recovery reset.
- Public live-app board now includes only services whose last persisted patrol status is healthy.
- Generic Actions warnings redact service names, URLs, and detailed errors because the repository is public.
- No timestamp-only commits; stable patrols do not change tracked state.
- Explicit push retry failure handling in engine and guestbook workflows.
- Updated Actions runtime versions and test gates before generated-file writes.
- Corrected repository discoverability metric naming.
- Preserved Teddy artwork/guestbook and regenerated the static footer with an awake Teddy pose.

## Verification performed on this repository copy

- Python compilation: passed.
- Unit/regression tests: 31 passed.
- Workflow YAML parsing: passed.
- Generated SVG XML parsing: passed.
- README marker validation: passed.
- Configuration JSON validation: passed.
- Offline render: passed.

## Known limitations / not claimed as complete

- This audit is against the uploaded ZIP snapshot, not the live GitHub working tree. No remote push or production Actions run was performed.
- A URL patrol proves HTTP reachability only. It does not prove database connectivity, login, AI generation, document processing, or other business workflows.
- GitHub public event feeds are limited and may omit older activity. Teddy only displays events actually returned by GitHub.
- The profile repository is public. The current warning is generic and redacted; it is not a private email/DM alert integration.
- Daily commits are conditional on genuine source/content changes. Teddy intentionally does not fabricate learning records, technology updates, or commits just to create a daily contribution.
- The first online run after deployment is needed to populate the new per-source freshness metadata and refresh the live service state.

## Deployment checklist

1. Replace the repository contents with this release, preserving the repository name `vivektyagi05` and its `main` branch.
2. In GitHub: Settings → Actions → General → Workflow permissions, allow read and write permissions for `GITHUB_TOKEN` (issue permissions are also required by the guestbook workflow).
3. Push the release to `main`.
4. Run **Teddy engine** manually once and inspect the job summary and generated recent-repository table.
5. Run **Teddy service patrol** manually once and inspect the four configured demo results.
6. Confirm the next scheduled daily and six-hour runs complete successfully.
7. Review actual app feature flows separately; do not equate an HTTP 200 homepage with full application health.
