"""Shared helpers: paths, time, JSON files, HTTP. Standard library only."""
from __future__ import annotations

import json
import sys
import urllib.error
import urllib.request
from datetime import datetime, timedelta, timezone
from pathlib import Path
from urllib.parse import urlsplit
from xml.sax.saxutils import escape as _xml_escape

ROOT = Path(__file__).resolve().parent.parent
IST = timezone(timedelta(hours=5, minutes=30), "IST")
UA = "teddy-engine/5.1 (+https://github.com/vivektyagi05/vivektyagi05)"


def utcnow() -> datetime:
    return datetime.now(timezone.utc)


def parse_iso(value: str) -> datetime:
    """Parse GitHub style timestamps such as 2026-12-03T10:00:00Z."""
    return datetime.strptime(value.replace("Z", "+0000"), "%Y-%m-%dT%H:%M:%S%z")


def iso(dt: datetime) -> str:
    return dt.astimezone(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def ist_stamp(dt: datetime) -> str:
    return dt.astimezone(IST).strftime("%d %b %Y, %I:%M %p IST")


def ago(dt: datetime, now: datetime) -> str:
    seconds = max(0, int((now - dt).total_seconds()))
    if seconds < 3600:
        return f"{max(1, seconds // 60)} min ago"
    if seconds < 86400:
        return f"{seconds // 3600} h ago"
    return f"{seconds // 86400} d ago"


def xml(value) -> str:
    """Escape text for safe use inside SVG."""
    return _xml_escape(str(value), {'"': "&quot;"})


def read_json(path, default):
    try:
        with open(path, encoding="utf-8") as fh:
            return json.load(fh)
    except FileNotFoundError:
        return default
    except ValueError as exc:
        print(f"teddy: warning: invalid JSON in {path} ({exc}); using default", file=sys.stderr)
        return default


def write_text(path, text: str) -> bool:
    """Write only when the content really changed. Returns True if written."""
    target = Path(path)
    target.parent.mkdir(parents=True, exist_ok=True)
    old = target.read_text(encoding="utf-8").replace("\r\n", "\n") if target.exists() else None
    if old == text:
        return False
    with open(target, "w", encoding="utf-8", newline="\n") as fh:
        fh.write(text)
    return True


def write_json(path, obj) -> bool:
    return write_text(path, json.dumps(obj, indent=2, ensure_ascii=False) + "\n")


def _safe_url(url: str) -> str:
    parts = urlsplit(url)
    return f"{parts.scheme}://{parts.netloc}{parts.path}"


def http_json(url, *, token=None, data=None, method=None, headers=None, timeout=20):
    """Fetch JSON over HTTPS without leaking auth headers or leaving HTTP error sockets open."""
    hdrs = {"User-Agent": UA, "Accept": "application/vnd.github+json"}
    if token:
        hdrs["Authorization"] = f"Bearer {token}"
    body = None
    if data is not None:
        body = json.dumps(data).encode("utf-8")
        hdrs["Content-Type"] = "application/json"
    hdrs.update(headers or {})
    req = urllib.request.Request(url, data=body, headers=hdrs, method=method or ("POST" if body else "GET"))
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            raw = resp.read().decode("utf-8")
    except urllib.error.HTTPError as err:
        try:
            err.read(256)
        finally:
            err.close()
        raise RuntimeError(f"HTTP {err.code} from {_safe_url(url)}") from None
    return json.loads(raw) if raw.strip() else {}
