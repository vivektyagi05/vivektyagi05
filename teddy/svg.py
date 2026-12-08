"""Self-hosted live widgets. Everything the README shows is drawn here, so nothing depends on a third-party image service."""
from __future__ import annotations

from datetime import date

from .art import SANS, FONT, heart, svg, teddy
from .util import ago, ist_stamp, parse_iso, xml

LANG_COLORS = {
    "JavaScript": "#f1e05a", "Python": "#3572A5", "Java": "#b07219", "TypeScript": "#3178c6", "HTML": "#e34c26",
    "CSS": "#8b6cc9", "C": "#8a8a8a", "C++": "#f34b7d", "Dart": "#00B4AB", "Jupyter Notebook": "#DA5B0B", "Shell": "#89e051",
}
FALLBACK = ["#f9a8d4", "#7dd3fc", "#86efac", "#fde68a", "#c4b5fd", "#fdba74", "#5eead4"]
HEAT = ["#1e2140", "#5b2a86", "#a23d9e", "#e0559b", "#fbcfe8"]
STATUS_STYLE = {"up": ("#4ade80", "UP"), "waking": ("#fbbf24", "WAKING"), "down": ("#f87171", "DOWN"), "pending": ("#64748b", "PENDING")}
CARD = "#0f1226"
BORDER = "#2a2f55"


def _card(w, h, inner, defs=""):
    body = f'<rect x="0.5" y="0.5" width="{w - 1}" height="{h - 1}" rx="20" fill="{CARD}" stroke="{BORDER}"/>{inner}'
    return svg(w, h, body, defs)


def _lang_color(name, i):
    return LANG_COLORS.get(name, FALLBACK[i % len(FALLBACK)])


# ------------------------------------------------------------ Teddy live
def render_teddy_live(verdict, stats, now):
    accent = verdict["color"]
    mood = verdict["mood"]
    chips = [
        ("DEMOS UP", stats.get("demos", "pending")),
        ("PUSHES · 7 DAYS", stats.get("pushes", "-")),
        ("LAST PUSH", stats.get("last_push", "-")),
        ("PATROL TIME", stats.get("checked", "-")),
    ]
    chip_svg = ""
    x = 262
    for i, (label, value) in enumerate(chips):
        w = 150 if i < 3 else 218
        chip_svg += (f'<rect x="{x}" y="164" width="{w}" height="46" rx="12" fill="#171b3a" stroke="{BORDER}"/>'
                     f'<text x="{x + 12}" y="181" font-family="{FONT}" font-size="10.5" letter-spacing="1.2" fill="#8b93b8">{xml(label)}</text>'
                     f'<text x="{x + 12}" y="201" font-family="{SANS}" font-size="16" font-weight="700" fill="{accent}">{xml(value)}</text>')
        x += w + 10
    defs = (f'<linearGradient id="tl" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#171436"/><stop offset="1" stop-color="#2b2461"/></linearGradient>'
            f'<radialGradient id="gl" cx="0.5" cy="0.5" r="0.5"><stop offset="0" stop-color="{accent}" stop-opacity="0.32"/><stop offset="1" stop-color="{accent}" stop-opacity="0"/></radialGradient>')
    inner = (f'<rect x="1" y="1" width="998" height="238" rx="20" fill="url(#tl)"/>'
             f'<circle cx="125" cy="125" r="115" fill="url(#gl)"/>'
             f'{teddy(125, 74, 0.78, mood=mood, wave=(mood == "excited"))}'
             f'{heart(215, 56, 0.5, accent, 3.0, 0)}'
             f'<text x="262" y="48" font-family="{FONT}" font-size="12" letter-spacing="3" fill="{accent}">TEDDY · LIVE MOOD</text>'
             f'<text x="262" y="96" font-family="{SANS}" font-size="40" font-weight="800" fill="#f8fafc">Teddy is <tspan fill="{accent}">{xml(verdict["title"])}</tspan></text>'
             f'<text x="262" y="132" font-family="{SANS}" font-size="16.5" fill="#cbd5e1">{xml(verdict["reason"])}</text>{chip_svg}')
    return svg(1000, 240, inner, defs)


# ------------------------------------------------------------ patrol board
def render_patrol(results, now):
    rows = results or []
    h = 156 + max(len(rows), 1) * 40
    inner = (f'<text x="32" y="46" font-family="{SANS}" font-size="22" font-weight="800" fill="#f9a8d4">Live demo patrol</text>'
             f'<text x="32" y="68" font-family="{SANS}" font-size="13.5" fill="#94a3b8">Teddy opens each deployed project, retries once, and only sounds the alarm after two failed patrols in a row.</text>'
             f'<line x1="32" y1="84" x2="968" y2="84" stroke="{BORDER}"/>'
             f'<text x="64" y="104" font-family="{FONT}" font-size="11" letter-spacing="1.5" fill="#64748b">PROJECT</text>'
             f'<text x="560" y="104" font-family="{FONT}" font-size="11" letter-spacing="1.5" fill="#64748b">STATUS</text>'
             f'<text x="700" y="104" font-family="{FONT}" font-size="11" letter-spacing="1.5" fill="#64748b">HTTP</text>'
             f'<text x="790" y="104" font-family="{FONT}" font-size="11" letter-spacing="1.5" fill="#64748b">RESPONSE</text>')
    if not rows:
        inner += f'<text x="64" y="146" font-family="{SANS}" font-size="15" fill="#94a3b8">Waiting for Teddy\'s first patrol (it runs every 6 hours).</text>'
    for i, r in enumerate(rows):
        y = 132 + i * 40
        color, label = STATUS_STYLE.get(r["status"], STATUS_STYLE["pending"])
        host = r["url"].split("//", 1)[-1].rstrip("/")
        code = r.get("code")
        ms = r.get("ms")
        speed = "-" if ms is None else (f"{ms / 1000:.1f} s" if ms >= 1000 else f"{ms} ms")
        inner += (f'<circle cx="44" cy="{y}" r="6" fill="{color}"><animate attributeName="opacity" values="1;0.45;1" dur="2.4s" repeatCount="indefinite"/></circle>'
                  f'<text x="64" y="{y - 2}" font-family="{SANS}" font-size="15.5" font-weight="700" fill="#e2e8f0">{xml(r["name"])}</text>'
                  f'<text x="64" y="{y + 14}" font-family="{FONT}" font-size="11.5" fill="#64748b">{xml(host[:62])}</text>'
                  f'<text x="560" y="{y + 4}" font-family="{FONT}" font-size="14" font-weight="700" fill="{color}">{label}</text>'
                  f'<text x="700" y="{y + 4}" font-family="{FONT}" font-size="14" fill="#cbd5e1">{code if code else "-"}</text>'
                  f'<text x="790" y="{y + 4}" font-family="{FONT}" font-size="14" fill="#cbd5e1">{xml(speed)}</text>')
    stamp = ist_stamp(now)
    inner += (f'<text x="32" y="{h - 22}" font-family="{FONT}" font-size="11.5" fill="#64748b">last patrol {xml(stamp)} · WAKING = answered slowly (free hosting cold start)</text>')
    return _card(1000, h, inner)


# ------------------------------------------------------------ dashboard
def _chip(x, y, w, label, value, color):
    return (f'<rect x="{x}" y="{y}" width="{w}" height="62" rx="12" fill="#171b3a" stroke="{BORDER}"/>'
            f'<text x="{x + 12}" y="{y + 22}" font-family="{FONT}" font-size="10" letter-spacing="1.2" fill="#8b93b8">{xml(label)}</text>'
            f'<text x="{x + 12}" y="{y + 49}" font-family="{SANS}" font-size="24" font-weight="800" fill="{color}">{xml(value)}</text>')


def _languages(langs, y):
    total = sum(c for _, c in langs) or 1
    top = langs[:7]
    rest = sum(c for _, c in langs[7:])
    items = top + ([("Other", rest)] if rest else [])
    out = (f'<text x="32" y="{y}" font-family="{SANS}" font-size="15" font-weight="700" fill="#f9a8d4">Languages</text>'
           f'<text x="118" y="{y}" font-family="{SANS}" font-size="12.5" fill="#8b93b8">share of my public repos by primary language</text>')
    x, bar_y = 32.0, y + 14
    legend = ""
    lx, ly = 32, bar_y + 40
    for i, (name, count) in enumerate(items):
        w = 936 * count / total
        color = _lang_color(name, i)
        out += f'<rect x="{x:.1f}" y="{bar_y}" width="{max(w - 2, 2):.1f}" height="14" rx="4" fill="{color}"/>'
        x += w
        pct = round(100 * count / total)
        label = f"{name} {pct}%"
        if lx + 24 + len(label) * 8 > 968:
            lx, ly = 32, ly + 22
        legend += (f'<circle cx="{lx + 5}" cy="{ly - 4}" r="5" fill="{color}"/>'
                   f'<text x="{lx + 16}" y="{ly}" font-family="{SANS}" font-size="13" fill="#cbd5e1">{xml(label)}</text>')
        lx += 30 + len(label) * 8
    return out + legend


def _heatmap(cells, y):
    out = (f'<text x="32" y="{y}" font-family="{SANS}" font-size="15" font-weight="700" fill="#f9a8d4">Contributions · last year</text>')
    left, top, size, gap = 62, y + 36, 14, 3
    if not cells:
        for col in range(53):
            for row in range(7):
                out += f'<rect x="{left + col * (size + gap)}" y="{top + row * (size + gap)}" width="{size}" height="{size}" rx="3" fill="{HEAT[0]}"/>'
        out += f'<text x="500" y="{top + 62}" text-anchor="middle" font-family="{SANS}" font-size="15" fill="#cbd5e1">Teddy draws this after his first run on GitHub Actions</text>'
        return out, top + 7 * (size + gap)
    first = date.fromisoformat(cells[0][0])
    offset = (first.weekday() + 1) % 7          # GitHub weeks start on Sunday
    last_month, last_col = None, -9
    for idx, (d, count, lvl) in enumerate(cells):
        col, row = divmod(idx + offset, 7)
        day = date.fromisoformat(d)
        if day.month != last_month and col - last_col >= 3 and day.day <= 7 + 7:
            out += f'<text x="{left + col * (size + gap)}" y="{top - 8}" font-family="{FONT}" font-size="11" fill="#8b93b8">{day.strftime("%b")}</text>'
            last_month, last_col = day.month, col
        out += (f'<rect x="{left + col * (size + gap)}" y="{top + row * (size + gap)}" width="{size}" height="{size}" rx="3" fill="{HEAT[lvl]}">'
                f'<title>{count} contributions on {d}</title></rect>')
    for row, name in ((1, "Mon"), (3, "Wed"), (5, "Fri")):
        out += f'<text x="32" y="{top + row * (size + gap) + 11}" font-family="{FONT}" font-size="10.5" fill="#64748b">{name}</text>'
    bottom = top + 7 * (size + gap)
    out += f'<text x="802" y="{bottom + 22}" font-family="{FONT}" font-size="11" fill="#8b93b8">less</text>'
    for i in range(5):
        out += f'<rect x="{836 + i * 18}" y="{bottom + 11}" width="13" height="13" rx="3" fill="{HEAT[i]}"/>'
    out += f'<text x="932" y="{bottom + 22}" font-family="{FONT}" font-size="11" fill="#8b93b8">more</text>'
    return out, bottom


def render_dashboard(user, repos, langs, calendar, leetcode, health, now):
    user = user or {}
    stars = sum(r.get("stars", 0) for r in repos)
    cal = calendar or {}
    lc = (leetcode or {}).get("all")
    chips = [
        ("PUBLIC REPOS", user.get("public_repos", len(repos)), "#7dd3fc"),
        ("STARS", stars, "#fde68a"),
        ("FOLLOWERS", user.get("followers", "-"), "#f9a8d4"),
        ("CONTRIBS · 1Y", cal.get("total", "-"), "#86efac"),
        ("STREAK", f'{cal["current"]} d' if "current" in cal else "-", "#fdba74"),
        ("BEST STREAK", f'{cal["longest"]} d' if "longest" in cal else "-", "#c4b5fd"),
        ("LEETCODE", lc if lc is not None else "-", "#fbbf24"),
    ]
    inner = (f'<text x="32" y="40" font-family="{SANS}" font-size="22" font-weight="800" fill="#f8fafc">My GitHub pulse</text>'
             f'<text x="236" y="40" font-family="{SANS}" font-size="13.5" fill="#8b93b8">numbers read from the GitHub API by my own code, not by a third-party widget</text>')
    w = 128
    for i, (label, value, color) in enumerate(chips):
        inner += _chip(32 + i * (w + 6.7), 58, w, label, value, color)
    inner += _languages(langs, 160)
    heat, bottom = _heatmap(cal.get("cells"), 262)
    inner += heat
    foot = bottom + 62
    inner += (f'<line x1="32" y1="{foot - 24}" x2="968" y2="{foot - 24}" stroke="{BORDER}"/>'
              f'<text x="32" y="{foot}" font-family="{FONT}" font-size="12" fill="#8b93b8">shelf health </text>'
              f'<text x="130" y="{foot}" font-family="{FONT}" font-size="12" font-weight="700" fill="#86efac">{health["percent"]}%</text>'
              f'<text x="168" y="{foot}" font-family="{FONT}" font-size="12" fill="#64748b">(repos with a description and 3+ topics)  ·  updated {xml(ist_stamp(now))}</text>')
    return _card(1000, foot + 24, inner)
