"""Teddy's patrol: visit every live demo and decide whether it is up, waking up, or down."""
from __future__ import annotations

import time
import urllib.error
import urllib.request

from .util import UA, iso


def _fetch(url, timeout):
    """Return (http_status, milliseconds). Raises on network errors."""
    req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept": "text/html,*/*"})
    start = time.monotonic()
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            resp.read(1024)
            code = resp.status
    except urllib.error.HTTPError as err:
        code = err.code
    return code, int((time.monotonic() - start) * 1000)


def classify(code, ms, slow_ms):
    """up: answered fast | waking: answered but slow (free-tier cold start) | down: error status."""
    if code in (401, 403, 429) or 200 <= code < 400:       # protected or rate-limited still means alive
        return "waking" if ms > slow_ms else "up"
    return "down"


def check(url, *, timeout=45, attempts=2, retry_wait=4, slow_ms=8000, fetch=_fetch, sleep=time.sleep):
    last_error, code, ms = "", None, None
    for attempt in range(attempts):
        try:
            code, ms = fetch(url, timeout)
            status = classify(code, ms, slow_ms)
            if status != "down":
                return {"status": status, "code": code, "ms": ms, "error": ""}
            last_error = f"HTTP {code}"
        except Exception as exc:  # network errors, timeouts, DNS, TLS
            code, ms, last_error = None, None, type(exc).__name__
        if attempt < attempts - 1:
            sleep(retry_wait)
    return {"status": "down", "code": code, "ms": ms, "error": last_error}


def run(demos, previous, now, cfg, fetch=_fetch, sleep=time.sleep):
    """Check every demo; count consecutive failed patrols so one bad moment does not raise an alarm."""
    before = {p["name"]: p for p in (previous or [])}
    results = []
    for demo in demos:
        res = check(demo["url"], timeout=cfg.get("timeout", 45), attempts=cfg.get("attempts", 2),
                    retry_wait=cfg.get("retry_wait", 4), slow_ms=cfg.get("slow_ms", 8000), fetch=fetch, sleep=sleep)
        fails = before.get(demo["name"], {}).get("fails", 0) + 1 if res["status"] == "down" else 0
        results.append({"name": demo["name"], "repo": demo.get("repo", ""), "url": demo["url"], **res,
                        "fails": fails, "checked_at": iso(now)})
    return results
