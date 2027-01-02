"""Teddy's patrol: visit every live demo and remember when it last answered correctly."""
from __future__ import annotations

import time
import urllib.error
import urllib.request
from urllib.parse import urlsplit

from .util import UA, iso


def _fetch(url, timeout):
    """Return (http_status, milliseconds). Raises on network errors or invalid schemes."""
    parsed = urlsplit(url)
    if parsed.scheme not in ("http", "https") or not parsed.netloc:
        raise ValueError(f"Invalid HTTP URL: {url}")
    req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept": "text/html,*/*"})
    start = time.monotonic()
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            resp.read(1024)
            code = resp.status
    except urllib.error.HTTPError as err:
        try:
            err.read(256)
        finally:
            err.close()
        code = err.code
    return code, int((time.monotonic() - start) * 1000)


def classify(code, success_codes=None):
    """Classify HTTP reachability conservatively; auth/rate-limit responses are not healthy."""
    allowed = set(success_codes or range(200, 400))
    if code in allowed:
        return "up"
    if code in (401, 403, 429):
        return "degraded"
    return "down"


def check(url, *, timeout=45, attempts=2, retry_wait=4, success_codes=None,
          fetch=_fetch, sleep=time.sleep):
    parsed = urlsplit(url or "")
    if parsed.scheme not in ("http", "https") or not parsed.netloc:
        return {"status": "down", "code": None, "ms": None, "error": "InvalidURL"}
    attempts = max(1, int(attempts))
    last_error, code, ms, final_status = "", None, None, "down"
    for attempt in range(attempts):
        try:
            code, ms = fetch(url, timeout)
            final_status = classify(code, success_codes)
            if final_status == "up":
                return {"status": "up", "code": code, "ms": ms, "error": ""}
            last_error = f"HTTP {code}"
        except Exception as exc:  # network errors, timeouts, DNS, TLS
            code, ms, final_status = None, None, "down"
            last_error = type(exc).__name__
        if attempt < attempts - 1:
            sleep(max(0, retry_wait))
    return {"status": final_status, "code": code, "ms": ms, "error": last_error}


def run(demos, previous, now, cfg, fetch=_fetch, sleep=time.sleep):
    """Check every demo and retain the last healthy timestamp plus a bounded failure counter."""
    before = {p["name"]: p for p in (previous or [])}
    results = []
    for demo in demos:
        res = check(demo["url"], timeout=cfg.get("timeout", 45), attempts=cfg.get("attempts", 2),
                    retry_wait=cfg.get("retry_wait", 4), success_codes=demo.get("success_codes"),
                    fetch=fetch, sleep=sleep)
        prev = before.get(demo["name"], {})
        failed = res["status"] != "up"
        previous_status = prev.get("status")
        failure_limit = max(1, int(cfg.get("down_after", 2)))
        failures = min(prev.get("fails", 0) + 1, failure_limit) if failed else 0
        # Persist timestamps only on state transitions. Stable patrols must not create noisy commits.
        changed = previous_status != res["status"] or prev.get("fails", 0) != failures
        last_ok = prev.get("last_ok_at")
        if res["status"] == "up" and (previous_status != "up" or not last_ok):
            last_ok = iso(now)
        results.append({"name": demo["name"], "repo": demo.get("repo", ""), "url": demo["url"], **res,
                        "fails": failures, "last_ok_at": last_ok,
                        "checked_at": iso(now) if changed or not prev.get("checked_at") else prev["checked_at"]})
    return results
