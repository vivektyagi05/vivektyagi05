"""The learning loop: one honest sentence after every fixed bug, shown on the profile automatically."""
from __future__ import annotations

from .util import ROOT, read_json, write_json, utcnow

FIELDS = (
    ("project", "Which project? (optional): "),
    ("bug", "What was the bug (one line)? "),
    ("root_cause", "What was the ROOT cause? "),
    ("lesson", "What will you do differently next time? "),
)


def add_lesson(answers, root=ROOT, now=None):
    now = now or utcnow()
    clean = {k: " ".join(str(answers.get(k, "")).split())[:160] for k, _ in FIELDS}
    if not (clean["bug"] and clean["root_cause"] and clean["lesson"]):
        raise ValueError("bug, root cause and lesson are required")
    clean["date"] = now.strftime("%d %b %Y")
    path = root / "data" / "lessons.json"
    items = read_json(path, [])
    items.append(clean)
    write_json(path, items)
    return clean


def ask():
    print("🧸 Teddy is listening. Explain it simply:\n")
    return {key: input(prompt) for key, prompt in FIELDS}
