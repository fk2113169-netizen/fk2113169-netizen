"""Draws the page: logos in orbit, the code card, projects, the pulse line and the question box."""
import math, re
from datetime import date
from html import escape
from draw import HERE, page, short, text, width
from common import NAMES

BG, CARD, LINE = "#0d1117", "#151b23", "#2b333d"
WHITE, SOFT, DIM, BLUE, ORANGE, GOLD = "#ffffff", "#d5dde6", "#8b949e", "#58a6ff", "#ff7a2b", "#ffd02e"
RINGS = [  # width, height, turn, logos
    (160, 78, 0, ["py", "ts", "react"]),
    (276, 130, 0.032, ["nextjs", "nodejs", "cs", "supabase", "fastapi"]),
    (396, 184, 0.082, ["docker", "postgres", "kotlin", "vercel", "js", "terraform", "java", "sklearn", "flutter", "cpp"]),
]
SAYS = ["Building agents that do the work", "Making the law easy to search", "Shipping web and Android apps"]
FULL = {"py": "Python", "ts": "TypeScript", "react": "React", "nextjs": "Next.js", "nodejs": "Node.js", "cs": "C#", "supabase": "Supabase",
        "fastapi": "FastAPI", "docker": "Docker", "postgres": "PostgreSQL", "kotlin": "Kotlin", "vercel": "Vercel", "js": "JavaScript",
        "terraform": "Terraform", "java": "Java", "sklearn": "scikit-learn", "flutter": "Flutter", "cpp": "C++"}
CENTER, SECONDS, STEPS = (450, 320), 90, 60


def icon(n):
    """A logo as a symbol, with its inner names kept apart from the others."""
    s = (HERE / "icons" / f"{n}.svg").read_text(encoding="utf8")
    s = s[s.index("<svg"):]
    for i in set(re.findall(r'\bid="([^"]+)"', s)):
        s = s.replace(f'id="{i}"', f'id="{n}-{i}"').replace(f"url(#{i})", f"url(#{n}-{i})").replace(f'href="#{i}"', f'href="#{n}-{i}"')
    s = re.sub(r">\s+<", "><", s)
    inner = s[s.index(">") + 1:s.rindex("</svg>")]
    return f'<symbol id="{n}" viewBox="0 0 256 256">{inner}</symbol>'


def spot(ring, i, t):
    rx, ry, turn, logos = ring
    a = (i / len(logos) + turn + t) * 2 * math.pi
    return rx * math.cos(a), ry * math.sin(a), (44 + 6 * math.sin(a)) / 100


def header():
    cx, cy = CENTER
    out = ['<defs><radialGradient id="glow" gradientUnits="userSpaceOnUse" cx="450" cy="320" r="470" gradientTransform="translate(0 169) scale(1 .47)">'
           f'<stop offset="0" stop-color="#1b4384"/><stop offset="1" stop-color="{BG}"/></radialGradient>']
    out += [icon(n) for r in RINGS for n in r[3]]
    out.append('</defs><rect width="900" height="612" fill="url(#glow)"/>')
    out += [f'<ellipse cx="{cx}" cy="{cy}" rx="{r[0]}" ry="{r[1]}" fill="none" stroke="#33639d" stroke-width="1.6"/>' for r in RINGS]
    out.append(f'<circle cx="{cx}" cy="{cy}" r="60" fill="{ORANGE}" opacity=".18"/><circle cx="{cx}" cy="{cy}" r="46" fill="{ORANGE}"/>' + text("FA", cx, cy + 13, 37, BG, 800, "middle"))
    for ring in RINGS:
        for i, n in enumerate(ring[3]):
            path = [spot(ring, i, k / STEPS) for k in range(STEPS + 1)]
            x, y, z = path[0]
            move = ";".join(f"{p[0]:.1f} {p[1]:.1f}" for p in path)
            grow = ";".join(f"{p[2]:.3f}" for p in path)
            out.append(f'<g transform="translate({cx} {cy})"><g transform="translate({x:.1f} {y:.1f})"><animateTransform attributeName="transform" type="translate" dur="{SECONDS}s" repeatCount="indefinite" values="{move}"/>'
                       f'<g transform="scale({z:.3f})"><animateTransform attributeName="transform" type="scale" dur="{SECONDS}s" repeatCount="indefinite" values="{grow}"/>'
                       f'<use href="#{n}" x="-50" y="-50" width="100" height="100"/></g></g></g>')
    out.append(text("Faraz Ahmed", 450, 90, 80, WHITE, 800, "middle"))
    each, whole, css = 5, 5 * len(SAYS), ""
    for i, s in enumerate(SAYS):
        w = width(s, 25, "mono")
        x = 450 - w / 2
        n = len(s)
        a, b, c = 100 * i / len(SAYS), 100 * (i + .42) / len(SAYS), 100 * (i + .985) / len(SAYS)
        css += (f"@keyframes s{i}{{0%{{opacity:0}}{a:.2f}%{{opacity:1}}{c:.2f}%{{opacity:1}}{c + .01:.2f}%,100%{{opacity:0}}}}" if i else
                f"@keyframes s0{{0%,{c:.2f}%{{opacity:1}}{c + .01:.2f}%,100%{{opacity:0}}}}")
        css += f"@keyframes w{i}{{0%,{a:.2f}%{{transform:translateX(0)}}{b:.2f}%,100%{{transform:translateX({w:.1f}px)}}}}"
        css += f".s{i}{{opacity:{0 if i else 1};animation:s{i} {whole}s infinite step-end}}.w{i}{{transform:translateX({w:.1f}px);animation:w{i} {whole}s infinite steps({n})}}"
        out.append(f'<g class="s{i}">' + text(s, x, 578, 25, "#8fc4ff", "mono") + f'<g class="w{i}"><rect x="{x:.1f}" y="552" width="{w + 26:.1f}" height="36" fill="{BG}"/><rect x="{x + 5:.1f}" y="556" width="13" height="28" fill="#8fc4ff"/></g></g>')
    label = "Faraz Ahmed. Building agents that do the work. In orbit: " + ", ".join(FULL[n] for r in RINGS for n in r[3])
    return page(900, 612, "".join(out), label, css, BG)


K, V, S, F = "#ff7b72", "#79c0ff", "#a5d6ff", "#d2a8ff"
CODE = [[("class ", K), ("Faraz", F), (" {", SOFT)],
        [("  role    = ", SOFT), ('"AI systems engineer"', S), (";", SOFT)],
        [("  based   = ", SOFT), ('"Islamabad, Pakistan"', S), (";", SOFT)],
        [("  studies = ", SOFT), ('"CS, Iqra University"', S), (";", SOFT)],
        [("  speaks  = [", SOFT), ('"Balochi"', S), (", ", SOFT), ('"Urdu"', S), (",", SOFT)],
        [('             "English"', S), (", ", SOFT), ('"Sindhi"', S), ("];", SOFT)],
        [("  builds  = [", SOFT), ('"agents"', S), (", ", SOFT), ('"web apps"', S), ("];", SOFT)],
        [("  offline = [", SOFT), ('"chess"', S), (", ", SOFT), ('"boxing"', S), ("];", SOFT)],
        [("  ship", F), ("() { ", SOFT), ("return ", K), ('"Knot"', S), ("; }", SOFT)],
        [("}", SOFT)]]
SHADE = {"TypeScript": "#3f7be8", "C#": "#9a5fe0", "Python": GOLD, "JavaScript": "#ff9a3c", "Kotlin": "#ff6f91"}


def about(languages, repos):
    out = [f'<rect x="1" y="1" width="626" height="398" rx="10" fill="{CARD}" stroke="{LINE}" stroke-width="2"/><rect x="643" y="1" width="256" height="398" rx="10" fill="{CARD}" stroke="{LINE}" stroke-width="2"/>']
    css = "@keyframes on{from{opacity:0}to{opacity:1}}.r{animation:on .01s both}"
    for i, row in enumerate(CODE):
        x, line = 28, ""
        for s, c in row:
            line += text(s, x, 50 + i * 35.5, 21, c, "mono")
            x += width(s, 21, "mono")
        out.append(f'<g class="r" style="animation-delay:{.3 + i * .38:.2f}s">{line}</g>')
    total = sum(languages.values()) or 1
    top = [(n, languages[n] / total) for n in list(languages)[:5]]
    a = -math.pi / 2
    for i, (n, p) in enumerate(top + [("", max(0, 1 - sum(t[1] for t in top)))]):
        if p < .004:
            continue
        b = a + p * 2 * math.pi
        m = max(a + .01, b - .05)
        out.append(f'<path d="M{771 + 80 * math.cos(a):.1f} {116 + 80 * math.sin(a):.1f}A80 80 0 {int(m - a > math.pi)} 1 {771 + 80 * math.cos(m):.1f} {116 + 80 * math.sin(m):.1f}" fill="none" stroke="{SHADE.get(n, "#5b6673")}" stroke-width="24"/>')
        a = b
    out.append(text(str(repos), 771, 122, 42, WHITE, 800, "middle") + text("public repos", 771, 146, 18, DIM, at="middle"))
    for i, (n, p) in enumerate(top):
        y = 252 + i * 31
        out.append(f'<rect x="665" y="{y - 14}" width="15" height="15" rx="4" fill="{SHADE.get(n, "#5b6673")}"/>' + text(n, 691, y, 21, SOFT) + text(f"{p * 100:.0f}%", 877, y, 21, WHITE, 700, "end"))
    label = "About Faraz: AI systems engineer in Islamabad, Pakistan. Studies Computer Science at Iqra University. Speaks Balochi, Urdu, English and Sindhi. Top languages: " + ", ".join(f"{n} {p * 100:.0f}%" for n, p in top)
    return page(900, 400, "".join(out), label, css, BG)


TILES = [  # file, name, background, text, lines
    ("knot", "Knot", "#c8440a", "#ffeeda", ("My student team", "reports to an AI.")),
    ("frreviews", "FRreviews", "#173fc4", "#ffffff", ("Catches the review", "before they walk out.")),
    ("ayini", "Ayini", "#0b3d2a", "#dff2df", ("Pakistan's Constitution,", "ready to answer.")),
    ("medride", "MEDride", "#f0b91b", "#17130a", ("The rider names", "a price.")),
    ("aurajob", "AuraJob", "#0f5356", "#d9fff0", ("One CV in, matching", "jobs out.")),
    ("terra", "Terra", "#54267a", "#f3e4ff", ("Repairs a failed", "Terraform run.")),
]


def tile(n, bg, fg, lines):
    body = text(n, 20, 50, 34, fg, 800) + "".join(text(s, 20, 90 + i * 28, 22, fg) for i, s in enumerate(lines))
    return page(290, 146, body, f"{n}. {' '.join(lines)}", bg=bg)


def button(n, bg, fg):
    return page(290, 76, text(n, 145, 48, 27, fg, 700, "middle"), n, bg=bg)


def heading(s):
    return page(900, 68, text(s, 24, 46, 36, WHITE, 800), s, bg=BG)


def pulse(weeks):
    first = next((i for i, w in enumerate(weeks) if w[1]), 0)
    w = weeks[first:]
    start = date.fromisoformat(w[0][0])
    # a full year shown, or everything since the first active week
    name = "My pulse this year" if first == 0 else f"My pulse since {start:%B}"
    most = max(k[1] for k in w) or 1
    X = lambda i: 26 + i * 848 / max(1, len(w) - 1)
    Y = lambda v: 232 - math.sqrt(v / most) * 128
    d = f"M{X(0):.1f} {Y(w[0][1]):.1f}"
    half = 424 / max(1, len(w) - 1)
    for i in range(1, len(w)):
        d += f"C{X(i) - half:.1f} {Y(w[i - 1][1]):.1f} {X(i) - half:.1f} {Y(w[i][1]):.1f} {X(i):.1f} {Y(w[i][1]):.1f}"
    top = max(range(len(w)), key=lambda i: w[i][1])
    left = X(top) > 600
    out = [text(name, 24, 50, 36, WHITE, 800), text(f"{sum(k[1] for k in w)} contributions", 876, 49, 23, DIM, at="end"),
           f'<path d="{d}V240H26Z" fill="{BLUE}" opacity=".15"/><path d="M26 240H874" stroke="{LINE}" stroke-width="2"/>',
           f'<path class="p" pathLength="1" d="{d}" fill="none" stroke="{BLUE}" stroke-width="5" stroke-linecap="round"/>',
           f'<circle r="7" fill="#fff" opacity="0"><animate attributeName="opacity" values="0;1;1;0" keyTimes="0;.03;.97;1" dur="9s" begin="3s" repeatCount="indefinite"/><animateMotion dur="9s" begin="3s" repeatCount="indefinite" path="{d}"/></circle>',
           f'<circle cx="{X(top):.1f}" cy="{Y(most):.1f}" r="10" fill="{ORANGE}"/>', text(f"Best week, {most}", X(top) + (-20 if left else 20), Y(most) + 8, 23, WHITE, 700, "end" if left else "start")]
    marks, seen = "", -99
    for i, k in enumerate(w):
        m = date.fromisoformat(k[0])
        if m.day <= 7 and X(i) - seen > 75 and X(i) < 860:
            marks += text(f"{m:%b}", X(i), 268, 19, DIM)
            seen = X(i)
    css = "@keyframes go{from{stroke-dashoffset:1}to{stroke-dashoffset:0}}.p{stroke-dasharray:1;animation:go 3s ease-out both}"
    return page(900, 290, "".join(out) + marks, f"{name}. {sum(k[1] for k in w)} contributions, {most} in the best week.", css, BG)


def box(index, asks):
    """The question box. The last three questions take turns."""
    P, n = index["pieces"], max(1, len(asks))
    turn = 9 * n
    css = ""
    if n > 1:
        css = (f".a{{opacity:0;animation:a {turn}s infinite}}.a0{{opacity:1}}@keyframes a{{0%,{94 / n:.1f}%{{opacity:1}}{99 / n:.1f}%,98.5%{{opacity:0}}100%{{opacity:1}}}}"
               + "".join(f".a{i}{{animation-delay:{i * 9}s}}" for i in range(1, n)))
    out = [text("Ask my code anything", 24, 50, 36, WHITE, 800), f'<rect x="24" y="73" width="852" height="78" rx="10" fill="{CARD}" stroke="{LINE}" stroke-width="2"/>',
           f'<path d="M716 72H867a10 10 0 0 1 10 10V142a10 10 0 0 1 -10 10H716Z" fill="{BLUE}"/>', text("Ask", 796, 122, 29, BG, 800, "middle")]
    for i, a in enumerate(asks):
        s = text(a["q"], 48, 122, 28, WHITE, 500)
        s += text(f"Asked by @{a['by']}" if a.get("by") else "Try this one", 24, 192, 22, DIM) + text("Closest code, best match first", 876, 192, 22, DIM, at="end")
        for k, (h, score) in enumerate(a["hits"][:3]):
            p, y = P[h], 234 + k * 40
            s += text(f"{score:.2f}", 24, y, 24, GOLD if k == 0 else SOFT, 700) + text(NAMES.get(p[0], (p[0],))[0], 100, y, 24, WHITE, 700)
            s += text(short(p[2]) if p[2] else "what its public page says", 336, y, 22, DIM)
        out.append(f'<g class="a a{i}">{s}</g>')
    return page(900, 340, "".join(out), "Ask my code anything. Recent questions: " + "; ".join(a["q"] for a in asks), css, BG)
