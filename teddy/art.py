"""Design system tokens and SVG artwork: Debug Teddy, blueprint hero, abstract network footer, and social preview."""
from __future__ import annotations

import os

OUT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "assets")

# Unified dark engineering palette
BG = "#0b0f19"
SURFACE = "#111827"
PANEL = "#1e293b"
BORDER = "#263248"
INK = "#f8fafc"
MUTED = "#94a3b8"
SUBTLE = "#64748b"
ACCENT = "#38bdf8"
EMERALD = "#34d399"
AMBER = "#fbbf24"
ROSE = "#f87171"

# Debug Teddy character colors
FUR, HEAD, LIGHT, DARK = "#b07a4a", "#c68a55", "#efc9a0", "#3b2314"

FONT = "'JetBrains Mono','Fira Code','Cascadia Code',Consolas,monospace"
SANS = "'Inter','Segoe UI',system-ui,-apple-system,sans-serif"


def grid_pattern(pid="grid", step=32, stroke="#151f32"):
    return (
        f'<pattern id="{pid}" width="{step}" height="{step}" patternUnits="userSpaceOnUse">'
        f'<path d="M {step} 0 L 0 0 0 {step}" fill="none" stroke="{stroke}" stroke-width="1"/>'
        "</pattern>"
    )


def teddy(x, y, s=1.0, mood="happy", glasses=True, wave=False, bob=True, bow="#38bdf8", asleep=False):
    """Debug Teddy mascot. mood: happy | excited | building | sleepy"""
    if asleep:
        mood = "sleepy"
    sleepy = mood == "sleepy"

    def eye(cx, r):
        return (
            f'<ellipse cx="{cx}" cy="-8" rx="{r}" ry="{r}" fill="#1e293b">'
            f'<animate attributeName="ry" values="{r};{r};0.6;{r}" keyTimes="0;0.92;0.96;1" dur="4s" repeatCount="indefinite"/></ellipse>'
            f'<circle cx="{cx + 1.8}" cy="-10" r="{1.6 if r < 6 else 2.2}" fill="#fff"/>'
        )

    if sleepy:
        eyes = (
            f'<path d="M-25 -6 Q-18 1 -11 -6" stroke="{DARK}" stroke-width="3" fill="none" stroke-linecap="round"/>'
            f'<path d="M11 -6 Q18 1 25 -6" stroke="{DARK}" stroke-width="3" fill="none" stroke-linecap="round"/>'
        )
    elif mood == "excited":
        eyes = eye(-18, 6.2) + eye(18, 6.2)
    else:
        eyes = eye(-18, 5.0) + eye(18, 5.0)

    mouths = {
        "happy": f'<path d="M0 13 V19 M-8 22 Q0 28 8 22" stroke="{DARK}" stroke-width="2.6" fill="none" stroke-linecap="round"/>',
        "excited": (
            f'<path d="M-10 21 Q0 38 10 21 Z" fill="#7f1d1d" stroke="{DARK}" stroke-width="2.2" stroke-linejoin="round"/>'
            '<ellipse cx="0" cy="29" rx="4.2" ry="2.4" fill="#fb7185"/>'
        ),
        "sleepy": f'<ellipse cx="0" cy="25" rx="3.0" ry="3.5" fill="{DARK}"/>',
    }
    mouth = mouths.get(mood, mouths["happy"])

    extras = ""
    if mood == "building":
        extras = (
            '<path d="M-40 -34 Q-40 -70 0 -70 Q40 -70 40 -34 Z" fill="#f59e0b"/>'
            '<rect x="-4" y="-69" width="8" height="31" fill="#d97706"/>'
            '<rect x="-48" y="-37" width="96" height="9" rx="4.5" fill="#fbbf24"/>'
        )
    elif mood == "excited":
        extras = (
            '<circle cx="54" cy="-36" r="3" fill="#38bdf8"><animate attributeName="opacity" values="0.3;1;0.3" dur="1.6s" repeatCount="indefinite"/></circle>'
            '<circle cx="-54" cy="-24" r="2.5" fill="#34d399"><animate attributeName="opacity" values="1;0.3;1" dur="1.6s" repeatCount="indefinite"/></circle>'
        )

    specs = ""
    if glasses and not sleepy:
        specs = (
            '<circle cx="-18" cy="-8" r="12.5" fill="#38bdf8" fill-opacity="0.14" stroke="#94a3b8" stroke-width="2.6"/>'
            '<circle cx="18" cy="-8" r="12.5" fill="#38bdf8" fill-opacity="0.14" stroke="#94a3b8" stroke-width="2.6"/>'
            '<path d="M-5.5 -8 H5.5" stroke="#94a3b8" stroke-width="2.6" stroke-linecap="round"/>'
        )

    arm_l = f'<ellipse cx="-50" cy="88" rx="14" ry="27" fill="{FUR}" transform="rotate(22 -50 88)"/>'
    if wave:
        arm_r = (
            f'<g><animateTransform attributeName="transform" type="rotate" '
            f'values="0 40 62;-135 40 62;-110 40 62;-135 40 62;-110 40 62;0 40 62" '
            f'keyTimes="0;0.2;0.4;0.6;0.8;1" dur="3.6s" repeatCount="indefinite"/>'
            f'<ellipse cx="50" cy="88" rx="14" ry="27" fill="{FUR}" transform="rotate(-22 50 88)"/></g>'
        )
    else:
        arm_r = f'<ellipse cx="50" cy="88" rx="14" ry="27" fill="{FUR}" transform="rotate(-22 50 88)"/>'

    body = f"""
<ellipse cx="-27" cy="142" rx="21" ry="16" fill="{FUR}"/><ellipse cx="27" cy="142" rx="21" ry="16" fill="{FUR}"/>
<ellipse cx="-27" cy="144" rx="10" ry="8" fill="{LIGHT}"/><ellipse cx="27" cy="144" rx="10" ry="8" fill="{LIGHT}"/>
<ellipse cx="0" cy="96" rx="48" ry="52" fill="{FUR}"/><ellipse cx="0" cy="102" rx="28" ry="34" fill="{LIGHT}"/>
{arm_l}{arm_r}
<circle cx="-38" cy="-40" r="19" fill="{FUR}"/><circle cx="38" cy="-40" r="19" fill="{FUR}"/>
<circle cx="-38" cy="-40" r="10" fill="{LIGHT}"/><circle cx="38" cy="-40" r="10" fill="{LIGHT}"/>
<circle cx="0" cy="0" r="51" fill="{HEAD}"/>
<circle cx="-31" cy="11" r="6.5" fill="#fb7185" opacity="0.4"/>
<circle cx="31" cy="11" r="6.5" fill="#fb7185" opacity="0.4"/>
<ellipse cx="0" cy="17" rx="23" ry="17" fill="{LIGHT}"/>
<ellipse cx="0" cy="8" rx="7.5" ry="5.2" fill="{DARK}"/>
{mouth}{eyes}{specs}{extras}
<path d="M0 55 L-16 45 L-16 65 Z" fill="{bow}"/><path d="M0 55 L16 45 L16 65 Z" fill="{bow}"/><circle cx="0" cy="55" r="5" fill="#0284c7"/>"""
    bob_anim = (
        '<animateTransform attributeName="transform" type="translate" values="0 0;0 -4;0 0" '
        'dur="3.6s" repeatCount="indefinite"/>'
    ) if bob else ""
    return f'<g transform="translate({x} {y}) scale({s})"><g>{bob_anim}{body}</g></g>'


def svg(w, h, inner, defs=""):
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" role="img">'
        f"<defs>{defs}</defs>{inner}</svg>"
    )


def save(name, content):
    os.makedirs(OUT, exist_ok=True)
    with open(os.path.join(OUT, name), "w", encoding="utf-8", newline="\n") as f:
        f.write(content)


def _network_motif(nodes, edges, stroke_op=0.45):
    parts = ""
    for x1, y1, x2, y2 in edges:
        parts += f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="{BORDER}" stroke-width="1.4" opacity="0.9"/>'
    for x, y, r, color in nodes:
        parts += (
            f'<circle cx="{x}" cy="{y}" r="{r + 4}" fill="{color}" opacity="0.12"/>'
            f'<circle cx="{x}" cy="{y}" r="{r}" fill="{SURFACE}" stroke="{color}" stroke-width="1.6" opacity="{stroke_op + 0.45:.2f}"/>'
        )
    return parts


def header():
    """Minimal dark blueprint header with subtle geometric architecture motif (no giant mascot/text)."""
    defs = (
        grid_pattern("hgrid", 30, "#141e30")
        + '<linearGradient id="hbg" x1="0" y1="0" x2="1" y2="1">'
        f'<stop offset="0" stop-color="{BG}"/><stop offset="1" stop-color="#0f172a"/></linearGradient>'
        '<radialGradient id="hglow" cx="0.78" cy="0.5" r="0.38">'
        f'<stop offset="0" stop-color="{ACCENT}" stop-opacity="0.14"/>'
        f'<stop offset="1" stop-color="{ACCENT}" stop-opacity="0"/></radialGradient>'
        '<clipPath id="hcard"><rect width="1200" height="172" rx="14"/></clipPath>'
    )
    nodes = [
        (780, 56, 5, ACCENT),
        (890, 38, 4, MUTED),
        (910, 114, 6, ACCENT),
        (1020, 62, 5, EMERALD),
        (1055, 132, 4, MUTED),
        (1130, 86, 5, ACCENT),
    ]
    edges = [
        (780, 56, 890, 38),
        (780, 56, 910, 114),
        (890, 38, 1020, 62),
        (910, 114, 1020, 62),
        (910, 114, 1055, 132),
        (1020, 62, 1130, 86),
        (1055, 132, 1130, 86),
    ]
    inner = f"""<g clip-path="url(#hcard)">
<rect width="1200" height="172" fill="url(#hbg)"/>
<rect width="1200" height="172" fill="url(#hgrid)"/>
<rect width="1200" height="172" fill="url(#hglow)"/>
<rect x="0.5" y="0.5" width="1199" height="171" rx="14" fill="none" stroke="{BORDER}"/>
<line x1="0" y1="2" x2="1200" y2="2" stroke="{ACCENT}" stroke-width="2" opacity="0.45"/>
<circle cx="52" cy="50" r="4" fill="{ACCENT}"/>
<text x="68" y="54" font-family="{FONT}" font-size="12" letter-spacing="1.6" fill="{ACCENT}">VIVEKTYAGI05 // BACKEND &amp; SYSTEMS</text>
<text x="48" y="100" font-family="{SANS}" font-size="30" font-weight="700" fill="{INK}">Vivek Kumar</text>
<text x="48" y="130" font-family="{FONT}" font-size="13" fill="{MUTED}">Java · Backend Engineering · Automation &amp; Reliability</text>
{_network_motif(nodes, edges)}
</g>"""
    save("header.svg", svg(1200, 172, inner, defs))


def footer():
    """Minimal abstract engineering network closing visual matching header.svg."""
    defs = (
        grid_pattern("fgrid", 30, "#141e30")
        + '<clipPath id="fcard"><rect width="1200" height="92" rx="14"/></clipPath>'
    )
    nodes = [
        (72, 46, 4, ACCENT),
        (168, 28, 3.5, MUTED),
        (210, 64, 4, EMERALD),
        (320, 40, 3.5, ACCENT),
        (880, 48, 3.5, MUTED),
        (985, 28, 4, ACCENT),
        (1035, 64, 3.5, EMERALD),
        (1128, 44, 4, ACCENT),
    ]
    edges = [
        (72, 46, 168, 28),
        (72, 46, 210, 64),
        (168, 28, 320, 40),
        (210, 64, 320, 40),
        (320, 40, 880, 48),
        (880, 48, 985, 28),
        (880, 48, 1035, 64),
        (985, 28, 1128, 44),
        (1035, 64, 1128, 44),
    ]
    inner = f"""<g clip-path="url(#fcard)">
<rect width="1200" height="92" fill="{BG}"/>
<rect width="1200" height="92" fill="url(#fgrid)"/>
<rect x="0.5" y="0.5" width="1199" height="91" rx="14" fill="none" stroke="{BORDER}"/>
{_network_motif(nodes, edges)}
<rect x="470" y="31" width="260" height="30" rx="6" fill="{SURFACE}" stroke="{BORDER}"/>
<text x="600" y="50" text-anchor="middle" font-family="{FONT}" font-size="11.5" letter-spacing="1.4" fill="{MUTED}">VIVEKTYAGI05 · TEDDY ENGINE</text>
</g>"""
    save("footer.svg", svg(1200, 92, inner, defs))


def social_preview():
    """1280x640 card for GitHub Settings -> Social preview."""
    defs = (
        grid_pattern("spgrid", 40, "#141d2e")
        + '<radialGradient id="spglow" cx="0.8" cy="0.5" r="0.45">'
        f'<stop offset="0" stop-color="{ACCENT}" stop-opacity="0.16"/>'
        f'<stop offset="1" stop-color="{ACCENT}" stop-opacity="0"/></radialGradient>'
    )
    inner = f"""<rect width="1280" height="640" fill="{BG}"/>
<rect width="1280" height="640" fill="url(#spgrid)"/>
<rect width="1280" height="640" fill="url(#spglow)"/>
<circle cx="96" cy="110" r="7" fill="{EMERALD}"/>
<text x="118" y="116" font-family="{FONT}" font-size="22" letter-spacing="2" fill="{ACCENT}">VIVEKTYAGI05 // SOFTWARE DEVELOPER</text>
<text x="90" y="236" font-family="{SANS}" font-size="96" font-weight="800" fill="{INK}">Vivek Kumar</text>
<text x="90" y="306" font-family="{SANS}" font-size="34" font-weight="600" fill="#cbd5e1">Java &amp; Backend Engineering · Teddy Automation</text>
<text x="90" y="390" font-family="{FONT}" font-size="24" fill="{MUTED}">Java · Spring Boot · Python · FastAPI · Django · Node.js · Docker</text>
{teddy(1040, 220, 1.55, mood="happy", wave=True, bob=False)}"""
    save("social-preview.svg", svg(1280, 640, inner, defs))


def build_all():
    header()
    footer()
    social_preview()
    return os.path.abspath(OUT)


if __name__ == "__main__":
    print("assets generated -> ", build_all())
