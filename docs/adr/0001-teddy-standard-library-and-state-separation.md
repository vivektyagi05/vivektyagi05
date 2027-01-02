# ADR-0001: Standard-Library Engine and State/Render Separation

## Context
Profile automation runs frequently in GitHub Actions and locally on Windows/Linux. External third-party image widgets fail unpredictably (`402`/`5xx`) and dependency-heavy scrapers break across Python versions.

## Decision
1. Implement Teddy Engine using **Python standard library only** (`urllib`, `json`, `xml.sax.saxutils`, `pathlib`, `unittest`).
2. Separate network data acquisition (`refresh_state`) from pure deterministic asset/README generation (`render_all`) via versioned `data/state.json`.
3. Retain last-known-good data when a source fails, marking it `stale` in `sources` without erasing previous values.

## Alternatives Considered
- **External SVG badge/stat services:** rejected due to third-party outages and lack of control over accuracy.
- **Third-party HTTP/SVG libraries:** rejected to avoid supply-chain churn and setup overhead in ephemeral CI runners.

## Trade-offs & Verification
- **Trade-off:** SVG layouts are hand-authored in Python (`teddy/art.py`, `teddy/svg.py`), requiring XML validation tests.
- **Verification:** Tested offline via `python -m teddy render` and `FullBuild.test_failed_source_is_marked_stale_without_erasing_last_good_data`.
