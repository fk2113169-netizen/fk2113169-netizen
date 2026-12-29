"""Reads every public repo and gives each piece of code a place in the sky.

python build_index.py            downloads the repos with the gh command
python build_index.py some/dir   uses .tgz files already in that folder
"""
import collections, io, json, re, subprocess, sys, tarfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import numpy as np
from common import DATA, NAMES, OWNER, embed, words

CODE = {"py", "ts", "tsx", "js", "jsx", "mjs", "kt", "kts", "cs", "java", "cpp", "c", "h", "dart", "go",
        "sql", "tf", "ps1", "glsl", "frag", "vert", "html", "md", "ipynb", "asm", "yml", "yaml"}
SKIP = re.compile(r"(^|/)(node_modules|dist|build|bin|obj|\.next|vendor|venv|\.venv|__pycache__|Migrations|coverage|out)/"
                  r"|\.min\.|\.Designer\.cs$|\.d\.ts$|package-lock|pnpm-lock|(^|/)\.env", re.I)
LINES, PER_REPO = 40, 260
LANG = {"Jupyter Notebook": None, "CSS": None, "HTML": None, "Dockerfile": None, "Mako": None, "Batchfile": None}

# Knot's code is private. Only what its public page already says goes in.
KNOT = ["Knot. My student team reports to an AI manager agent that plans the work.",
        "Knot hands each student the next task in the right order, by skill.",
        "Knot talks to the lead once a day and reports progress.",
        "Knot counts work hours by itself when a shift starts.",
        "Knot is made with JavaScript, Node.js, Postgres and Gemini.",
        "Knot team app: sign in, read your letter, start your task.",
        "Knot lead approves finished work. A person has the last word over the agent.",
        "Knot client form asks what the project needs and splits it into tasks."]


def gh(*args, raw=False):
    out = subprocess.run(["gh", "api", *args], check=True, capture_output=True).stdout
    return out if raw else json.loads(out)


def pieces(repo, blob):
    with tarfile.open(fileobj=io.BytesIO(blob), mode="r:gz") as tar:
        for f in tar:
            path = f.name.split("/", 1)[-1]
            ext = path.rsplit(".", 1)[-1].lower()
            if not f.isfile() or ext not in CODE or SKIP.search(path) or f.size > 4_000_000 or f.size == 0:
                continue
            text = tar.extractfile(f).read().decode("utf8", "ignore")
            if ext == "ipynb":
                try:
                    cells = json.loads(text).get("cells", [])
                except ValueError:
                    continue
                for c in cells:
                    body = "".join(c.get("source", []))
                    if len(body) > 60:
                        yield path, 0, 0, body
                continue
            rows = text.splitlines()
            if max(map(len, rows), default=0) > 3000:      # bundled or generated
                rows = [r[:300] for r in rows]
            for i in range(0, len(rows), LINES):
                body = "\n".join(rows[i:i + LINES]).strip()
                if len(body) > 60:
                    yield path, i + 1, min(i + LINES, len(rows)), body


def spread(centres, radius, box, steps=900):
    """Push groups apart until none overlap, keeping neighbours near."""
    p, home = centres.copy(), centres.copy()
    x0, y0, x1, y1 = box
    for s in range(steps):
        d = p[:, None] - p[None]
        dist = np.linalg.norm(d, axis=2) + 1e-6
        gap = (radius[:, None] + radius[None]) - dist
        np.fill_diagonal(gap, 0)
        push = (d / dist[..., None]) * np.clip(gap, 0, None)[..., None]
        p += push.sum(1) * .16 + (home - p) * .004 * (1 - s / steps)
        p[:, 0] = p[:, 0].clip(x0 + radius, x1 - radius)
        p[:, 1] = p[:, 1].clip(y0 + radius, y1 - radius)
    return p


def rank(a):
    return (a.argsort().argsort() + .5) / len(a)


def layout(meta, v):
    """Similar projects sit near each other. Inside one, typical pieces sit in the middle."""
    group = np.array([NAMES.get(m[0], (m[0], ""))[0] for m in meta])
    names = sorted(set(group))
    mean = np.array([v[group == n].mean(0) for n in names])
    mean /= np.linalg.norm(mean, axis=1, keepdims=True)
    d2 = 2 - 2 * mean @ mean.T
    n = len(names); J = np.eye(n) - 1 / n
    w, e = np.linalg.eigh(-.5 * J @ d2 @ J)
    c = e[:, [-1, -2]] * np.sqrt(np.clip(w[[-1, -2]], 1e-9, None))
    c = np.stack([rank(c[:, 0]), rank(c[:, 1])], 1)
    x0, y0, x1, y1 = box = (22, 158, 878, 1000)
    count = np.array([(group == g).sum() for g in names])
    radius = 26 + np.sqrt(count) * 5.4
    c = spread(c * [x1 - x0, y1 - y0] + [x0, y0], radius + 7, box)
    xy = np.zeros((len(meta), 2))
    for i, g in enumerate(names):
        ids = np.where(group == g)[0]
        q = v[ids] - v[ids].mean(0)
        if len(ids) > 3:
            u = np.linalg.svd(q, full_matrices=False)[0]
            turn = rank(np.arctan2(u[:, 1], u[:, 0])) * 2 * np.pi
        else:
            turn = np.arange(len(ids)) * 2.1
        far = rank(np.linalg.norm(q, axis=1)) ** .68 * (radius[i] - 14)
        xy[ids] = c[i] + np.stack([np.cos(turn), np.sin(turn)], 1) * far[:, None]
    groups = [{"name": g, "x": round(float(c[i][0]), 1), "y": round(float(c[i][1]), 1), "r": round(float(radius[i]), 1), "n": int(count[i])}
              for i, g in enumerate(names)]
    return groups, xy


def main():
    folder = Path(sys.argv[1]) if len(sys.argv) > 1 else None
    repos = [r for r in gh(f"users/{OWNER}/repos?per_page=100&type=owner") if not r["fork"] and not r["private"]]
    meta, texts, langs = [], [], collections.Counter()
    with ThreadPoolExecutor(6) as pool:                     # six at a time
        lang = dict(zip([r["name"] for r in repos], pool.map(lambda r: gh(f"repos/{OWNER}/{r['name']}/languages"), repos)))
    for r in repos:
        name = r["name"]
        if name == OWNER or r["size"] == 0:
            continue
        langs.update(lang[name])
        blob = (folder / f"{name}.tgz").read_bytes() if folder else gh(f"repos/{OWNER}/{name}/tarball", raw=True)
        got = list(pieces(name, blob))
        if len(got) > PER_REPO:                             # keep documents, thin out the rest evenly
            docs = [g for g in got if g[0].lower().endswith(".md")][:60]
            rest = [g for g in got if g not in docs]
            keep = np.linspace(0, len(rest) - 1, PER_REPO - len(docs)).astype(int)
            got = docs + [rest[i] for i in keep]
        for path, a, b, body in got:
            meta.append([name, r["default_branch"], path, a, b])
            texts.append(f"{name} {path}\n{body}"[:1500])
    for k in KNOT:
        meta.append(["Knot", "", "", 0, 0]); texts.append(k)
    print(len(texts), "pieces from", len({m[0] for m in meta}), "repos")

    v = embed(texts)
    groups, xy = layout(meta, v)
    seen = collections.Counter(w for t in texts for w in set(words(t)))
    vocab = sorted(w for w, k in seen.items() if k >= 2 and len(w) < 16)
    total = {k: b for k, b in langs.items() if LANG.get(k, 1)}
    DATA.mkdir(exist_ok=True)
    np.save(DATA / "vectors.npy", np.round(v / np.abs(v).max() * 127).astype(np.int8))
    (DATA / "index.json").write_text(json.dumps({
        "groups": groups,
        "repos": len({m[0] for m in meta}) - 1, "languages": dict(sorted(total.items(), key=lambda k: -k[1])),
        "pieces": [m + [round(float(x), 1), round(float(y), 1)] for m, (x, y) in zip(meta, xy)],
        "words": [sorted(set(words(t))) and " ".join(sorted(set(words(t)))[:120]) for t in texts],
        "vocab": vocab}, separators=(",", ":"), ensure_ascii=False), encoding="utf8")
    print({k: round(b / sum(total.values()) * 100, 1) for k, b in total.items()})
    print({g["name"]: g["n"] for g in groups})


if __name__ == "__main__":
    main()
