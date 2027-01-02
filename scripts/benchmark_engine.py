"""Reproducible benchmark for Teddy Engine rendering speed, determinism, and SVG byte footprint."""
from __future__ import annotations

import os
import shutil
import sys
import tempfile
import time
from datetime import datetime, timezone
from pathlib import Path

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from teddy import engine  # noqa: E402
from teddy.util import ROOT  # noqa: E402


def run_benchmark(iterations: int = 10) -> dict:
    tmp = Path(tempfile.mkdtemp(prefix="teddy_bench_"))
    try:
        shutil.copy(ROOT / "README.md", tmp / "README.md")
        shutil.copy(ROOT / "teddy.config.json", tmp / "teddy.config.json")
        shutil.copytree(ROOT / "data", tmp / "data")
        shutil.copytree(ROOT / "docs", tmp / "docs")
        shutil.copytree(ROOT / "assets", tmp / "assets")

        fixed_now = datetime(2027, 1, 2, 12, 0, 0, tzinfo=timezone.utc)
        timings_ms: list[float] = []
        for _ in range(iterations):
            t0 = time.perf_counter()
            engine.build(tmp, network=False, now=fixed_now)
            timings_ms.append((time.perf_counter() - t0) * 1000)

        before_state = (tmp / "data" / "state.json").read_bytes()
        before_readme = (tmp / "README.md").read_bytes()
        engine.build(tmp, network=False, now=fixed_now)
        idempotent = (
            before_state == (tmp / "data" / "state.json").read_bytes()
            and before_readme == (tmp / "README.md").read_bytes()
        )

        svg_sizes = {
            p.relative_to(tmp).as_posix(): p.stat().st_size
            for p in sorted((tmp / "assets" / "live").rglob("*.svg"))
        }
        return {
            "iterations": iterations,
            "min_ms": round(min(timings_ms), 2),
            "avg_ms": round(sum(timings_ms) / len(timings_ms), 2),
            "max_ms": round(max(timings_ms), 2),
            "idempotent": idempotent,
            "total_live_svg_bytes": sum(svg_sizes.values()),
            "svg_sizes": svg_sizes,
        }
    finally:
        shutil.rmtree(tmp)


if __name__ == "__main__":
    res = run_benchmark()
    print(
        f"iterations={res['iterations']} min={res['min_ms']}ms avg={res['avg_ms']}ms "
        f"max={res['max_ms']}ms idempotent={res['idempotent']} total_svg_bytes={res['total_live_svg_bytes']}"
    )
    for name, size in res["svg_sizes"].items():
        print(f"  {name}: {size} B")
