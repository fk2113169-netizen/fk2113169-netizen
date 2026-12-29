"""Answers visitors' questions by searching the code, then redraws the page.

python ask.py issues        answer every open issue whose title starts with "ask:"
python ask.py reply         post the answers and close those issues (after the push)
python ask.py say "words"   put a sample question in the sky
python ask.py draw          redraw everything with fresh numbers
"""
import hashlib, json, math, re, subprocess, sys, time
from urllib.parse import quote
import numpy as np
import draw, orbit
from activity import activity
from common import DATA, NAMES, OWNER, ROOT, embed, load, words

SKY, ASKS, REPLIES = ROOT / "sky", DATA / "asks.json", ROOT / ".replies.json"
SHOWN, LONGEST, PER_PERSON, PER_DAY, WEAK = 3, 44, 5, 80, .3
# Everyday words that may not appear in the code. Anything outside this list and the
# words of the code itself is searched but never drawn on the page.
PLAIN = set("""a about after agent all an and any app are at be best build built by can code did do does doing done every explain
find for from get got had has have he her him his how i in into is it its made make makes me most my need of off on one or our out
own people person project projects show some system than that the their them they thing things this to up use used uses using was
way we were what when where which who whose why will with work working works you your real live track tracking game games music
image images video website websites mobile phone computer secure security fast faster speed learn learning student students school""".split())
NEVER = set("""kill die dead death hate stupid idiot ugly dumb fool sex sexy porn nude naked rape gay lesbian slut whore bitch bastard
shit fuck fucking ass damn crap dick cock pussy nazi terrorist bomb gun drug drugs racist scam scammer fraudster fake liar thief
loser trash garbage worst terrible sucks suck penis vagina boob boobs suicide murder kafir hacked hacker
faraz ahmed""".split())   # my name too: questions are about code, not a person


def clean(raw):
    q = re.sub(r"[^a-z0-9 .+#?'-]", " ", raw.lower())
    return re.sub(r"\s+", " ", q).strip()


def allowed(q, vocab):
    w = re.findall(r"[a-z]+", q)
    return bool(w) and len(q) <= LONGEST and not NEVER & set(w) and all(x in PLAIN or x in vocab for x in w if x != "s")


def search(q, index, v, top=3):
    """Two steps, like Ayini: match the words, then match the meaning."""
    meaning = v @ embed([q])[0]
    bags = search.bags = getattr(search, "bags", None) or [set((b or "").split()) for b in index["words"]]
    want = [w for w in set(words(q)) if w not in PLAIN or w in ("live", "track", "tracking", "agent", "secure", "security")]
    rare = {w: math.log(1 + len(bags) / (1 + sum(w in b for b in bags))) for w in want}
    whole = sum(rare.values()) or 1
    word = np.array([sum(rare[w] for w in want if w in b) / whole for b in bags])
    score = .78 * meaning + .22 * word
    hits, seen = [], set()
    for i in np.argsort(-score):
        p = index["pieces"][i]
        key = (p[0], p[2]) if p[2] else (p[0], int(i))
        if key in seen:
            continue
        seen.add(key)
        hits.append((int(i), round(float(score[i]), 2)))
        if len(hits) == top:
            return hits


def where(p):
    if not p[2]:
        return "https://knot-team.vercel.app", "public page"
    url = f"https://github.com/{OWNER}/{p[0]}/blob/{p[1]}/{quote(p[2])}"
    if p[3]:
        url += ("?plain=1" if p[2].lower().endswith(".md") else "") + f"#L{p[3]}-L{p[4]}"
    return url, p[2]


def table(index, hits):
    rows = ["| Match | Project | Where |", "| --- | --- | --- |"]
    for h, s in hits:
        p = index["pieces"][h]
        url, label = where(p)
        label = label.rsplit("/", 1)[-1].replace("|", " ").replace("`", "")
        lines = f", lines {p[3]} to {p[4]}" if p[3] else ""
        rows.append(f"| {s:.2f} | {NAMES.get(p[0], (p[0],))[0]} | [{label}]({url}){lines} |")
    return "\n".join(rows)


def redraw(index, v, asks):
    SKY.mkdir(exist_ok=True)
    now = [dict(a, hits=search(a["q"], index, v)) for a in asks[:SHOWN]]
    act = activity()
    dynamic = {"galaxy": draw.galaxy(index, now), "ask": orbit.box(index, now)}
    names = {}
    for kind, svg in dynamic.items():                       # a new name each time, so nobody sees an old copy
        names[kind] = f"{kind}-{hashlib.sha256(svg.encode()).hexdigest()[:10]}.svg"
    fixed = {"orbit": orbit.header(), "about": orbit.about(index["languages"], act["repos"]), "pulse": orbit.pulse(act["weeks"]), "build": orbit.heading("What I build"),
             "portfolio": orbit.button("Portfolio", "#ffd02e", "#0d1117"), "linkedin": orbit.button("LinkedIn", "#0a66c2", "#ffffff"), "button": orbit.button("Ask my code", "#2b333d", "#ffffff")}
    fixed |= {t[0]: orbit.tile(*t[1:]) for t in orbit.TILES}
    files = {names[k]: v for k, v in dynamic.items()} | {f"{k}.svg": v for k, v in fixed.items()}
    for old in SKY.glob("*.svg"):
        if old.name not in files:
            old.unlink()
    for name, svg in files.items():
        (SKY / name).write_text(svg, encoding="utf8", newline="\n")
    a = now[0]
    who = f'<b>@{a["by"]}</b> asked' if a.get("by") else "Sample question:"
    blocks = {"ask": f'<a href="{ask_link("")}"><img src="sky/{names["ask"]}" width="100%" alt="Ask my code anything. Click to ask a question."></a>',
              "links": f'{who} <b>{a["q"]}</b>\n\n{table(index, a["hits"])}',
              "galaxy": f'<img src="sky/{names["galaxy"]}" width="100%" alt="A map of my code. Every dot is a piece of a project.">'}
    page = ROOT / "README.md"
    text = page.read_text(encoding="utf8")
    for k, b in blocks.items():
        text = re.sub(rf"(<!-- {k} -->).*?(<!-- /{k} -->)", lambda m: f"{m[1]}\n{b}\n{m[2]}", text, flags=re.S)
    page.write_text(text, encoding="utf8", newline="\n")


def ask_link(q):
    body = "Finish the title with your question, then press the green button.\nYour username and question will be public on Faraz's profile. The answer takes a minute or two."
    return f"https://github.com/{OWNER}/{OWNER}/issues/new?title={quote('ask: ' + q)}&body={quote(body)}"


def gh(*args):
    return subprocess.run(["gh", *args], check=True, capture_output=True, text=True, encoding="utf8").stdout


def main():
    job = sys.argv[1]
    if job == "reply":
        for r in json.loads(REPLIES.read_text(encoding="utf8")) if REPLIES.exists() else []:
            gh("issue", "comment", str(r["n"]), "-R", f"{OWNER}/{OWNER}", "-b", r["say"])
            gh("issue", "close", str(r["n"]), "-R", f"{OWNER}/{OWNER}")
        return
    index, v = load()
    vocab = set(index["vocab"])
    asks = json.loads(ASKS.read_text(encoding="utf8")) if ASKS.exists() else []
    if job == "say":
        q = clean(sys.argv[2])
        if not allowed(q, vocab):
            sys.exit("That question can't be shown: too long, or it has a word my code doesn't use.")
        asks.insert(0, {"q": q, "by": "", "at": int(time.time())})
    if job == "issues":
        todo = json.loads(gh("api", f"repos/{OWNER}/{OWNER}/issues?state=open&sort=created&direction=asc&per_page=50"))
        replies, changed = [], False
        for t in todo:
            if "pull_request" in t or not t["title"].lower().startswith("ask:"):
                continue
            q, by, day = clean(t["title"][4:])[:200], t["user"]["login"], time.time() - 86400
            if not q or not re.fullmatch(r"[A-Za-z0-9-]{1,39}", by):
                replies.append({"n": t["number"], "say": "Add your question after `ask:` in the title and try again."})
                continue
            hits = search(q, index, v)
            recent = [a for a in asks if a["at"] > day]
            say = f"Closest code to your question:\n\n{table(index, hits)}\n\n"
            if not allowed(q, vocab):
                say += f"I kept it off the profile picture. Only questions under {LONGEST} letters, made of words my code uses, are drawn there."
            elif hits[0][1] < WEAK:
                say += "Nothing in my code is a close match, so I left the picture as it was."
            elif sum(a["by"] == by for a in recent) >= PER_PERSON or len(recent) >= PER_DAY:
                say += "The sky is full for today, so I left the picture as it was. Try again tomorrow."
            else:
                asks.insert(0, {"q": q, "by": by, "at": int(time.time())})
                say += f"Your question is now on [the profile](https://github.com/{OWNER}). Refresh the page to see it."
                changed = True
            replies.append({"n": t["number"], "say": say})
        REPLIES.write_text(json.dumps(replies), encoding="utf8")
        print(len(replies), "answered")
        if not changed:
            return
    asks = asks[:200]
    ASKS.write_text(json.dumps(asks, indent=0), encoding="utf8", newline="\n")
    redraw(index, v, asks)


if __name__ == "__main__":
    main()
