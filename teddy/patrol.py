"""Teddy's patrol: HTTP reachability checks, transition tracking, and honest reliability summaries."""
from __future__ import annotations

import time
import urllib.error
import urllib.request
from urllib.parse import urlsplit

from .util import UA, iso, parse_iso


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


def _confidence_label(observations: int) -> str:
    if observations <= 0:
        return "unverified"
    if observations < 3:
        return "snapshot"
    if observations < 10:
        return "low"
    if observations < 30:
        return "medium"
    return "high"


def summarize_reliability(patrol_rows: list[dict], expected_demos: int | None = None) -> dict:
    """Compute honest monitoring totals without fabricating uptime percentages from sparse checks."""
    rows = patrol_rows or []
    up = sum(1 for r in rows if r.get("status") == "up")
    degraded = sum(1 for r in rows if r.get("status") == "degraded")
    down = sum(1 for r in rows if r.get("status") == "down")
    checked = len(rows)
    unmonitored = max(0, (expected_demos or checked) - checked)
    total_obs = sum(int(r.get("observations") or (1 if r.get("checked_at") else 0)) for r in rows)
    latencies = [r["ms"] for r in rows if r.get("status") == "up" and isinstance(r.get("ms"), int)]
    avg_up_ms = round(sum(latencies) / len(latencies)) if latencies else None

    if checked == 0:
        confidence = "unverified"
    elif total_obs < max(3, checked * 3):
        confidence = "snapshot"
    elif total_obs < checked * 10:
        confidence = "low"
    else:
        confidence = "high"

    return {
        "total": expected_demos if expected_demos is not None else checked,
        "checked": checked,
        "up": up,
        "degraded": degraded,
        "down": down,
        "unmonitored": unmonitored,
        "avg_up_ms": avg_up_ms,
        "confidence": confidence,
    }


def run(demos, previous, now, cfg, fetch=_fetch, sleep=time.sleep):
    """Check every demo and record transition timestamps and recovery duration without noisy commits."""
    before = {p["name"]: p for p in (previous or [])}
    results = []
    for demo in demos:
        res = check(
            demo["url"],
            timeout=cfg.get("timeout", 45),
            attempts=cfg.get("attempts", 2),
            retry_wait=cfg.get("retry_wait", 4),
            success_codes=demo.get("success_codes"),
            fetch=fetch,
            sleep=sleep,
        )
        prev = before.get(demo["name"], {})
        failed = res["status"] != "up"
        previous_status = prev.get("status")
        failure_limit = max(1, int(cfg.get("down_after", 2)))
        failures = min(prev.get("fails", 0) + 1, failure_limit) if failed else 0

        # Persist changes only on state transitions or first observation to prevent noisy commits.
        changed = previous_status != res["status"] or prev.get("fails", 0) != failures or not prev.get("checked_at")
        last_ok = prev.get("last_ok_at")
        if res["status"] == "up" and (previous_status != "up" or not last_ok):
            last_ok = iso(now)

        last_incident_at = prev.get("last_incident_at")
        recovery_seconds = prev.get("recovery_seconds")
        if failed and previous_status in (None, "up"):
            last_incident_at = iso(now)
        elif not failed and previous_status in ("down", "degraded") and last_incident_at:
            recovery_seconds = max(0, int((now - parse_iso(last_incident_at)).total_seconds()))

        prev_obs = int(prev.get("observations") or (1 if prev.get("checked_at") else 0))
        observations = prev_obs + (1 if changed else 0)

        entry = {
            "name": demo["name"],
            "repo": demo.get("repo", ""),
            "url": demo["url"],
            "status": res["status"] if changed else prev.get("status", res["status"]),
            "code": res["code"] if changed else prev.get("code", res["code"]),
            "ms": res["ms"] if changed else prev.get("ms", res["ms"]),
            "error": res["error"] if changed else prev.get("error", res["error"]),
            "fails": failures,
            "last_ok_at": last_ok,
            "checked_at": iso(now) if changed else prev["checked_at"],
            "observations": observations,
            "confidence": _confidence_label(observations),
        }
        if last_incident_at:
            entry["last_incident_at"] = last_incident_at
        if recovery_seconds is not None:
            entry["recovery_seconds"] = recovery_seconds
        results.append(entry)
    return results
