"""What the index and the search share."""
import json, re
from pathlib import Path
import numpy as np

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data"
OWNER = "fk2113169-netizen"
MODEL = "sentence-transformers/all-MiniLM-L6-v2"

# repo name -> (name in the sky, colour)
NAMES = {
    "Ayini": ("Ayini", "#5fe0a8"), "FRreviews": ("FRreviews", "#6f9bff"),
    "MED-RIDE": ("MEDride", "#ffd02e"), "MEDride": ("MEDride", "#ffd02e"),
    "Aurajob-s": ("AuraJob", "#6fe3ea"), "TerraformAgent": ("Terra", "#ff8fbd"),
    "Fraud-Detection-project": ("Fraud Detection", "#f3efe6"),
    "School-LMS-": ("School LMS", "#c9a4ff"), "LMS-system": ("School LMS", "#c9a4ff"),
    "Eco-MatchAi": ("EcoMatch", "#b6e36a"), "Automation": ("WhatsApp & Voice", "#7fd6b0"),
    "customer-churn-retention-engine": ("Churn Engine", "#ffb27a"),
    "Hireme-Agent": ("HireMe Agent", "#e9c9a0"), "Hireme-Agentt": ("HireMe Agent", "#e9c9a0"),
    "Agentic-Engineering-Command-Center": ("Command Center", "#ff9d8a"),
    "Gesture-controlled-flower": ("Noir Bloom", "#ff8a8a"), "AR-Hand": ("AR Particles", "#a9d8ff"),
    "semantic-stream": ("SemanticStream", "#ffe59a"), "chatbot": ("EcoSort", "#9be08a"),
    "Multiple-Agent-system": ("Bootcamp Builder", "#d8c7ff"), "Faraz-portfolio": ("Portfolio", "#ffcfb0"),
    "GitHub-Automation-Workshop": ("GitHub Workshop", "#c7d3ff"),
    "Resume-Roaster": ("Resume Roast", "#ffb0a0"), "Chesshub": ("ChessHub", "#e8e0d0"),
    "Knot": ("Knot", "#ff7a2b"),
}
WORD = re.compile(r"[a-z][a-z0-9+#]*")


def words(text):
    text = re.sub(r"\S+@\S+|https?://\S+", " ", text)          # no addresses in the index
    text = re.sub(r"([a-z0-9])([A-Z])", r"\1 \2", text)
    return [w for w in WORD.findall(text.lower()) if 1 < len(w) < 20 and sum(c.isdigit() for c in w) < 3]


def embed(texts):
    from fastembed import TextEmbedding
    model = TextEmbedding(MODEL)
    v = np.array(list(model.embed(texts, batch_size=64)), dtype=np.float32)
    return v / np.linalg.norm(v, axis=1, keepdims=True)


def load():
    index = json.loads((DATA / "index.json").read_text(encoding="utf8"))
    v = np.load(DATA / "vectors.npy").astype(np.float32)
    return index, v / np.linalg.norm(v, axis=1, keepdims=True)
