"""Draws the galaxy, and turns text into shapes. Text becomes shapes, so it looks the same everywhere."""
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
for w, name in ((500, "Hanken-500"), (700, "Hanken-700"), (800, "Hanken-800"), ("mono", "JetBrainsMono-Regular")):
    f = TTFont(HERE / "fonts" / f"{name}.ttf")
    FONT[w] = (f.getGlyphSet(), f.getBestCmap(), f["head"].unitsPerEm)
INK, CREAM, DIM, LINE = "#0d0b09", "#fff7ea", "#b9ae9d", "#3a332b"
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
                hit += sum(1 for b in boxes if b[0] - 34 < x < b[2] + 34 and b[1] - 30 < y < b[3] + 30)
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
