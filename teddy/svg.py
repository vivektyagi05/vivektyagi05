"""Self-hosted SVG components using the unified dark engineering design system."""
from __future__ import annotations

from .art import ACCENT, AMBER, BG, BORDER, EMERALD, FONT, INK, MUTED, PANEL, ROSE, SANS, SUBTLE, SURFACE, grid_pattern, svg, teddy
from .util import ago, ist_stamp, parse_iso, xml

LANG_COLORS = {
    "JavaScript": "#eab308",
    "Python": "#38bdf8",
    "Java": "#f97316",
    "TypeScript": "#60a5fa",
    "HTML": "#f87171",
    "CSS": "#a78bfa",
    "C": "#94a3b8",
    "C++": "#fb7185",
    "Shell": "#34d399",
}
FALLBACK = ["#38bdf8", "#34d399", "#fbbf24", "#a78bfa", "#2dd4bf", "#f87171"]


def _card(w, h, inner, defs=""):
    return svg(
        w,
        h,
        f'<rect x="0.5" y="0.5" width="{w - 1}" height="{h - 1}" rx="16" fill="{SURFACE}" stroke="{BORDER}"/>{inner}',
        defs,
    )


def _chip_row(chips, x0, y, total_w, h, accent, label_size=10):
    """Equal-width telemetry tiles; omits chips without a concrete value."""
    chips = [c for c in chips if c[1] not in (None, "", "-")]
    if not chips:
        return ""
    gap = 10
    w = (total_w - gap * (len(chips) - 1)) / len(chips)
    out = ""
    for i, (label, value) in enumerate(chips):
        x = x0 + i * (w + gap)
        base = 16 if h < 60 else 22
        size = min(base, max(11.0, (w - 24) / (max(len(str(value)), 1) * 0.6)))
        out += (
            f'<rect x="{x:.1f}" y="{y}" width="{w:.1f}" height="{h}" rx="10" fill="{PANEL}" stroke="{BORDER}"/>'
            f'<text x="{x + 12:.1f}" y="{y + 18}" font-family="{FONT}" font-size="{label_size}" letter-spacing="1.0" fill="{SUBTLE}">{xml(label)}</text>'
            f'<text x="{x + 12:.1f}" y="{y + h - 13}" font-family="{SANS}" font-size="{size:.1f}" font-weight="700" fill="{accent}">{xml(value)}</text>'
        )
    return out


# ------------------------------------------------------------ Teddy Engine live card
def render_teddy_live(verdict, chips, now, reliability=None):
    accent, mood = verdict["color"], verdict["mood"]
    defs = (
        grid_pattern("tgrid", 28, "#151e30")
        + f'<radialGradient id="tglow" cx="0.14" cy="0.5" r="0.32">'
        f'<stop offset="0" stop-color="{accent}" stop-opacity="0.22"/>'
        f'<stop offset="1" stop-color="{accent}" stop-opacity="0"/></radialGradient>'
        '<clipPath id="tlclip"><rect width="1000" height="256" rx="16"/></clipPath>'
    )
    nodes = ["SOURCES", "VALIDATE", "PATROL", "REGISTRY", "RENDER"]
    pipe = ""
    nx = 248
    for idx, node in enumerate(nodes):
        nw = 96
        pipe += (
            f'<rect x="{nx}" y="128" width="{nw}" height="24" rx="6" fill="{PANEL}" stroke="{BORDER}"/>'
            f'<text x="{nx + nw / 2:.0f}" y="144" text-anchor="middle" font-family="{FONT}" font-size="10" fill="{MUTED}">{node}</text>'
        )
        if idx < len(nodes) - 1:
            pipe += f'<line x1="{nx + nw + 2}" y1="140" x2="{nx + nw + 16}" y2="140" stroke="{accent}" stroke-width="1.5"/>'
        nx += nw + 18

    rel_note = ""
    if reliability:
        rel_note = (
            f'<text x="970" y="38" text-anchor="end" font-family="{FONT}" font-size="11" fill="{SUBTLE}">'
            f'{xml(reliability)}</text>'
        )

    inner = (
        f'<g clip-path="url(#tlclip)">'
        f'<rect width="1000" height="256" fill="{SURFACE}"/>'
        f'<rect width="1000" height="256" fill="url(#tgrid)"/>'
        f'<rect width="1000" height="256" fill="url(#tglow)"/>'
        f'<rect x="0.5" y="0.5" width="999" height="255" rx="16" fill="none" stroke="{BORDER}"/>'
        f'{teddy(118, 86, 0.72, mood=mood, wave=(mood == "excited"), bow=accent)}'
        f'<circle cx="254" cy="34" r="4.5" fill="{accent}"/>'
        f'<text x="268" y="38" font-family="{FONT}" font-size="11.5" letter-spacing="2" fill="{accent}">TEDDY ENGINE // LIVE TELEMETRY</text>'
        f'{rel_note}'
        f'<text x="248" y="80" font-family="{SANS}" font-size="32" font-weight="800" fill="{INK}">Teddy is <tspan fill="{accent}">{xml(verdict["title"])}</tspan></text>'
        f'<text x="248" y="108" font-family="{SANS}" font-size="14.5" fill="{MUTED}">{xml(verdict["reason"])}</text>'
        f"{pipe}"
        f'{_chip_row(chips, 248, 174, 722, 54, accent)}'
        f"</g>"
    )
    return svg(1000, 256, inner, defs)


# ------------------------------------------------------------ live demos / patrol board
def render_patrol(rows, now):
    """Only demos whose last persisted patrol result is healthy are listed."""
    n = max(len(rows), 1)
    h = 148 + n * 44
    inner = (
        f'<text x="32" y="44" font-family="{SANS}" font-size="20" font-weight="800" fill="{INK}">Verified Live Deployments</text>'
        f'<text x="32" y="66" font-family="{FONT}" font-size="12" fill="{MUTED}">Last recorded HTTP reachability check. Homepage status does not verify full backend workflows.</text>'
        f'<line x1="32" y1="82" x2="968" y2="82" stroke="{BORDER}"/>'
    )
    if not rows:
        inner += f'<text x="32" y="120" font-family="{SANS}" font-size="14.5" fill="{MUTED}">No deployed targets are currently verified healthy.</text>'
    for i, r in enumerate(rows):
        y = 116 + i * 44
        host = r["url"].split("//", 1)[-1].rstrip("/")
        verified = ago(parse_iso(r["last_ok_at"]), now)
        inner += (
            f'<circle cx="46" cy="{y + 4}" r="5.5" fill="{EMERALD}"><animate attributeName="opacity" values="1;0.45;1" dur="2.6s" repeatCount="indefinite"/></circle>'
            f'<text x="66" y="{y}" font-family="{SANS}" font-size="15.5" font-weight="700" fill="{INK}">{xml(r["name"])}</text>'
            f'<text x="66" y="{y + 17}" font-family="{FONT}" font-size="11.5" fill="{SUBTLE}">{xml(host[:70])}</text>'
            f'<rect x="640" y="{y - 14}" width="62" height="24" rx="6" fill="#064e3b" stroke="#047857"/>'
            f'<text x="671" y="{y + 2}" text-anchor="middle" font-family="{FONT}" font-size="11.5" font-weight="700" fill="{EMERALD}">LIVE</text>'
            f'<text x="722" y="{y + 3}" font-family="{FONT}" font-size="12" fill="{MUTED}">healthy since {xml(verified)}</text>'
        )
    inner += f'<text x="32" y="{h - 20}" font-family="{FONT}" font-size="11.5" fill="{SUBTLE}">snapshot {xml(ist_stamp(now))}</text>'
    return _card(1000, h, inner)


# ------------------------------------------------------------ pulse dashboard (internal/retained)
def _lang_color(name, i):
    return LANG_COLORS.get(name, FALLBACK[i % len(FALLBACK)])


def _languages(langs, y):
    total = sum(c for _, c in langs) or 1
    items = langs[:7] + ([("Other", sum(c for _, c in langs[7:]))] if len(langs) > 7 else [])
    out = (
        f'<text x="32" y="{y}" font-family="{SANS}" font-size="15" font-weight="700" fill="{INK}">Languages</text>'
        f'<text x="122" y="{y}" font-family="{FONT}" font-size="12" fill="{SUBTLE}">share of owned repositories by primary language</text>'
    )
    x, bar_y, lx, ly, legend = 32.0, y + 14, 32, y + 54, ""
    for i, (name, count) in enumerate(items):
        w = 936 * count / total
        color = _lang_color(name, i)
        out += f'<rect x="{x:.1f}" y="{bar_y}" width="{max(w - 2, 2):.1f}" height="12" rx="4" fill="{color}"/>'
        x += w
        label = f"{name} {round(100 * count / total)}%"
        if lx + 24 + len(label) * 8 > 968:
            lx, ly = 32, ly + 22
        legend += (
            f'<circle cx="{lx + 5}" cy="{ly - 4}" r="4.5" fill="{color}"/>'
            f'<text x="{lx + 16}" y="{ly}" font-family="{SANS}" font-size="13" fill="{MUTED}">{xml(label)}</text>'
        )
        lx += 30 + len(label) * 8
    return out + legend, ly


def _monthly(months, y):
    peak = max(v for _, v in months) or 1
    out = (
        f'<text x="32" y="{y}" font-family="{SANS}" font-size="15" font-weight="700" fill="{INK}">Monthly activity</text>'
        f'<text x="166" y="{y}" font-family="{FONT}" font-size="12" fill="{SUBTLE}">GitHub contributions, last {len(months)} months</text>'
    )
    base, top = y + 128, y + 30
    slot = 936 / max(len(months), 1)
    for i, (key, value) in enumerate(months):
        h = max(4, (base - top) * value / peak)
        x = 32 + i * slot + slot * 0.18
        w = slot * 0.64
        shade = ACCENT if value == peak else "#1d4ed8"
        out += (
            f'<rect x="{x:.1f}" y="{base - h:.1f}" width="{w:.1f}" height="{h:.1f}" rx="4" fill="{shade}"/>'
            f'<text x="{x + w / 2:.1f}" y="{base - h - 6:.1f}" text-anchor="middle" font-family="{FONT}" font-size="11" fill="{MUTED}">{value}</text>'
            f'<text x="{x + w / 2:.1f}" y="{base + 18}" text-anchor="middle" font-family="{FONT}" font-size="11" fill="{SUBTLE}">{key[5:]}/{key[2:4]}</text>'
        )
    return out, base + 18


def render_dashboard(chips, langs, months, now):
    inner = (
        f'<text x="32" y="40" font-family="{SANS}" font-size="20" font-weight="800" fill="{INK}">Repository Intelligence</text>'
        f'<text x="272" y="40" font-family="{FONT}" font-size="12" fill="{SUBTLE}">generated from verified GitHub &amp; LeetCode API snapshots</text>'
        f'{_chip_row(chips, 32, 58, 936, 62, ACCENT, 10)}'
    )
    lang_svg, y = _languages(langs, 156)
    inner += lang_svg
    if months:
        chart, y = _monthly(months, y + 46)
        inner += chart
    foot = y + 38
    inner += (
        f'<line x1="32" y1="{foot - 22}" x2="968" y2="{foot - 22}" stroke="{BORDER}"/>'
        f'<text x="32" y="{foot}" font-family="{FONT}" font-size="11.5" fill="{SUBTLE}">updated {xml(ist_stamp(now))}</text>'
    )
    return _card(1000, foot + 20, inner)


# ------------------------------------------------------------ project cards (2x2 portfolio grid)
def _wrap(text, width):
    words, lines, cur = text.split(), [], ""
    for w in words:
        if len(cur) + len(w) + 1 > width and cur:
            lines.append(cur)
            cur = w
        else:
            cur = f"{cur} {w}".strip()
    return lines + ([cur] if cur else [])


def _mini_diagram(nodes, x0, y, total_w, accent):
    """Draw a compact 3- or 4-node architecture flow inside a project card."""
    nodes = [n for n in (nodes or []) if n][:4]
    if not nodes:
        return ""
    gap = 14
    nw = (total_w - gap * (len(nodes) - 1)) / len(nodes)
    out = ""
    for i, label in enumerate(nodes):
        x = x0 + i * (nw + gap)
        out += (
            f'<rect x="{x:.1f}" y="{y}" width="{nw:.1f}" height="24" rx="5" fill="{BG}" stroke="{BORDER}"/>'
            f'<text x="{x + nw / 2:.1f}" y="{y + 15.5}" text-anchor="middle" font-family="{FONT}" font-size="10" fill="{INK}">{xml(label)}</text>'
        )
        if i < len(nodes) - 1:
            ax = x + nw + 2
            out += f'<line x1="{ax:.1f}" y1="{y + 12}" x2="{ax + gap - 4:.1f}" y2="{y + 12}" stroke="{accent}" stroke-width="1.4"/>'
    return out


def render_project_card(p, live, evidence=None):
    accent = p.get("accent", ACCENT)
    lines = _wrap(p["tagline"], 52)[:2]
    if live:
        badge_text, badge_bg, badge_fg, badge_stroke = "LIVE", "#064e3b", EMERALD, "#047857"
    elif (evidence or {}).get("verified"):
        badge_text, badge_bg, badge_fg, badge_stroke = "VERIFIED", PANEL, accent, BORDER
    else:
        badge_text, badge_bg, badge_fg, badge_stroke = "SOURCE", PANEL, MUTED, BORDER

    extra = p.get("badge", "")
    diagram_nodes = p.get("diagram") or p.get("tech", [])[:3]
    inner = (
        f'<rect x="0" y="0" width="5" height="262" fill="{accent}"/>'
        f'<text x="26" y="42" font-family="{SANS}" font-size="22" font-weight="800" fill="{INK}">{xml(p["name"])}</text>'
        f'<rect x="372" y="22" width="84" height="24" rx="6" fill="{badge_bg}" stroke="{badge_stroke}"/>'
        f'<text x="414" y="38" text-anchor="middle" font-family="{FONT}" font-size="10.5" font-weight="700" fill="{badge_fg}">{badge_text}</text>'
    )
    if live:
        inner += (
            f'<circle cx="386" cy="34" r="3" fill="{EMERALD}">'
            f'<animate attributeName="opacity" values="1;0.3;1" dur="2.2s" repeatCount="indefinite"/></circle>'
        )
    for i, line in enumerate(lines):
        inner += f'<text x="26" y="{70 + i * 19}" font-family="{SANS}" font-size="13.5" fill="{MUTED}">{xml(line)}</text>'

    inner += _mini_diagram(diagram_nodes, 26, 114, 430, accent)
    inner += (
        f'<text x="26" y="164" font-family="{FONT}" font-size="10" letter-spacing="1.4" fill="{accent}">ENGINEERING FOCUS</text>'
        f'<text x="26" y="185" font-family="{SANS}" font-size="13.5" font-weight="600" fill="{INK}">{xml(p["proves"])}</text>'
    )

    x = 26
    for tech in p.get("tech", [])[:4]:
        w = 14 + len(tech) * 7.0
        if x + w > 372 and extra:
            break
        inner += (
            f'<rect x="{x:.0f}" y="212" width="{w:.0f}" height="24" rx="6" fill="{PANEL}" stroke="{BORDER}"/>'
            f'<text x="{x + w / 2:.0f}" y="228" text-anchor="middle" font-family="{FONT}" font-size="11" fill="{MUTED}">{xml(tech)}</text>'
        )
        x += w + 7
    if extra:
        inner += f'<text x="454" y="228" text-anchor="end" font-family="{FONT}" font-size="10.5" fill="{SUBTLE}">{xml(extra)}</text>'

    return svg(
        480,
        262,
        f'<rect x="0.5" y="0.5" width="479" height="261" rx="16" fill="{SURFACE}" stroke="{BORDER}"/>'
        f'<clipPath id="pc"><rect width="480" height="262" rx="16"/></clipPath><g clip-path="url(#pc)">{inner}</g>',
    )


# ------------------------------------------------------------ technical stack visual
def render_stack(stack):
    out, y = "", 32
    for row, items in stack.items():
        learning = row.lower().startswith("learning")
        out += (
            f'<text x="30" y="{y + 16}" font-family="{FONT}" font-size="10.5" letter-spacing="1.3" '
            f'fill="{AMBER if learning else SUBTLE}">{xml(row.upper())}</text>'
        )
        x, cy = 216, y
        for item in items:
            w = 18 + len(item) * 7.6
            if x + w > 968:
                x, cy = 216, cy + 36
            if learning:
                out += (
                    f'<rect x="{x}" y="{cy}" width="{w}" height="26" rx="6" fill="none" stroke="{AMBER}" stroke-dasharray="4 3"/>'
                    f'<text x="{x + w / 2}" y="{cy + 17}" text-anchor="middle" font-family="{FONT}" font-size="12" fill="{AMBER}">{xml(item)}</text>'
                )
            else:
                hot = item in ("Java", "Spring Boot", "Python")
                out += (
                    f'<rect x="{x}" y="{cy}" width="{w}" height="26" rx="6" fill="{BG if hot else PANEL}" stroke="{ACCENT if hot else BORDER}"/>'
                    f'<text x="{x + w / 2}" y="{cy + 17}" text-anchor="middle" font-family="{FONT}" font-size="12" font-weight="{700 if hot else 500}" '
                    f'fill="{ACCENT if hot else INK}">{xml(item)}</text>'
                )
            x += w + 8
        y = cy + 46
    return _card(1000, y + 6, out)
