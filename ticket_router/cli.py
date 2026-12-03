import argparse
import json
import sys

from .evaluate import evaluate, load, report_md
from .triage import triage


def main(argv=None):
    p = argparse.ArgumentParser(prog="ticket-router", description="Route security tickets to a queue.")
    sub = p.add_subparsers(dest="cmd", required=True)
    r = sub.add_parser("route", help="route one ticket")
    r.add_argument("title")
    r.add_argument("--body", default="")
    e = sub.add_parser("eval", help="evaluate against a labelled JSON file")
    e.add_argument("path")
    e.add_argument("--json", action="store_true")
    a = p.parse_args(argv)
    if a.cmd == "route":
        res = triage(a.title, a.body)
        print(json.dumps(res.__dict__, ensure_ascii=False, indent=2))
    else:
        m = evaluate(load(a.path))
        sys.stdout.write(json.dumps(m, ensure_ascii=False, indent=2) + "\n" if a.json else report_md(m))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
