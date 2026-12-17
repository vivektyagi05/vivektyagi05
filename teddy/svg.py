"""Self-hosted widgets. Everything on the profile is drawn here, so nothing depends on a third-party image service."""
from __future__ import annotations

from .art import SANS, FONT, heart, svg, teddy
from .util import ago, ist_stamp, parse_iso, xml

LANG_COLORS = {
    "JavaScript": "#f1e05a", "Python": "#3572A5", "Java": "#e8964b", "TypeScript": "#3178c6", "HTML": "#e34c26",
    "CSS": "#8b6cc9", "C": "#8a8a8a", "C++": "#f34b7d", "Dart": "#00B4AB", "Jupyter Notebook": "#DA5B0B", "Shell": "#89e051",
}
FALLBACK = ["#f9a8d4", "#7dd3fc", "#86efac", "#fde68a", "#c4b5fd", "#fdba74", "#5eead4"]
CARD, BORDER, PANEL = "#0f1226", "#2a2f55", "#171b3a"


def _card(w, h, inner, defs=""):
    return svg(w, h, f'<rect x="0.5" y="0.5" width="{w - 1}" height="{h - 1}" rx="20" fill="{CARD}" stroke="{BORDER}"/>{inner}', defs)


def _chip_row(chips, x0, y, total_w, h, accent, label_size=10.5):
    """Equal-width chips. Chips without a value are simply not drawn, so nothing ever reads '-' or 'pending'."""
    chips = [c for c in chips if c[1] not in (None, "", "-")]
    if not chips:
        return ""
    gap = 10
    w = (total_w - gap * (len(chips) - 1)) / len(chips)
    out = ""
    for i, (label, value) in enumerate(chips):
        x = x0 + i * (w + gap)
        base = 17 if h < 60 else 24
        size = min(base, max(11.0, (w - 28) / (max(len(str(value)), 1) * 0.6)))      # long values shrink to fit the chip
        out += (f'<rect x="{x:.1f}" y="{y}" width="{w:.1f}" height="{h}" rx="12" fill="{PANEL}" stroke="{BORDER}"/>'
                f'<text x="{x + 14:.1f}" y="{y + 20}" font-family="{FONT}" font-size="{label_size}" letter-spacing="1.2" fill="#8b93b8">{xml(label)}</text>'
                f'<text x="{x + 14:.1f}" y="{y + h - 14}" font-family="{SANS}" font-size="{size:.1f}" font-weight="800" fill="{accent}">{xml(value)}</text>')
    return out


# ------------------------------------------------------------ Teddy live
def render_teddy_live(verdict, chips, now):
    accent, mood = verdict["color"], verdict["mood"]
    defs = ('<linearGradient id="tl" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#171436"/><stop offset="1" stop-color="#2b2461"/></linearGradient>'
            f'<radialGradient id="gl" cx="0.5" cy="0.5" r="0.5"><stop offset="0" stop-color="{accent}" stop-opacity="0.32"/><stop offset="1" stop-color="{accent}" stop-opacity="0"/></radialGradient>')
    inner = (f'<rect x="1" y="1" width="998" height="238" rx="20" fill="url(#tl)"/>'
             f'<circle cx="125" cy="125" r="115" fill="url(#gl)"/>'
             f'{teddy(125, 78, 0.78, mood=mood, wave=(mood == "excited"))}{heart(215, 56, 0.5, accent, 3.0, 0)}'
             f'<text x="262" y="48" font-family="{FONT}" font-size="12" letter-spacing="3" fill="{accent}">TEDDY · LIVE</text>'
             f'<text x="262" y="96" font-family="{SANS}" font-size="40" font-weight="800" fill="#f8fafc">Teddy is <tspan fill="{accent}">{xml(verdict["title"])}</tspan></text>'
             f'<text x="262" y="132" font-family="{SANS}" font-size="16.5" fill="#cbd5e1">{xml(verdict["reason"])}</text>'
             f'{_chip_row(chips, 262, 160, 706, 52, accent)}')
    return svg(1000, 240, inner, defs)


# ------------------------------------------------------------ live demos
def render_patrol(rows, now):
    """Only demos that Teddy verified working are listed. Anything else is simply not shown."""
    n = max(len(rows), 1)
    h = 150 + n * 44
    inner = (f'<text x="32" y="46" font-family="{SANS}" font-size="22" font-weight="800" fill="#f9a8d4">Live apps</text>'
             f'<text x="32" y="68" font-family="{SANS}" font-size="13.5" fill="#94a3b8">Last recorded HTTP patrol status. A homepage check does not prove every app feature works.</text>'
             f'<line x1="32" y1="84" x2="968" y2="84" stroke="{BORDER}"/>')
    if not rows:
        inner += f'<text x="32" y="124" font-family="{SANS}" font-size="15" fill="#94a3b8">Teddy verifies the live apps every 6 hours and lists them here.</text>'
    for i, r in enumerate(rows):
        y = 118 + i * 44
        host = r["url"].split("//", 1)[-1].rstrip("/")
        verified = ago(parse_iso(r["last_ok_at"]), now)
        inner += (f'<circle cx="46" cy="{y + 4}" r="6" fill="#4ade80"><animate attributeName="opacity" values="1;0.45;1" dur="2.4s" repeatCount="indefinite"/></circle>'
                  f'<text x="66" y="{y}" font-family="{SANS}" font-size="16" font-weight="700" fill="#e2e8f0">{xml(r["name"])}</text>'
                  f'<text x="66" y="{y + 17}" font-family="{FONT}" font-size="12" fill="#64748b">{xml(host[:70])}</text>'
                  f'<rect x="640" y="{y - 14}" width="62" height="26" rx="13" fill="#14532d"/>'
                  f'<text x="671" y="{y + 4}" text-anchor="middle" font-family="{FONT}" font-size="12.5" font-weight="700" fill="#86efac">LIVE</text>'
                  f'<text x="724" y="{y + 4}" font-family="{FONT}" font-size="13" fill="#94a3b8">healthy since {xml(verified)}</text>')
    inner += f'<text x="32" y="{h - 22}" font-family="{FONT}" font-size="11.5" fill="#64748b">profile data snapshot {xml(ist_stamp(now))}</text>'
    return _card(1000, h, inner)


# ------------------------------------------------------------ pulse dashboard
def _lang_color(name, i):
    return LANG_COLORS.get(name, FALLBACK[i % len(FALLBACK)])


def _languages(langs, y):
    total = sum(c for _, c in langs) or 1
    items = langs[:7] + ([("Other", sum(c for _, c in langs[7:]))] if len(langs) > 7 else [])
    out = (f'<text x="32" y="{y}" font-family="{SANS}" font-size="15" font-weight="700" fill="#f9a8d4">Languages</text>'
           f'<text x="118" y="{y}" font-family="{SANS}" font-size="12.5" fill="#8b93b8">share of my repositories by primary language</text>')
    x, bar_y, lx, ly, legend = 32.0, y + 14, 32, y + 54, ""
    for i, (name, count) in enumerate(items):
        w = 936 * count / total
        color = _lang_color(name, i)
        out += f'<rect x="{x:.1f}" y="{bar_y}" width="{max(w - 2, 2):.1f}" height="14" rx="4" fill="{color}"/>'
        x += w
        label = f"{name} {round(100 * count / total)}%"
        if lx + 24 + len(label) * 8 > 968:
            lx, ly = 32, ly + 22
        legend += (f'<circle cx="{lx + 5}" cy="{ly - 4}" r="5" fill="{color}"/>'
                   f'<text x="{lx + 16}" y="{ly}" font-family="{SANS}" font-size="13" fill="#cbd5e1">{xml(label)}</text>')
        lx += 30 + len(label) * 8
    return out + legend, ly


def _monthly(months, y):
    """Bars of contributions per month: a smooth view of effort instead of a day-by-day grid."""
    peak = max(v for _, v in months) or 1
    out = (f'<text x="32" y="{y}" font-family="{SANS}" font-size="15" font-weight="700" fill="#f9a8d4">Monthly output</text>'
           f'<text x="150" y="{y}" font-family="{SANS}" font-size="12.5" fill="#8b93b8">contributions per month, last {len(months)} months</text>')
    base, top = y + 130, y + 30
    slot = 936 / max(len(months), 1)
    for i, (key, value) in enumerate(months):
        h = max(4, (base - top) * value / peak)
        x = 32 + i * slot + slot * 0.18
        w = slot * 0.64
        shade = "#e0559b" if value == peak else "#a23d9e"
        out += (f'<rect x="{x:.1f}" y="{base - h:.1f}" width="{w:.1f}" height="{h:.1f}" rx="5" fill="{shade}"/>'
                f'<text x="{x + w / 2:.1f}" y="{base - h - 6:.1f}" text-anchor="middle" font-family="{FONT}" font-size="11" fill="#cbd5e1">{value}</text>'
                f'<text x="{x + w / 2:.1f}" y="{base + 18}" text-anchor="middle" font-family="{FONT}" font-size="11" fill="#8b93b8">{key[5:]}/{key[2:4]}</text>')
    return out, base + 18


def render_dashboard(chips, langs, months, now):
    inner = (f'<text x="32" y="40" font-family="{SANS}" font-size="22" font-weight="800" fill="#f8fafc">Pulse</text>'
             f'<text x="100" y="40" font-family="{SANS}" font-size="13.5" fill="#8b93b8">read from the GitHub API by my own code, not by a third-party widget</text>'
             f'{_chip_row(chips, 32, 58, 936, 66, "#7dd3fc", 10)}')
    lang_svg, y = _languages(langs, 160)
    inner += lang_svg
    if months:
        chart, y = _monthly(months, y + 46)
        inner += chart
    foot = y + 40
    inner += (f'<line x1="32" y1="{foot - 22}" x2="968" y2="{foot - 22}" stroke="{BORDER}"/>'
              f'<text x="32" y="{foot}" font-family="{FONT}" font-size="12" fill="#64748b">updated {xml(ist_stamp(now))}</text>')
    return _card(1000, foot + 22, inner)


# ------------------------------------------------------------ project card
def _wrap(text, width):
    words, lines, cur = text.split(), [], ""
    for w in words:
        if len(cur) + len(w) + 1 > width and cur:
            lines.append(cur)
            cur = w
        else:
            cur = f"{cur} {w}".strip()
    return lines + ([cur] if cur else [])


def render_project_card(p, live):
    accent = p.get("accent", "#7dd3fc")
    lines = _wrap(p["tagline"], 56)[:2]
    badge = ("LIVE", "#14532d", "#86efac") if live else ("CODE", "#1e2347", "#a5b4fc")
    extra = p.get("badge", "")
    inner = (f'<rect x="0" y="0" width="7" height="230" fill="{accent}"/>'
             f'<text x="30" y="48" font-family="{SANS}" font-size="25" font-weight="800" fill="#f8fafc">{xml(p["name"])}</text>'
             f'<rect x="394" y="26" width="58" height="26" rx="13" fill="{badge[1]}"/>'
             f'<text x="423" y="44" text-anchor="middle" font-family="{FONT}" font-size="12.5" font-weight="700" fill="{badge[2]}">{badge[0]}</text>')
    if live:
        inner += f'<circle cx="408" cy="39" r="3.5" fill="#4ade80"><animate attributeName="opacity" values="1;0.3;1" dur="2s" repeatCount="indefinite"/></circle>'
    for i, line in enumerate(lines):
        inner += f'<text x="30" y="{80 + i * 21}" font-family="{SANS}" font-size="14" fill="#a8b0d3">{xml(line)}</text>'
    inner += (f'<text x="30" y="142" font-family="{FONT}" font-size="10.5" letter-spacing="1.6" fill="{accent}">WHAT IT PROVES</text>'
              f'<text x="30" y="164" font-family="{SANS}" font-size="15.5" font-weight="600" fill="#e2e8f0">{xml(p["proves"])}</text>')
    x = 30
    for tech in p["tech"][:4]:
        w = 14 + len(tech) * 7.4
        inner += (f'<rect x="{x}" y="184" width="{w:.0f}" height="26" rx="13" fill="{PANEL}" stroke="{BORDER}"/>'
                  f'<text x="{x + w / 2:.0f}" y="201" text-anchor="middle" font-family="{FONT}" font-size="12" fill="#cbd5e1">{xml(tech)}</text>')
        x += w + 8
    if extra:
        inner += f'<text x="452" y="201" text-anchor="end" font-family="{FONT}" font-size="11.5" fill="#8b93b8">{xml(extra)}</text>'
    return svg(480, 230, f'<rect x="0.5" y="0.5" width="479" height="229" rx="18" fill="{CARD}" stroke="{BORDER}"/>'
               f'<clipPath id="c"><rect width="480" height="230" rx="18"/></clipPath><g clip-path="url(#c)">{inner}</g>')


# ------------------------------------------------------------ stack
def render_stack(stack):
    out, y = "", 34
    for row, items in stack.items():
        learning = row.lower().startswith("learning")
        out += f'<text x="32" y="{y + 16}" font-family="{FONT}" font-size="11" letter-spacing="1.5" fill="{"#fde68a" if learning else "#8b93b8"}">{xml(row.upper())}</text>'
        x, cy = 220, y
        for item in items:
            w = 18 + len(item) * 8
            if x + w > 968:
                x, cy = 220, cy + 38
            if learning:
                out += (f'<rect x="{x}" y="{cy}" width="{w}" height="28" rx="14" fill="none" stroke="#fde68a" stroke-dasharray="4 3"/>'
                        f'<text x="{x + w / 2}" y="{cy + 19}" text-anchor="middle" font-family="{SANS}" font-size="13.5" fill="#fde68a">{xml(item)}</text>')
            else:
                hot = item in ("Java", "Python")
                out += (f'<rect x="{x}" y="{cy}" width="{w}" height="28" rx="14" fill="{"#3b1d63" if hot else PANEL}" stroke="{"#f9a8d4" if hot else BORDER}"/>'
                        f'<text x="{x + w / 2}" y="{cy + 19}" text-anchor="middle" font-family="{SANS}" font-size="13.5" font-weight="{700 if hot else 500}" fill="{"#fbcfe8" if hot else "#e2e8f0"}">{xml(item)}</text>')
            x += w + 8
        y = cy + 50
    return _card(1000, y + 6, out)
