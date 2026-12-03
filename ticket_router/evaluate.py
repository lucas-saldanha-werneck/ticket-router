import json
from collections import Counter

from .triage import triage

QUEUES = ["dlp", "proxy", "firewall", "edr", "other"]


def evaluate(tickets, rules=None):
    """Return metrics for a labelled list of {id, title, body, queue}."""
    rows, confusion = [], Counter()
    for t in tickets:
        r = triage(t["title"], t.get("body", ""), rules)
        rows.append({"id": t["id"], "expected": t["queue"], "got": r.queue,
                     "needs_human": r.needs_human, "reason": r.reason})
        confusion[(t["queue"], r.queue)] += 1
    n = len(rows)
    correct = sum(1 for r in rows if r["expected"] == r["got"])
    auto = [r for r in rows if not r["needs_human"]]
    auto_correct = sum(1 for r in auto if r["expected"] == r["got"])
    per_queue = {}
    for q in QUEUES:
        tp = confusion[(q, q)]
        fp = sum(confusion[(e, q)] for e in QUEUES if e != q)
        fn = sum(confusion[(q, g)] for g in QUEUES if g != q)
        per_queue[q] = {
            "precision": tp / (tp + fp) if tp + fp else None,
            "recall": tp / (tp + fn) if tp + fn else None,
        }
    return {
        "total": n,
        "accuracy": correct / n if n else None,
        "auto_routed": len(auto),
        "auto_accuracy": auto_correct / len(auto) if auto else None,
        "sent_to_human": n - len(auto),
        "wrong_and_auto": [r for r in auto if r["expected"] != r["got"]],
        "per_queue": per_queue,
        "confusion": {f"{e}->{g}": c for (e, g), c in sorted(confusion.items()) if e != g},
        "rows": rows,
    }


def load(path):
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def _pct(x):
    return "n/a" if x is None else f"{x:.0%}"


def report_md(m):
    lines = [
        "# Golden-set report (example data)", "",
        f"- Tickets: {m['total']}",
        f"- Accuracy if every ticket is routed: {_pct(m['accuracy'])}",
        f"- Routed automatically: {m['auto_routed']} (accuracy {_pct(m['auto_accuracy'])})",
        f"- Sent to a human: {m['sent_to_human']}", "",
        "| Queue | Precision | Recall |", "|---|---|---|",
    ]
    for q, v in m["per_queue"].items():
        lines.append(f"| {q} | {_pct(v['precision'])} | {_pct(v['recall'])} |")
    lines += ["", "## Confusions (expected -> got)", ""]
    lines += [f"- {k}: {c}" for k, c in m["confusion"].items()] or ["- none"]
    lines += ["", "## Wrong tickets routed with no human check", ""]
    lines += [f"- {r['id']}: expected {r['expected']}, got {r['got']}" for r in m["wrong_and_auto"]] or ["- none"]
    return "\n".join(lines) + "\n"
