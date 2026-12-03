import pathlib

from ticket_router.cli import main
from ticket_router.evaluate import evaluate, load, report_md

GOLDEN = pathlib.Path(__file__).parent.parent / "examples" / "golden.json"


def test_golden_file_is_marked_as_example_and_has_all_queues():
    data = load(GOLDEN)
    assert all(t["example"] is True for t in data)
    assert {t["queue"] for t in data} == {"dlp", "proxy", "firewall", "edr", "other"}


def test_metrics_on_tiny_set():
    tickets = [
        {"id": "1", "title": "firewall porta", "queue": "firewall"},
        {"id": "2", "title": "malware ransomware", "queue": "edr"},
        {"id": "3", "title": "malware ransomware", "queue": "dlp"},  # wrong on purpose
    ]
    m = evaluate(tickets)
    assert m["total"] == 3
    assert abs(m["accuracy"] - 2 / 3) < 1e-9
    assert m["confusion"] == {"dlp->edr": 1}
    assert m["wrong_and_auto"][0]["id"] == "3"


def test_golden_accuracy_does_not_regress():
    m = evaluate(load(GOLDEN))
    assert m["accuracy"] >= 0.9
    assert m["auto_accuracy"] >= 0.95


def test_report_mentions_example_data():
    assert "example data" in report_md(evaluate(load(GOLDEN)))


def test_cli_route_prints_json(capsys):
    assert main(["route", "Liberar porta 443", "--body", "regra no firewall"]) == 0
    assert '"queue": "firewall"' in capsys.readouterr().out
