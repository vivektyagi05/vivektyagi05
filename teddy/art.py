"""Hand-drawn SVG artwork: Debug Teddy (with moods), hearts, paws and the static banners."""
import os, random

OUT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "assets")

FUR, HEAD, LIGHT, DARK = "#b07a4a", "#c68a55", "#efc9a0", "#3b2314"
FONT = "'JetBrains Mono','Fira Code',Consolas,monospace"
SANS = "'Segoe UI',Inter,Roboto,Helvetica,Arial,sans-serif"
DEVA = "'Noto Sans Devanagari','Nirmala UI','Kohinoor Devanagari','Mangal',sans-serif"


def heart(x, y, s=1.0, color="#f472b6", dur=3.0, delay=0.0, rise=14):
    return f'''<g transform="translate({x} {y}) scale({s})"><g>
<animateTransform attributeName="transform" type="translate" values="0 0;0 -{rise};0 0" dur="{dur}s" begin="{delay}s" repeatCount="indefinite"/>
<path d="M0,0 C-6,-8 -18,-4 -18,6 C-18,16 -4,22 0,28 C4,22 18,16 18,6 C18,-4 6,-8 0,0 Z" fill="{color}">
<animate attributeName="opacity" values="0.55;1;0.55" dur="{dur}s" begin="{delay}s" repeatCount="indefinite"/></path></g></g>'''


def paw(x, y, s=1.0, color="#fda4af", op=0.9):
    return f'''<g transform="translate({x} {y}) scale({s})" fill="{color}" opacity="{op}">
<ellipse cx="0" cy="4" rx="9" ry="7.5"/><circle cx="-11" cy="-7" r="4.2"/><circle cx="-4" cy="-13" r="4.4"/>
<circle cx="4" cy="-13" r="4.4"/><circle cx="11" cy="-7" r="4.2"/></g>'''


def teddy(x, y, s=1.0, mood="happy", glasses=True, wave=False, bob=True, bow="#e63946", asleep=False):
    """Debug Teddy. mood: happy | excited | worried | sleepy"""
    if asleep:
        mood = "sleepy"
    sleepy = mood == "sleepy"

    def eye(cx, r):
        return (f'<ellipse cx="{cx}" cy="-8" rx="{r}" ry="{r}" fill="#2b1810">'
                f'<animate attributeName="ry" values="{r};{r};0.6;{r}" keyTimes="0;0.92;0.96;1" dur="4s" repeatCount="indefinite"/></ellipse>'
                f'<circle cx="{cx + 1.8}" cy="-10" r="{1.8 if r < 6 else 2.4}" fill="#fff"/>')

    if sleepy:
        eyes = (f'<path d="M-25 -6 Q-18 1 -11 -6" stroke="{DARK}" stroke-width="3" fill="none" stroke-linecap="round"/>'
                f'<path d="M11 -6 Q18 1 25 -6" stroke="{DARK}" stroke-width="3" fill="none" stroke-linecap="round"/>')
    elif mood == "excited":
        eyes = eye(-18, 6.4) + eye(18, 6.4)
    elif mood == "worried":
        eyes = eye(-18, 4.6) + eye(18, 4.6)
    else:
        eyes = eye(-18, 5.2) + eye(18, 5.2)

    mouths = {
        "happy": f'<path d="M0 13 V19 M-8 22 Q0 29 8 22" stroke="{DARK}" stroke-width="2.6" fill="none" stroke-linecap="round"/>',
        "excited": (f'<path d="M-10 21 Q0 41 10 21 Z" fill="#7f1d1d" stroke="{DARK}" stroke-width="2.4" stroke-linejoin="round"/>'
                    '<ellipse cx="0" cy="31" rx="4.5" ry="2.8" fill="#fb7185"/>'),
        "worried": f'<path d="M0 13 V19 M-8 29 Q0 20 8 29" stroke="{DARK}" stroke-width="2.6" fill="none" stroke-linecap="round"/>',
        "sleepy": f'<ellipse cx="0" cy="25" rx="3.2" ry="3.8" fill="{DARK}"/>',
    }
    mouth = mouths.get(mood, mouths["happy"])

    extras = ""
    if mood == "worried":
        extras = (f'<path d="M-27 -19 L-10 -25" stroke="{DARK}" stroke-width="3" stroke-linecap="round"/>'
                  f'<path d="M27 -19 L10 -25" stroke="{DARK}" stroke-width="3" stroke-linecap="round"/>'
                  '<path d="M46 -22 q-8 12 0 15 q8 -3 0 -15 z" fill="#7dd3fc"><animateTransform attributeName="transform" type="translate" '
                  'values="0 0;0 12;0 0" dur="2.2s" repeatCount="indefinite"/><animate attributeName="opacity" values="1;0.3;1" dur="2.2s" repeatCount="indefinite"/></path>')
    elif mood == "excited":
        extras = ('<path d="M52 -44 l3 8 8 3 -8 3 -3 8 -3 -8 -8 -3 8 -3 z" fill="#fde68a"><animate attributeName="opacity" values="0.3;1;0.3" dur="1.4s" repeatCount="indefinite"/></path>'
                  '<path d="M-58 -30 l2.5 6 6 2.5 -6 2.5 -2.5 6 -2.5 -6 -6 -2.5 6 -2.5 z" fill="#f9a8d4"><animate attributeName="opacity" values="1;0.3;1" dur="1.4s" repeatCount="indefinite"/></path>')

    specs = ""
    if glasses and not sleepy:
        specs = ('<circle cx="-18" cy="-8" r="12.5" fill="#bae6fd" fill-opacity="0.18" stroke="#334155" stroke-width="3"/>'
                 '<circle cx="18" cy="-8" r="12.5" fill="#bae6fd" fill-opacity="0.18" stroke="#334155" stroke-width="3"/>'
                 '<path d="M-5.5 -8 H5.5" stroke="#334155" stroke-width="3" stroke-linecap="round"/>')
    arm_l = f'<ellipse cx="-50" cy="88" rx="14" ry="27" fill="{FUR}" transform="rotate(22 -50 88)"/>'
    if wave:
        arm_r = (f'<g><animateTransform attributeName="transform" type="rotate" '
                 f'values="0 40 62;-140 40 62;-112 40 62;-140 40 62;-112 40 62;0 40 62" '
                 f'keyTimes="0;0.2;0.4;0.6;0.8;1" dur="3.4s" repeatCount="indefinite"/>'
                 f'<ellipse cx="50" cy="88" rx="14" ry="27" fill="{FUR}" transform="rotate(-22 50 88)"/></g>')
    else:
        arm_r = f'<ellipse cx="50" cy="88" rx="14" ry="27" fill="{FUR}" transform="rotate(-22 50 88)"/>'
    body = f'''
<ellipse cx="-27" cy="142" rx="21" ry="16" fill="{FUR}"/><ellipse cx="27" cy="142" rx="21" ry="16" fill="{FUR}"/>
<ellipse cx="-27" cy="144" rx="10" ry="8" fill="{LIGHT}"/><ellipse cx="27" cy="144" rx="10" ry="8" fill="{LIGHT}"/>
<ellipse cx="0" cy="96" rx="48" ry="52" fill="{FUR}"/><ellipse cx="0" cy="102" rx="28" ry="34" fill="{LIGHT}"/>
{arm_l}{arm_r}
<circle cx="-38" cy="-40" r="19" fill="{FUR}"/><circle cx="38" cy="-40" r="19" fill="{FUR}"/>
<circle cx="-38" cy="-40" r="10" fill="{LIGHT}"/><circle cx="38" cy="-40" r="10" fill="{LIGHT}"/>
<circle cx="0" cy="0" r="51" fill="{HEAD}"/>
<circle cx="-31" cy="11" r="7" fill="#ff8fa3" opacity="0.55"/><circle cx="31" cy="11" r="7" fill="#ff8fa3" opacity="0.55"/>
<ellipse cx="0" cy="17" rx="23" ry="17" fill="{LIGHT}"/>
<ellipse cx="0" cy="8" rx="7.5" ry="5.2" fill="{DARK}"/>
{mouth}{eyes}{specs}{extras}
<path d="M0 55 L-17 44 L-17 66 Z" fill="{bow}"/><path d="M0 55 L17 44 L17 66 Z" fill="{bow}"/><circle cx="0" cy="55" r="5.5" fill="#b91c1c"/>'''
    bob_anim = ('<animateTransform attributeName="transform" type="translate" values="0 0;0 -7;0 0" '
                'dur="3.2s" repeatCount="indefinite"/>') if bob else ""
    return f'<g transform="translate({x} {y}) scale({s})"><g>{bob_anim}{body}</g></g>'


def svg(w, h, inner, defs=""):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" role="img">'
            f'<defs>{defs}</defs>{inner}</svg>')


def save(name, content):
    with open(os.path.join(OUT, name), "w", encoding="utf-8") as f:
        f.write(content)


# ------------------------------------------------------------------ HEADER
def header():
    random.seed(7)
    stars = ""
    for _ in range(70):
        x, y, r = random.randint(8, 1190), random.randint(6, 300), random.choice([0.8, 1.1, 1.5, 2])
        d, b = random.choice([2.2, 3, 3.8, 4.5]), round(random.random() * 3, 1)
        stars += (f'<circle cx="{x}" cy="{y}" r="{r}" fill="#fff"><animate attributeName="opacity" '
                  f'values="0.15;1;0.15" dur="{d}s" begin="{b}s" repeatCount="indefinite"/></circle>')
    defs = '''
<linearGradient id="bg" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#0f0c29"/><stop offset="0.55" stop-color="#2b2461"/><stop offset="1" stop-color="#4a2c6d"/></linearGradient>
<linearGradient id="nm" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#ffffff"/><stop offset="0.6" stop-color="#f9a8d4"/><stop offset="1" stop-color="#93c5fd"/></linearGradient>
<clipPath id="rev"><rect x="70" y="228" width="0" height="42"><animate attributeName="width" from="0" to="720" dur="3.2s" begin="0.6s" fill="freeze"/></rect></clipPath>
<clipPath id="card"><rect width="1200" height="320" rx="22"/></clipPath>'''
    inner = f'''<g clip-path="url(#card)"><rect width="1200" height="320" fill="url(#bg)"/>{stars}
<circle cx="1010" cy="150" r="130" fill="#f9a8d4" opacity="0.07"/><circle cx="1010" cy="150" r="190" fill="#93c5fd" opacity="0.05"/>
<path d="M0 300 Q300 270 600 296 T1200 288 V320 H0 Z" fill="#1b1647" opacity="0.8"/>
<text x="70" y="70" font-family="{FONT}" font-size="20" fill="#7dd3fc">~/burrow $ whoami</text>
<text x="68" y="152" font-family="{SANS}" font-size="76" font-weight="800" fill="url(#nm)">Vivek Kumar</text>
<text x="70" y="208" font-family="{DEVA}" font-size="40" font-weight="700" fill="#fbcfe8">विवेक</text>
<text x="215" y="206" font-family="{SANS}" font-size="19" font-style="italic" fill="#c4b5fd">viveka = discernment: knowing what really matters</text>
<g clip-path="url(#rev)"><text x="70" y="256" font-family="{FONT}" font-size="24" fill="#fde68a">learning backend, one bug at a time_</text></g>
{heart(880, 70, 0.8, "#f472b6", 3.1, 0)}{heart(1120, 105, 0.6, "#c4b5fd", 2.6, 0.7)}{heart(930, 230, 0.5, "#93c5fd", 3.6, 1.2)}
<text x="1100" y="215" font-family="{FONT}" font-size="30" fill="#7dd3fc" opacity="0.8">&lt;/&gt;
<animate attributeName="opacity" values="0.3;0.9;0.3" dur="3s" repeatCount="indefinite"/></text>
{teddy(1010, 88, 1.0, glasses=True, wave=True)}
</g>'''
    save("header.svg", svg(1200, 320, inner, defs))


# ------------------------------------------------------------------ SPEECH
def speech():
    inner = f'''
{teddy(125, 62, 0.95, glasses=True, wave=False)}
<path d="M262 120 L292 96 L292 150 Z" fill="#fff8ee" stroke="#d6a87a" stroke-width="3" stroke-linejoin="round"/>
<rect x="286" y="22" width="590" height="216" rx="26" fill="#fff8ee" stroke="#d6a87a" stroke-width="3"/>
<path d="M287 99 V147" stroke="#fff8ee" stroke-width="5"/>
<text x="322" y="72" font-family="{SANS}" font-size="30" font-weight="800" fill="#7c3f12">Hi, I'm Debug Teddy!</text>
<text x="322" y="116" font-family="{FONT}" font-size="19" fill="#5b3a1e">Rule #1: if I can't explain it to Teddy,</text>
<text x="322" y="146" font-family="{FONT}" font-size="19" fill="#5b3a1e">I don't understand it yet.</text>
<text x="322" y="196" font-family="{SANS}" font-size="16" font-style="italic" fill="#a16207">(rubber-duck debugging, but cuddlier)</text>
{heart(840, 64, 0.5, "#fb7185", 2.8, 0)}{heart(804, 212, 0.4, "#f9a8d4", 3.4, 0.5)}'''
    save("teddy-speech.svg", svg(900, 262, inner))


# ------------------------------------------------------------------ DIVIDER
def divider():
    defs = '<linearGradient id="ln" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#f9a8d4" stop-opacity="0"/><stop offset="0.35" stop-color="#f9a8d4"/><stop offset="0.65" stop-color="#93c5fd"/><stop offset="1" stop-color="#93c5fd" stop-opacity="0"/></linearGradient>'
    inner = f'''<rect x="40" y="29" width="1120" height="3" rx="1.5" fill="url(#ln)"/>
{paw(250, 30, 0.9, "#fda4af", 0.85)}{paw(950, 30, 0.9, "#a5b4fc", 0.85)}
<g transform="translate(600 4)"><g><animateTransform attributeName="transform" type="translate" values="0 0;0 -4;0 0" dur="2.4s" repeatCount="indefinite"/>
<path d="M0,10 C-5,3 -15,6 -15,15 C-15,23 -4,27 0,33 C4,27 15,23 15,15 C15,6 5,3 0,10 Z" fill="#f472b6"/></g></g>
<circle cx="520" cy="30" r="3" fill="#fde68a"><animate attributeName="opacity" values="0.2;1;0.2" dur="2s" repeatCount="indefinite"/></circle>
<circle cx="680" cy="30" r="3" fill="#fde68a"><animate attributeName="opacity" values="1;0.2;1" dur="2s" repeatCount="indefinite"/></circle>'''
    save("divider.svg", svg(1200, 60, inner, defs))


# ------------------------------------------------------------------ GARDEN
def garden():
    def tree(x):
        apples = "".join(f'<circle cx="{x+dx}" cy="{y}" r="5" fill="#ef4444"/>' for dx, y in [(-30, 135), (18, 112), (42, 160), (-52, 168)])
        return f'''<g><animateTransform attributeName="transform" type="rotate" values="-1.2 {x} 250;1.2 {x} 250;-1.2 {x} 250" dur="5s" repeatCount="indefinite"/>
<rect x="{x-11}" y="165" width="22" height="86" rx="6" fill="#7c4a1e"/>
<circle cx="{x-42}" cy="160" r="40" fill="#15803d"/><circle cx="{x+42}" cy="160" r="40" fill="#15803d"/><circle cx="{x}" cy="120" r="50" fill="#22c55e"/>{apples}</g>'''

    def sprout(x):
        return f'''<g><animateTransform attributeName="transform" type="rotate" values="-3 {x} 250;3 {x} 250;-3 {x} 250" dur="3.6s" repeatCount="indefinite"/>
<path d="M{x} 250 Q{x-4} 215 {x} 180" stroke="#4ade80" stroke-width="7" fill="none" stroke-linecap="round"/>
<ellipse cx="{x-24}" cy="190" rx="24" ry="12" fill="#4ade80" transform="rotate(-28 {x-24} 190)"/>
<ellipse cx="{x+24}" cy="172" rx="24" ry="12" fill="#86efac" transform="rotate(28 {x+24} 172)"/></g>'''

    def seed(x):
        return f'''<ellipse cx="{x}" cy="248" rx="34" ry="12" fill="#5b3a1e"/>
<ellipse cx="{x}" cy="236" rx="11" ry="15" fill="#a16207" transform="rotate(18 {x} 236)"/>
<circle cx="{x}" cy="232" r="26" fill="#fde68a" opacity="0.0"><animate attributeName="opacity" values="0;0.28;0" dur="3s" repeatCount="indefinite"/></circle>
<text x="{x+26}" y="205" font-family="{SANS}" font-size="28" font-weight="800" fill="#fde68a"><animate attributeName="opacity" values="0.3;1;0.3" dur="2.4s" repeatCount="indefinite"/>?</text>'''

    cols = [
        (170, "BLOOMED", "used in my real projects", "#86efac", tree,
         ["Python · Django · FastAPI", "Node.js · Express · Socket.IO", "React · Vite · TypeScript", "MongoDB · MySQL · SQLite", "JWT · RBAC · REST APIs", "Docker · Git · Postman · n8n"]),
        (500, "SPROUTING", "learning right now", "#fde68a", sprout,
         ["Java · Spring Boot", "DSA · Recursion · DP", "Graphs · BFS / DFS", "System design"]),
        (830, "SEEDS", "my curiosity list", "#c4b5fd", seed,
         ["SQL depth · PostgreSQL", "Redis caching", "Testing (JUnit / Jest)", "CI/CD pipelines", "Observability"]),
    ]
    body = ""
    for x, title, sub, col, plant, lines in cols:
        txt = "".join(f'<text x="{x}" y="{292+i*26}" text-anchor="middle" font-family="{FONT}" font-size="16" fill="#e2e8f0">{l}</text>' for i, l in enumerate(lines))
        body += (f'<text x="{x}" y="46" text-anchor="middle" font-family="{SANS}" font-size="24" font-weight="800" letter-spacing="3" fill="{col}">{title}</text>'
                 f'<text x="{x}" y="68" text-anchor="middle" font-family="{SANS}" font-size="14" font-style="italic" fill="#94a3b8">{sub}</text>'
                 f'{plant(x)}{txt}')
    random.seed(3)
    stars = "".join(f'<circle cx="{random.randint(10,990)}" cy="{random.randint(80,200)}" r="1.2" fill="#fff"><animate attributeName="opacity" values="0.1;0.9;0.1" dur="{random.choice([2,3,4])}s" repeatCount="indefinite"/></circle>' for _ in range(35))
    defs = '<linearGradient id="gb" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#0b1220"/><stop offset="1" stop-color="#14304a"/></linearGradient>'
    inner = f'''<rect width="1000" height="450" rx="22" fill="url(#gb)"/>{stars}
<rect x="0" y="250" width="1000" height="200" rx="0" fill="#0f2a22" opacity="0.55"/><rect x="0" y="248" width="1000" height="4" fill="#166534" opacity="0.8"/>
{body}{paw(60, 420, 0.9, "#64748b", 0.5)}{paw(940, 420, 0.9, "#64748b", 0.5)}'''
    save("skill-garden.svg", svg(1000, 450, inner, defs))


# ------------------------------------------------------------------ FOOTER
def footer():
    random.seed(11)
    stars = "".join(f'<circle cx="{random.randint(10,1190)}" cy="{random.randint(8,200)}" r="1.3" fill="#fff"><animate attributeName="opacity" values="0.1;0.9;0.1" dur="{random.choice([2,3,4])}s" repeatCount="indefinite"/></circle>' for _ in range(45))
    zs = "".join(f'''<text x="{x}" y="96" font-family="{SANS}" font-size="{sz}" font-weight="800" fill="#c4b5fd" opacity="0">z
<animate attributeName="opacity" values="0;1;0" dur="3.6s" begin="{b}s" repeatCount="indefinite"/>
<animateTransform attributeName="transform" type="translate" values="0 0;14 -46" dur="3.6s" begin="{b}s" repeatCount="indefinite"/></text>''' for x, sz, b in [(962, 22, 0), (984, 28, 1.2), (1010, 34, 2.4)])
    defs = '<linearGradient id="fb" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#0f0c29"/><stop offset="1" stop-color="#3b2a6d"/></linearGradient>'
    inner = f'''<rect width="1200" height="260" rx="22" fill="url(#fb)"/>{stars}
<text x="80" y="100" font-family="{SANS}" font-size="34" font-weight="800" fill="#fbcfe8">Thanks for stopping by!</text>
<text x="80" y="144" font-family="{FONT}" font-size="19" fill="#c7d2fe">keep learning · keep building · commit early</text>
<text x="80" y="184" font-family="{FONT}" font-size="19" fill="#fde68a">Teddy says: sleep well, debug tomorrow.</text>
{heart(640, 70, 0.55, "#f472b6", 3, 0)}{heart(700, 190, 0.4, "#93c5fd", 3.4, 0.8)}
{teddy(900, 84, 0.95, asleep=True, bob=False, bow="#8b5cf6")}{zs}
{paw(1060, 210, 1.2, "#a5b4fc", 0.5)}{paw(1110, 180, 1.0, "#fda4af", 0.5)}'''
    save("footer.svg", svg(1200, 260, inner, defs))



# ------------------------------------------------------------------ SOCIAL PREVIEW
def social_preview():
    """1280x640 card for GitHub Settings -> Social preview (shown when the repo or profile link is shared)."""
    random.seed(21)
    stars = "".join(f'<circle cx="{random.randint(10,1270)}" cy="{random.randint(10,630)}" r="{random.choice([1,1.4,2])}" fill="#fff" opacity="{random.choice([0.3,0.5,0.8])}"/>' for _ in range(80))
    defs = ('<linearGradient id="sp" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#0f0c29"/><stop offset="0.6" stop-color="#2b2461"/><stop offset="1" stop-color="#4a2c6d"/></linearGradient>'
            '<linearGradient id="spn" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#ffffff"/><stop offset="0.7" stop-color="#f9a8d4"/><stop offset="1" stop-color="#93c5fd"/></linearGradient>')
    inner = f'''<rect width="1280" height="640" fill="url(#sp)"/>{stars}
<circle cx="1020" cy="330" r="230" fill="#f9a8d4" opacity="0.07"/>
<text x="90" y="150" font-family="{FONT}" font-size="28" fill="#7dd3fc">~/burrow $ whoami</text>
<text x="86" y="260" font-family="{SANS}" font-size="112" font-weight="800" fill="url(#spn)">Vivek Kumar</text>
<text x="90" y="330" font-family="{SANS}" font-size="44" font-weight="700" fill="#fde68a">Backend &amp; Full-Stack Developer</text>
<text x="90" y="395" font-family="{FONT}" font-size="30" fill="#c7d2fe">Java · Spring Boot · Node.js · React · MongoDB</text>
<text x="90" y="445" font-family="{FONT}" font-size="30" fill="#c7d2fe">Django · FastAPI · Docker · Real-time systems</text>
<text x="90" y="540" font-family="{SANS}" font-size="30" font-style="italic" fill="#f9a8d4">learning backend, one bug at a time</text>
{teddy(1010, 150, 1.9, mood="happy", wave=True, bob=False)}'''
    save("social-preview.svg", svg(1280, 640, inner, defs))


def build_all():
    header(); speech(); divider(); garden(); footer(); social_preview()
    return os.path.abspath(OUT)


if __name__ == "__main__":
    print("assets generated ->", build_all())
