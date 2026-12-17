"""Teddy is always in a good mood. The mood only changes between happy ways of being.

Rules (first match wins):
  sleepy   -> it is night in India (22:00 to 05:00 IST)
  excited  -> 5 or more pushes in the last 7 days
  building -> a push in the last 48 hours (hard hat on)
  happy    -> everything else

Problems (a failing demo, a quiet week) are never shown on the public page. A failing demo is reported through a generic GitHub Actions warning; detailed targets are omitted from public logs.
"""
from __future__ import annotations

from .util import IST, ago, parse_iso

PALETTE = {"happy": "#86efac", "excited": "#fde68a", "building": "#fbbf24", "sleepy": "#c4b5fd"}
TITLES = {"happy": "happy", "excited": "buzzing", "building": "building", "sleepy": "sleeping"}


def decide(activity, now, cfg=None, live_count=0):
    cfg = cfg or {}
    activity = activity or {}
    hour = now.astimezone(IST).hour
    pushes = activity.get("pushes_7d", 0)
    last = parse_iso(activity["last_push_at"]) if activity.get("last_push_at") else None
    since_hours = (now - last).total_seconds() / 3600 if last else None

    if hour >= cfg.get("night_from", 22) or hour < cfg.get("night_until", 5):
        mood, reason = "sleepy", "Good night! The page refreshes itself while Teddy sleeps."
    elif pushes >= cfg.get("excited_pushes_7d", 5):
        mood, reason = "excited", f"{pushes} pushes this week. Teddy is buzzing."
    elif since_hours is not None and since_hours <= cfg.get("building_hours", 48):
        mood, reason = "building", f"Building right now. Last push {ago(last, now)}."
    else:
        mood = "happy"
        reason = (f"{live_count} live apps verified working. Welcome, have a look around."
                  if live_count else "Welcome! Have a look around.")
    return {"mood": mood, "title": TITLES[mood], "reason": reason, "color": PALETTE[mood]}
