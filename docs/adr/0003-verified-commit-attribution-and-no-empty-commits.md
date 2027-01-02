# ADR-0003: Verified Commit Attribution and Diff-Gated Automation

## Context
Automated Teddy commits previously used `teddy-bot@users.noreply.github.com`, causing GitHub to attribute commits to an unrelated external `Teddy-bot` account and exclude them from `vivektyagi05`'s contribution history.

## Decision
1. Configure workflow git identity to `Vivek Kumar <185585908+vivektyagi05@users.noreply.github.com>`.
2. Gate every automated commit on `git diff --cached --quiet` and skip updating `updated_at` when comparable state is unchanged.
3. Verify remote `origin/main` SHA equals local `HEAD` after retryable pushes.

## Alternatives Considered
- **Personal Gmail address in public workflow logs:** rejected to preserve email privacy while maintaining verified attribution.
- **Force-push or scheduled empty commits:** rejected as artificial activity.

## Trade-offs & Verification
- **Trade-off:** Requires `contents: write` permission in Actions workflows.
- **Verification:** Tested by `IntegrityAndAutomation.test_workflows_use_verified_user_attribution` and verified live on GitHub commit `d506508`.
