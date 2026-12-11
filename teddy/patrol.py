"""Teddy's patrol: visit every live demo and remember when it last answered correctly."""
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


def classify(code):
    """A page that answers (even a login wall or a rate limit) is alive. Slow first loads are normal on free hosting."""
    return "up" if code in (401, 403, 429) or 200 <= code < 400 else "down"


def check(url, *, timeout=45, attempts=2, retry_wait=4, fetch=_fetch, sleep=time.sleep):
    last_error, code, ms = "", None, None
    for attempt in range(attempts):
        try:
            code, ms = fetch(url, timeout)
            if classify(code) == "up":
                return {"status": "up", "code": code, "ms": ms, "error": ""}
            last_error = f"HTTP {code}"
        except Exception as exc:  # network errors, timeouts, DNS, TLS
            code, ms, last_error = None, None, type(exc).__name__
        if attempt < attempts - 1:
            sleep(retry_wait)
    return {"status": "down", "code": code, "ms": ms, "error": last_error}


def run(demos, previous, now, cfg, fetch=_fetch, sleep=time.sleep):
    """Check every demo. Keeps `last_ok_at` (what the public board shows) and a private failure counter."""
    before = {p["name"]: p for p in (previous or [])}
    results = []
    for demo in demos:
        res = check(demo["url"], timeout=cfg.get("timeout", 45), attempts=cfg.get("attempts", 2),
                    retry_wait=cfg.get("retry_wait", 4), fetch=fetch, sleep=sleep)
        prev = before.get(demo["name"], {})
        down = res["status"] == "down"
        results.append({"name": demo["name"], "repo": demo.get("repo", ""), "url": demo["url"], **res,
                        "fails": prev.get("fails", 0) + 1 if down else 0,
                        "last_ok_at": prev.get("last_ok_at") if down else iso(now),
                        "checked_at": iso(now)})
    return results
