import re
import unicodedata
from dataclasses import dataclass, field

from .rules import DEFAULT_QUEUE, MIN_SCORE, RULES, TIE_RATIO


def normalize(text: str) -> str:
    """Lowercase, drop accents, collapse punctuation to single spaces."""
    text = unicodedata.normalize("NFKD", text.lower())
    text = "".join(c for c in text if not unicodedata.combining(c))
    return re.sub(r"[^a-z0-9]+", " ", text).strip()


@dataclass
class Result:
    queue: str
    needs_human: bool
    scores: dict
    evidence: dict = field(default_factory=dict)
    reason: str = ""


def _contains(text: str, term: str) -> bool:
    return re.search(r"\b" + re.escape(term) + r"\b", text) is not None


def triage(title: str, body: str = "", rules=None) -> Result:
    rules = RULES if rules is None else rules
    text = normalize(f"{title} {title} {body}")  # title counts double
    scores, evidence = {}, {}
    for queue, terms in rules.items():
        hits = {t: w for t, w in terms.items() if _contains(text, normalize(t))}
        scores[queue] = sum(hits.values()) * (2 if hits and any(_contains(normalize(title), normalize(t)) for t in hits) else 1)
        if hits:
            evidence[queue] = sorted(hits)
    ranked = sorted(scores.items(), key=lambda kv: (-kv[1], kv[0]))
    top_q, top_s = ranked[0]
    second_s = ranked[1][1] if len(ranked) > 1 else 0
    if top_s < MIN_SCORE:
        return Result(DEFAULT_QUEUE, True, scores, evidence, "no queue reached the minimum score")
    if second_s >= TIE_RATIO * top_s:
        return Result(top_q, True, scores, evidence, "two queues are close; a human should pick")
    return Result(top_q, False, scores, evidence, "clear winner")
