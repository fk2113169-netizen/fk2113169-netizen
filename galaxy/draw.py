"""Draws every picture on the profile. Text becomes shapes, so it looks the same everywhere."""
import json, math, random
from html import escape
from pathlib import Path
from fontTools.ttLib import TTFont
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
from common import NAMES

HERE = Path(__file__).resolve().parent
TITLES = json.loads((HERE / "titles.json").read_text())
FONT = {}
for w in (500, 700):
    f = TTFont(HERE / "fonts" / f"Hanken-{w}.ttf")
    FONT[w] = (f.getGlyphSet(), f.getBestCmap(), f["head"].unitsPerEm)
INK, CREAM, DIM, LINE, SUN = "#0d0b09", "#fff7ea", "#b9ae9d", "#3a332b", "#ff6a1f"
COLOR = {a: b for a, b in NAMES.values()}
EASY = "@media(prefers-reduced-motion:reduce){*{animation:none!important}}"


def width(s, size, w=500):
    gs, cm, em = FONT[w]
    return sum(gs[cm[ord(c)]].width for c in s if ord(c) in cm) * size / em


def text(s, x, y, size, fill=CREAM, w=500, at="start", extra=""):
    gs, cm, em = FONT[w]
    k = size / em
    x -= {"start": 0, "middle": .5, "end": 1}[at] * width(s, size, w)
    pen = SVGPathPen(gs, ntos=lambda v: f"{v:.1f}".rstrip("0").rstrip("."))
    for c in s:
        if ord(c) in cm:
            g = gs[cm[ord(c)]]
            g.draw(TransformPen(pen, (k, 0, 0, -k, x, y)))
            x += g.width * k
    return f'<path fill="{fill}" d="{pen.getCommands()}" {extra}/>'


def title(s, x, y, size, fill=CREAM, at="start", halo=0):
    adv, d = TITLES[s]
    k = size / 1000
    x -= {"start": 0, "middle": .5, "end": 1}[at] * adv * k
    h = f' stroke="{INK}" stroke-width="{halo / k:.0f}" stroke-linejoin="round" paint-order="stroke"' if halo else ""
    return f'<path transform="translate({x:.1f} {y:.1f}) scale({k:.4f})" fill="{fill}" d="{d}"{h}/>'


def page(w, h, body, label, css="", bg=INK):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" role="img" aria-label="{escape(label)}">'
            f'<title>{escape(label)}</title><style>{css}{EASY}</style><clipPath id="r"><rect width="{w}" height="{h}" rx="10"/></clipPath>'
            f'<g clip-path="url(#r)"><rect width="{w}" height="{h}" fill="{bg}"/>{body}</g></svg>')


def dust(w, h, n, seed):
    r = random.Random(seed)
    d = "".join(f"M{r.randrange(w)} {r.randrange(h)}h0" for _ in range(n))
    return f'<path d="{d}" stroke="#fff0dc" stroke-opacity=".28" stroke-width="2" stroke-linecap="round"/>'


def short(path, room=40):
    return path if len(path) <= room else "..." + path[-(room - 3):]


def galaxy(index, asks):
    """asks: [{q, by, hits: [(piece number, score)]}], newest first."""
    P, G = index["pieces"], index["groups"]
    out = [dust(900, 1020, 300, 9), "<defs>"]
    for i, g in enumerate(G):
        out.append(f'<radialGradient id="g{i}"><stop offset="0" stop-color="{COLOR.get(g["name"], CREAM)}" stop-opacity=".2"/>'
                   f'<stop offset="1" stop-color="{COLOR.get(g["name"], CREAM)}" stop-opacity="0"/></radialGradient>')
    out.append("</defs>")
    name = lambda p: NAMES.get(p[0], (p[0],))[0]
    by = {}
    for p in P:
        by.setdefault(name(p), []).append(p)
    for i, g in enumerate(G):
        out.append(f'<circle cx="{g["x"]}" cy="{g["y"]}" r="{g["r"] * 1.35:.0f}" fill="url(#g{i})"/>')
    bright = []
    for g in G:
        dots = by.get(g["name"], [])
        for size, op in ((3, .62), (4.6, .82), (7, .95), (10.5, 1)):
            d = ""
            for p in dots:
                r = hash_(p) % 100
                if (size == 3 and r < 50) or (size == 4.6 and 50 <= r < 82) or (size == 7 and 82 <= r < 96) or (size == 10.5 and r >= 96):
                    d += f"M{p[5]:g} {p[6]:g}h0"
                    if size == 10.5:
                        bright.append((p[5], p[6]))
            if d:
                out.append(f'<path d="{d}" stroke="{COLOR.get(g["name"], CREAM)}" stroke-opacity="{op}" stroke-width="{size}" stroke-linecap="round"/>')
    for k in range(3):
        d = "".join(f"M{x:g} {y:g}h0" for x, y in bright[k::3])
        out.append(f'<path class="t t{k}" d="{d}" stroke="#fff" stroke-width="5" stroke-linecap="round"/>')

    big = {"Knot", "FRreviews", "Ayini", "MEDride", "AuraJob", "Terra", "Fraud Detection", "School LMS"}
    boxes = names(G, big)

    n = max(1, len(asks))
    turn = 9 * n
    css = (f".a{{opacity:0;animation:a {turn}s infinite}}.a0{{opacity:1}}"
           f"@keyframes a{{0%,{94 / n:.1f}%{{opacity:1}}{99 / n:.1f}%,98.5%{{opacity:0}}100%{{opacity:1}}}}"
           f".l{{stroke-dasharray:1;animation:l {turn}s infinite}}@keyframes l{{0%{{stroke-dashoffset:1}}{16 / n:.1f}%,100%{{stroke-dashoffset:0}}}}"
           + "".join(f".a{i},.a{i} .l{{animation-delay:{i * 9}s}}" for i in range(1, n))
           + ".t{opacity:0;animation:t 5s infinite}.t1{animation-delay:1.7s}.t2{animation-delay:3.4s}@keyframes t{0%,60%,100%{opacity:0}80%{opacity:.95}}")
    if n == 1:
        css = css.replace(f"animation:a {turn}s infinite", "")
    out += ["".join(title(b[4], b[5], b[6], b[7], COLOR.get(b[4], CREAM), "middle", 7) for b in boxes)]
    out.append(f'<path d="M0 1020H900V1300H0Z" fill="{INK}"/><path d="M40 1022H860" stroke="{LINE}" stroke-width="2"/>')
    for i, a in enumerate(asks):
        hits = a["hits"][:3]
        pts = [(P[h][5], P[h][6]) for h, _ in hits]
        label = a["q"]
        wide = width(label, 25, 700) + 34
        x, y, bx, by_ = place(pts, G, boxes, wide)
        s = "".join(f'<path class="l" pathLength="1" d="M{x:.0f} {y:.0f}L{px:g} {py:g}" stroke="#fff" stroke-width="{3 - k * .7:.1f}"/>'
                    f'<circle cx="{px:g}" cy="{py:g}" r="{13 - k * 2}" fill="none" stroke="#fff" stroke-width="2.5"/>' for k, (px, py) in enumerate(pts))
        s += (f'<circle cx="{x:.0f}" cy="{y:.0f}" r="9" fill="#fff"/><circle cx="{x:.0f}" cy="{y:.0f}" r="20" fill="none" stroke="#fff" stroke-width="2.5"/>'
              f'<rect x="{bx:.0f}" y="{by_:.0f}" width="{wide:.0f}" height="44" fill="#fff"/>' + text(label, bx + 17, by_ + 31, 25, INK, 700))
        who = f"Asked by @{a['by']}" if a.get("by") else "Try asking this"
        s += text(who, 40, 1064, 22, DIM) + text("Closest code, best match first", 860, 1064, 22, DIM, at="end")
        for k, (h, score) in enumerate(hits):
            p, yy = P[h], 1110 + k * 41
            s += text(f"{score:.2f}", 40, yy, 25, "#ffd02e" if k == 0 else CREAM, 700) + text(name(p), 118, yy, 25, CREAM, 700)
            s += text(short(p[2]) if p[2] else "what its public page says", 350, yy, 23, DIM)
        out.append(f'<g class="a a{i}">{s}</g>')
    out.append(title("Faraz Ahmed", 38, 100, 80) + text("AI systems engineer", 860, 68, 25, CREAM, 700, "end")
               + text(f"{index['repos']} public repos, placed by meaning", 860, 101, 21, DIM, at="end"))
    out.append(f'<rect x="604" y="1222" width="256" height="60" fill="#ffd02e"/>' + text("Ask my code", 732, 1261, 27, INK, 700, "middle")
               + text("Every dot is a piece of my code.", 40, 1260, 25, CREAM, 700))
    q = "; ".join(a["q"] for a in asks)
    return page(900, 1312, "".join(out), f"Faraz Ahmed, AI systems engineer. A map of his code where every dot is a piece of a project. Recent questions: {q}", css)


def hash_(p):
    h = 7
    for c in f"{p[0]}{p[2]}{p[3]}{p[5]}":
        h = (h * 31 + ord(c)) & 0xFFFFFFF
    return h


def names(G, big):
    """Put each name above, below or on its group, wherever it hits the fewest others."""
    done = []
    for g in sorted(G, key=lambda g: (g["name"] not in big, -g["n"])):
        if g["n"] < 5:                                       # single stars stay unnamed until a question finds them
            continue
        size = 31 if g["name"] in big else 23
        wide = TITLES.get(g["name"], [500])[0] * size / 1000
        best = None
        for shift in (0, -20, 20, -45, 45):
            for y in (g["y"] - g["r"] + 16, g["y"] - g["r"] + 2, g["y"] + g["r"] + 8, g["y"] + g["r"] + 20, g["y"] + size * .35):
                x = min(max(g["x"] + shift, 16 + wide / 2), 884 - wide / 2)
                if y - size < 128 or y > 1008:
                    continue
                b = (x - wide / 2, y - size * .8, x + wide / 2, y + size * .28)
                hit = sum(b[0] < o[2] + 10 and b[2] > o[0] - 10 and b[1] < o[3] + 5 and b[3] > o[1] - 5 for o in done)
                over = sum(max(0, o["r"] - math.hypot(max(b[0] - o["x"], 0, o["x"] - b[2]), max(b[1] - o["y"], 0, o["y"] - b[3]))) for o in G if o is not g)
                cost = hit * 1000 + over + abs(shift) * .5 + (60 if y > g["y"] - g["r"] + 30 else 0)
                if best is None or cost < best[0]:
                    best = (cost, b + (g["name"], x, y, size))
        if best:
            done.append(best[1])
    return done


def place(pts, G, boxes, wide):
    """Put the question in open sky, close to what it matched, without covering a name."""
    mx, my = sum(p[0] for p in pts) / len(pts), sum(p[1] for p in pts) / len(pts)
    best = None
    for x in range(40, 861, 20):
        for y in range(175, 985, 20):
            inside = max(0, max(g["r"] - math.hypot(x - g["x"], y - g["y"]) for g in G))
            base = math.hypot(x - mx, y - my) * .55 + inside * 4
            for bx, by in ((x + 28, y - 22), (x - 28 - wide, y - 22), (x - wide / 2, y + 30), (x - wide / 2, y - 74)):
                if bx < 16 or bx + wide > 884 or by < 130 or by + 44 > 1008:
                    continue
                hit = sum(1 for b in boxes if bx < b[2] + 6 and bx + wide > b[0] - 6 and by < b[3] + 4 and by + 44 > b[1] - 4)
                hit += sum(1 for b in boxes if b[0] - 22 < x < b[2] + 22 and b[1] - 22 < y < b[3] + 22)
                hit += sum(1 for p in pts if bx - 16 < p[0] < bx + wide + 16 and by - 16 < p[1] < by + 60)
                hit += .12 * sum(1 for g in G if math.hypot(max(bx - g["x"], 0, g["x"] - bx - wide), max(by - g["y"], 0, g["y"] - by - 44)) < g["r"] - 6)
                cover = 0
                for p in pts:                                # lines should not run under the label
                    for t in range(1, 12):
                        lx, ly = x + (p[0] - x) * t / 12, y + (p[1] - y) * t / 12
                        cover += bx < lx < bx + wide and by < ly < by + 44
                close = sum(60 for p in pts if math.hypot(p[0] - x, p[1] - y) < 45)
                score = base + hit * 500 + cover * 60 + close
                if best is None or score < best[0]:
                    best = (score, x, y, bx, by)
    return best[1:]


def planets(index):
    L = index["languages"]
    sql = sum(L.get(k, 0) for k in ("PLpgSQL", "TSQL", "SQL", "PLSQL"))
    code = {"TypeScript": 0, "C#": 0, "Python": 0, "JavaScript": 0, "Kotlin": 0, "GLSL": 0, "HCL": 0}
    code = {k: L.get(k, 0) for k in code} | {"SQL": sql}
    total = sum(L.values()) or 1
    look = {"TypeScript": "#3f7be8", "C#": "#9a5fe0", "Python": "#ffd02e", "JavaScript": "#ff9a3c", "Kotlin": "#ff6f91",
            "SQL": "#5fe0a8", "GLSL": "#6fe3ea", "HCL": "#c9a4ff"}
    rings = [("HCL", "Java"), ("GLSL", "C++"), ("SQL", "JavaScript"), ("C#", "Kotlin"), ("TypeScript", "Python")]
    cx, cy, out = 450, 455, [dust(900, 860, 200, 21)]
    out.append('<defs><radialGradient id="s"><stop offset="0" stop-color="#ff6a1f" stop-opacity=".5"/><stop offset="1" stop-color="#ff6a1f" stop-opacity="0"/></radialGradient></defs>')
    out.append(f'<circle cx="{cx}" cy="{cy}" r="150" fill="url(#s)"/><circle cx="{cx}" cy="{cy}" r="50" fill="{SUN}"/>')
    for i, pair in enumerate(rings):
        rx = 146 + i * 60; ry = rx * .72
        out.append(f'<ellipse cx="{cx}" cy="{cy}" rx="{rx}" ry="{ry:.0f}" fill="none" stroke="#6b6053" stroke-width="1.5"/>')
        for j, n in enumerate(pair):
            a = math.radians(i * 72 + 20 + j * 180)
            x, y = rx * math.cos(a), ry * math.sin(a)
            loop = f"M{x:.0f} {y:.0f}A{rx} {ry:.0f} 0 0 1 {-x:.0f} {-y:.0f}A{rx} {ry:.0f} 0 0 1 {x:.0f} {y:.0f}"
            share = code.get(n, 0) / total * 100
            r = 13 if n not in code else 13 + math.sqrt(share) * 5.6
            ball = (f'<circle r="{r:.0f}" fill="{INK}" stroke="{CREAM}" stroke-width="3"/>' if n not in code else
                    f'<circle r="{r:.0f}" fill="{look[n]}"/><path d="M{-r * .72:.0f} {r * .69:.0f}A{r:.0f} {r:.0f} 0 0 0 {r * .98:.0f} {-r * .2:.0f}A{r * 1.25:.0f} {r * 1.25:.0f} 0 0 1 {-r * .72:.0f} {r * .69:.0f}" fill="#000" opacity=".22"/>')
            pct = "" if n not in code else (f"{share:.0f}%" if share >= 1 else "under 1%")
            lab = text(n, 0, r + 25, 24, CREAM, 700, "middle", f'stroke="{INK}" stroke-width="5" paint-order="stroke"') + (text(pct, 0, r + 48, 20, DIM, at="middle", extra=f'stroke="{INK}" stroke-width="4" paint-order="stroke"') if pct else "")
            out.append(f'<g transform="translate({cx} {cy})"><g transform="translate({x:.0f} {y:.0f})">{ball}{lab}'
                       f'<animateTransform attributeName="transform" type="translate" dur="180s" repeatCount="indefinite" values="{orbit(rx, ry, a)}"/></g></g>')
    out.append(title("Languages", 38, 84, 70) + text("Bigger planet, more code", 860, 60, 24, CREAM, 700, "end")
               + text("Hollow: used, no public code yet", 860, 90, 20, DIM, at="end"))
    return page(900, 860, "".join(out), "Programming languages as planets, sized by how much code is in the public repos: " + ", ".join(f"{k} {v / total * 100:.0f}%" for k, v in code.items()) + ", C++, Java")


def orbit(rx, ry, a, n=72):
    return ";".join(f"{rx * math.cos(a + 2 * math.pi * i / n):.1f} {ry * math.sin(a + 2 * math.pi * i / n):.1f}" for i in range(n + 1))


STARS = [  # name, where its title sits, colour, stars (x, y, name, label side), lines
    ("AI", 60, 176, "#ffd02e", [(80, 250, "Claude", "r"), (190, 330, "Gemini", "r"), (92, 415, "Ollama", "r"), (255, 440, "FAISS", "r"), (150, 520, "Qwen fine-tuning", "r"),
                                (335, 232, "MediaPipe", "r"), (372, 350, "LightGBM", "r"), (400, 500, "scikit-learn", "r")],
     [(0, 1), (1, 2), (1, 3), (3, 4), (1, 5), (5, 6), (6, 3), (6, 7)]),
    ("Building", 590, 176, "#6f9bff", [(610, 245, "Next.js", "r"), (740, 318, "React", "r"), (640, 370, "Node.js", "r"), (765, 430, "FastAPI", "r")], [(0, 1), (1, 2), (2, 3), (0, 2)]),
    ("Automation", 60, 640, "#ff7a2b", [(85, 710, "n8n", "r"), (200, 782, "Make", "r"), (90, 862, "Zapier", "r"), (262, 866, "WhatsApp API", "r")], [(0, 1), (1, 2), (1, 3)]),
    ("Data and hosting", 500, 580, "#5fe0a8", [(530, 655, "PostgreSQL", "r"), (725, 722, "Supabase", "r"), (545, 775, "Docker", "r"), (735, 830, "Vercel", "r"), (600, 868, "GitHub", "r")],
     [(0, 1), (1, 2), (2, 3), (3, 4), (0, 2)]),
]


def tools():
    out = [dust(900, 1140, 260, 33)]
    for i, (n, tx, ty, c, stars, links) in enumerate(STARS):
        out.append(title(n, tx, ty, 38, c))
        out.append(f'<path d="{"".join(f"M{stars[a][0]} {stars[a][1]}L{stars[b][0]} {stars[b][1]}" for a, b in links)}" stroke="{c}" stroke-opacity=".55" stroke-width="2"/>')
        for k, (x, y, s, _) in enumerate(stars):
            out.append(f'<circle cx="{x}" cy="{y}" r="17" fill="{c}" opacity=".18"/><circle cx="{x}" cy="{y}" r="7" fill="{c}"/><circle class="t t{(i + k) % 3}" cx="{x}" cy="{y}" r="7" fill="#fff"/>')
            out.append(text(s, x + 20, y + 8, 25, CREAM, 700, extra=f'stroke="{INK}" stroke-width="4" paint-order="stroke"'))
    out.append(f'<path d="M40 922H860" stroke="{LINE}" stroke-width="2"/>')
    for x, h, rows in ((40, "I study", ("Computer Science", "Iqra University", "Islamabad, 2024 to 2028")), (370, "I speak", ("Balochi and Urdu", "English", "Sindhi")),
                       (620, "I play", ("Chess and boxing", "Cricket, badminton", "Weights, photography"))):
        out.append(title(h, x, 976, 36, SUN) + "".join(text(r, x, 1015 + k * 34, 23, CREAM if k == 0 else DIM) for k, r in enumerate(rows)))
    out.append(title("Tools", 38, 84, 70) + text("What I build with", 860, 78, 24, CREAM, 700, "end"))
    css = ".t{opacity:0;animation:t 5s infinite}.t1{animation-delay:1.7s}.t2{animation-delay:3.4s}@keyframes t{0%,60%,100%{opacity:0}80%{opacity:1}}"
    label = "Tools as constellations. " + ". ".join(n + ": " + ", ".join(s[2] for s in st) for n, _, _, _, st, _ in STARS) + ". Studies Computer Science at Iqra University, Islamabad, 2024 to 2028. Speaks Balochi, Urdu, English and Sindhi."
    return page(900, 1120, "".join(out), label, css)


TILES = [  # file, name, background, text colour, line, line, link word
    ("knot", "Knot", "#c8440a", "#ffeeda", "My student team", "reports to an AI.", "Open Knot"),
    ("frreviews", "FRreviews", "#173fc4", "#ffffff", "Catches the review", "before they walk out.", "Visit FRreviews"),
    ("ayini", "Ayini", "#0b3324", "#dff2df", "The Constitution of", "Pakistan, ready to answer.", "Read the code"),
    ("medride", "MEDride", "#f0b91b", "#17130a", "The rider names a price.", "The driver takes it or not.", "Read the code"),
    ("aurajob", "AuraJob", "#0f4a4c", "#d9fff0", "Drop in one CV. It finds", "jobs and drafts the letter.", "Try AuraJob"),
    ("terra", "Terra", "#4b1f6b", "#f3e4ff", "Repairs a failed Terraform", "run. A person approves.", "Read the code"),
]


def tile(n, bg, fg, a, b, go):
    body = title(n, 28, 70, 56, fg) + text(a, 29, 116, 25, fg) + text(b, 29, 147, 25, fg)
    body += text(go, 29, 206, 25, fg, 700) + f'<path d="M29 215H{29 + width(go, 25, 700):.0f}" stroke="{fg}" stroke-width="2"/>'
    return page(440, 236, body, f"{n}. {a} {b}", bg=bg)


def link(n, bg, fg):
    return page(440, 96, title(n, 28, 64, 46, fg) + f'<path d="M372 62L402 32M378 32H402V56" fill="none" stroke="{fg}" stroke-width="4"/>', n, bg=bg)
