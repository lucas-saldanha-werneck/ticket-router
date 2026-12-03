# ticket-router

Sends security-operations tickets to the right queue (DLP, proxy, firewall, EDR) with plain keyword rules, and measures how well it does on a labelled set of tickets.

Independent demo, not affiliated with CI&T (cliente não diz). All tickets in `examples/golden.json` are invented examples, written in Portuguese. No real data is used.

## Why

A security team gets tickets like "site blocked", "VPN drops", "EDR flagged a laptop". Each one belongs to a different queue, and a wrong queue costs hours. A common idea is to hand this to an LLM. Before you do that you need two things: a baseline that is cheap and explainable, and a labelled set that tells you whether a change helped. This repo is that baseline and that measuring stick.

## What it does

- `triage()` scores each queue by weighted keywords (accents and case ignored, whole words only; a hit in the title counts double).
- It returns the queue, the matched words, and a flag `needs_human`. The flag is set when no queue reaches a minimum score, or when the second queue is within 75% of the first.
- `eval` runs the router on a labelled JSON file and prints accuracy, precision and recall per queue, the confusions, and the wrong tickets that were routed without a human check.
- Rules live in `ticket_router/rules.py`. Edit them and run `eval` again.

Standard library only. Python 3.10 or newer.

## Run it

```sh
python3 -m ticket_router route "VPN cai a cada 10 minutos" --body "timeout de conexão"
python3 -m ticket_router eval examples/golden.json
```

Tests:

```sh
python3 -m venv .venv && .venv/bin/pip install pytest
.venv/bin/python -m pytest -q
```

## Result on the example set

40 invented tickets, 5 queues (`other` is the catch-all):

- Accuracy if every ticket is routed: 95% (38 of 40).
- 33 tickets were routed automatically, with 97% accuracy. 7 went to a human; 6 of those are `other` tickets, which have no matching keywords by design.
- Two mistakes: one DLP ticket ("upload blocked in the proxy, file with customer data") went to proxy but was flagged for a human. One `other` ticket went to DLP with no flag.

The no-flag mistake is the useful one. "Quero entender como funciona DLP" is a person asking about DLP for a training, not reporting an incident. Keyword rules see the word and route it. They cannot tell a mention from a request. That is the case where a language model should help, and this set can show whether it does.

## What was tested

- The text normalizer, the whole-word matching, the tie rule and the minimum-score rule, with unit tests.
- The metric code on a tiny set where the right numbers are known by hand.
- The CLI `route` command output.
- A guard that the example file is marked as example data and covers all five queues.
- A guard that accuracy on the example set stays at or above 90%.

All tests run offline. The CI workflow runs them on every push.

## What was not tested

- Real tickets. I wrote the rules and the 40 tickets myself, in the same sitting, so the 95% is optimistic. Treat it as a check that the code works, not as a measure of quality.
- Any ticketing system, ServiceNow included. There is no integration here.
- Any LLM. None is called. The evaluator takes any router with the same inputs and outputs, but I did not plug one in.
- Tickets in English or mixed language, long email threads, or attachments.
- Volume and speed.

## Layout

```
ticket_router/rules.py      keyword weights, thresholds
ticket_router/triage.py     scoring and the needs_human flag
ticket_router/evaluate.py   metrics and markdown report
ticket_router/cli.py        route / eval commands
examples/golden.json        40 invented, labelled tickets
tests/                      pytest, offline
```
