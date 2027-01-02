"""Design system tokens and SVG artwork: Debug Teddy, dark technical hero, footer, and social preview."""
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


def grid_pattern(pid="grid", step=32, stroke="#172033"):
    return (
        f'<pattern id="{pid}" width="{step}" height="{step}" patternUnits="userSpaceOnUse">'
        f'<path d="M {step} 0 L 0 0 0 {step}" fill="none" stroke="{stroke}" stroke-width="1"/>'
        f"</pattern>"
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
        '<animateTransform attributeName="transform" type="translate" values="0 0;0 -5;0 0" '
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


def header():
    defs = (
        grid_pattern("hgrid", 36, "#141d2e")
        + '<linearGradient id="hbg" x1="0" y1="0" x2="1" y2="1">'
        f'<stop offset="0" stop-color="{BG}"/><stop offset="1" stop-color="#0f172a"/></linearGradient>'
        '<radialGradient id="hglow" cx="0.82" cy="0.45" r="0.35">'
        f'<stop offset="0" stop-color="{ACCENT}" stop-opacity="0.16"/>'
        f'<stop offset="1" stop-color="{ACCENT}" stop-opacity="0"/></radialGradient>'
        '<clipPath id="hcard"><rect width="1200" height="250" rx="18"/></clipPath>'
    )
    chips = [
        ("JAVA · SPRING BOOT", 56, 174),
        ("PYTHON · FASTAPI · DJANGO", 232, 212),
        ("NODE · EXPRESS · MONGODB", 460, 210),
    ]
    chip_svg = ""
    for label, x, w in chips:
        chip_svg += (
            f'<rect x="{x}" y="190" width="{w}" height="28" rx="6" fill="{PANEL}" stroke="{BORDER}"/>'
            f'<text x="{x + w / 2:.0f}" y="208" text-anchor="middle" font-family="{FONT}" '
            f'font-size="11" letter-spacing="0.8" fill="{MUTED}">{label}</text>'
        )

    inner = f"""<g clip-path="url(#hcard)">
<rect width="1200" height="250" fill="url(#hbg)"/>
<rect width="1200" height="250" fill="url(#hgrid)"/>
<rect width="1200" height="250" fill="url(#hglow)"/>
<rect x="0.5" y="0.5" width="1199" height="249" rx="18" fill="none" stroke="{BORDER}"/>
<circle cx="58" cy="36" r="5" fill="{EMERALD}"><animate attributeName="opacity" values="1;0.4;1" dur="2.8s" repeatCount="indefinite"/></circle>
<text x="74" y="40" font-family="{FONT}" font-size="12.5" letter-spacing="1.4" fill="{ACCENT}">VIVEKTYAGI05 // SYSTEMS &amp; BACKEND WORKBENCH</text>
<text x="56" y="102" font-family="{SANS}" font-size="56" font-weight="800" fill="{INK}">Vivek Kumar</text>
<text x="56" y="142" font-family="{SANS}" font-size="22" font-weight="600" fill="#cbd5e1">Building systems. Solving problems. Engineering what&apos;s next.</text>
<text x="56" y="170" font-family="{FONT}" font-size="13.5" fill="{SUBTLE}">Backend architecture · transactional integrity · data pipelines · Teddy automation</text>
{chip_svg}
<rect x="850" y="28" width="306" height="194" rx="14" fill="{SURFACE}" stroke="{BORDER}"/>
<text x="872" y="54" font-family="{FONT}" font-size="11" letter-spacing="1.2" fill="{SUBTLE}">RUNTIME // TEDDY</text>
<line x1="870" y1="66" x2="1136" y2="66" stroke="{BORDER}"/>
<text x="872" y="92" font-family="{FONT}" font-size="12" fill="{MUTED}">registry  : 4 verified</text>
<text x="872" y="114" font-family="{FONT}" font-size="12" fill="{MUTED}">patrol    : http probe</text>
<text x="872" y="136" font-family="{FONT}" font-size="12" fill="{MUTED}">integrity : gated ci</text>
<text x="872" y="158" font-family="{FONT}" font-size="12" fill="{EMERALD}">status    : active</text>
{teddy(1078, 102, 0.56, mood="happy", wave=True, bob=True)}
</g>"""
    save("header.svg", svg(1200, 250, inner, defs))


def footer():
    defs = (
        grid_pattern("fgrid", 32, "#141d2e")
        + '<clipPath id="fcard"><rect width="1200" height="116" rx="16"/></clipPath>'
    )
    inner = f"""<g clip-path="url(#fcard)">
<rect width="1200" height="116" fill="{BG}"/>
<rect width="1200" height="116" fill="url(#fgrid)"/>
<rect x="0.5" y="0.5" width="1199" height="115" rx="16" fill="none" stroke="{BORDER}"/>
<text x="48" y="48" font-family="{SANS}" font-size="20" font-weight="700" fill="{INK}">Less noise. More engineering.</text>
<text x="48" y="76" font-family="{FONT}" font-size="13" fill="{MUTED}">Explore docs/adr for architecture decisions, data/registry.json for evidence, and docs/INCIDENTS.md for failure postmortems.</text>
{teddy(1108, 44, 0.42, mood="happy", wave=False, bob=False)}
</g>"""
    save("footer.svg", svg(1200, 116, inner, defs))


def social_preview():
    """1280x640 card for GitHub Settings -> Social preview."""
    defs = (
        grid_pattern("spgrid", 40, "#141d2e")
        + '<radialGradient id="spglow" cx="0.8" cy="0.5" r="0.45">'
        f'<stop offset="0" stop-color="{ACCENT}" stop-opacity="0.18"/>'
        f'<stop offset="1" stop-color="{ACCENT}" stop-opacity="0"/></radialGradient>'
    )
    inner = f"""<rect width="1280" height="640" fill="{BG}"/>
<rect width="1280" height="640" fill="url(#spgrid)"/>
<rect width="1280" height="640" fill="url(#spglow)"/>
<circle cx="96" cy="110" r="7" fill="{EMERALD}"/>
<text x="118" y="116" font-family="{FONT}" font-size="22" letter-spacing="2" fill="{ACCENT}">VIVEKTYAGI05 // ENGINEERING PORTFOLIO</text>
<text x="90" y="236" font-family="{SANS}" font-size="96" font-weight="800" fill="{INK}">Vivek Kumar</text>
<text x="90" y="306" font-family="{SANS}" font-size="34" font-weight="600" fill="#cbd5e1">Building systems. Solving problems. Engineering what&apos;s next.</text>
<text x="90" y="390" font-family="{FONT}" font-size="24" fill="{MUTED}">Java · Spring Boot · Python · FastAPI · Django · Node.js · MongoDB</text>
<text x="90" y="440" font-family="{FONT}" font-size="24" fill="{SUBTLE}">MediCore HMS · CrowdSense · AI Generator · Collab-X · Teddy Engine</text>
{teddy(1040, 220, 1.65, mood="happy", wave=True, bob=False)}"""
    save("social-preview.svg", svg(1280, 640, inner, defs))


def build_all():
    header()
    footer()
    social_preview()
    return os.path.abspath(OUT)


if __name__ == "__main__":
    print("assets generated -> ", build_all())
