# EXP-001: Render Determinism, Idempotence, and SVG Footprint

## Objective
Verify that Teddy Engine's offline render pipeline (`engine.build(..., network=False)`) executes deterministically, produces byte-identical outputs across repeated runs (preventing spurious git diffs), and keeps generated SVG assets lightweight.

## Methodology
Run [scripts/benchmark_engine.py](../../scripts/benchmark_engine.py) against a temporary isolated copy of `README.md`, `teddy.config.json`, `data/`, `docs/`, and `assets/` for `10` iterations at a fixed UTC timestamp, then run one additional verification pass to assert byte-level idempotence of `data/state.json` and `README.md`.

## Measured Results (Python 3.14 on Windows)

- **Iterations:** `10`
- **Render latency:** min `74.81 ms`, avg `95.7 ms`, max `185.82 ms`
- **Byte-level idempotence (`state.json` and `README.md`):** `True`
- **Total generated live SVG footprint:** `42,263 B` (~41.3 KB across 8 SVGs)

| Generated SVG | Size (bytes) |
|---|---:|
| `assets/live/cards/aigen.svg` | 3,756 |
| `assets/live/cards/medicore.svg` | 3,911 |
| `assets/live/cards/crowdsense.svg` | 3,927 |
| `assets/live/cards/collabx.svg` | 3,930 |
| `assets/live/patrol.svg` | 2,650 |
| `assets/live/stack.svg` | 6,499 |
| `assets/live/teddy-live.svg` | 7,228 |
| `assets/live/dashboard.svg` | 10,362 |

## Limitations
- Latency measurements depend on host disk I/O and local OS caching; CI Linux runners will show different absolute timings.
