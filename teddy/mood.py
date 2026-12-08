"""Teddy's mood is computed from real signals, never chosen by hand."""
from __future__ import annotations

from .util import parse_iso

PALETTE = {
    "happy": "#86efac", "excited": "#fde68a", "worried": "#fca5a5", "sleepy": "#c4b5fd",
}
TITLES = {"happy": "happy", "excited": "buzzing", "worried": "worried", "sleepy": "napping"}


def decide(patrol, activity, now, cfg=None, down_after=2):
    cfg = cfg or {}
    patrol = patrol or []
    activity = activity or {}
    broken = [p for p in patrol if p.get("fails", 0) >= down_after]
    last = parse_iso(activity["last_push_at"]) if activity.get("last_push_at") else None
    idle_days = (now - last).days if last else None
    pushes = activity.get("pushes_7d", 0)

    if broken:
        names = ", ".join(p["name"] for p in broken[:2]) + ("..." if len(broken) > 2 else "")
        mood, reason = "worried", f"{len(broken)} of {len(patrol)} live demos failed two patrols in a row ({names})."
    elif idle_days is not None and idle_days >= cfg.get("sleepy_days", 7):
        mood, reason = "sleepy", f"No push for {idle_days} days, so Teddy is taking a nap."
    elif pushes >= cfg.get("excited_pushes_7d", 5):
        mood, reason = "excited", f"{pushes} pushes in the last 7 days. Teddy is buzzing."
    else:
        mood = "happy"
        if patrol:
            up = sum(1 for p in patrol if p["status"] != "down")
            reason = f"{up} of {len(patrol)} live demos answered the last patrol."
        else:
            reason = "Teddy's first patrol is on its way."
    return {"mood": mood, "title": TITLES[mood], "reason": reason, "color": PALETTE[mood]}
