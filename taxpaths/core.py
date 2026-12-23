"""Evidence, provenance and comparison helpers shared by country models."""

import hashlib
import json
from pathlib import Path

# Evidence classes, from the roadmap (section 5). Lower rank is weaker evidence.
SUPPORTED, CONDITIONAL, INTERPRETIVE, REJECTED = "supported", "conditional", "interpretive", "rejected"
RANK = {SUPPORTED: 3, CONDITIONAL: 2, INTERPRETIVE: 1, REJECTED: 0}


def load_json(path):
    return json.loads(Path(path).read_text(encoding="utf-8"))


def fingerprint(obj):
    return hashlib.sha256(json.dumps(obj, sort_keys=True, ensure_ascii=False).encode()).hexdigest()[:16]


class Rules:
    """The corpus. Values are read only through here, so every use is traceable."""

    def __init__(self, corpus):
        self.corpus = corpus
        self.used = set()

    def __getitem__(self, name):
        self.used.add(name)
        return self.corpus["values"][name]["value"]

    def assumptions(self, names):
        out = []
        for n in sorted(names):
            v = self.corpus["values"][n]
            if v["status"] != "published":
                out.append({"value": n, "assumed": v["value"], "source": v["source"]})
        return out


class OutOfModel(ValueError):
    """An input the sketch does not model. Refused rather than silently ignored."""


FACT_STATES = ("established", "projected", "unknown", "false")


def classify_fact(company, fact, label):
    state = company["facts"].get(fact, "unknown")
    if state not in FACT_STATES:
        # A JSON false is not the word "false", and a misspelt state is not an unknown one.
        raise OutOfModel(f"the fact {fact} is {state!r}; write one of these words: {', '.join(FACT_STATES)}.")
    if state == "established":
        return SUPPORTED, []
    if state == "false":
        return REJECTED, [f"{label}: the company file says this is not so ({fact}). The engine will not assume it."]
    return CONDITIONAL, [f"{label}: depends on a fact that is {state}, not established ({fact})."]


def pareto(points, keys):
    """Points not dominated on every key (all maximised)."""
    front = []
    for p in sorted(points, key=lambda p: tuple(-p[k] for k in keys)):
        if not any(all(q[k] >= p[k] for k in keys) and any(q[k] > p[k] for k in keys) for q in front):
            front.append(p)
    return front
