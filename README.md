# 100-DAYS-OF-CYBERSECURITY-From-Scratch-
# Cybersecurity Journey

I'm building my technical skills from the ground up with the goal of working in cybersecurity.

## Current Focus

- Python
- Computer fundamentals
- Linux
- Networking
- Cybersecurity fundamentals
- Git/GitHub

## 90-Day Goal

Build practical technical skills and a portfolio suitable for applying to entry-level technology and cybersecurity opportunities.

## Day 30 — Synthetic Windows Identity Audit & SOC Triage

### What Was Built
- **Guided Identity Audit Pipeline (`src/day30/analyse_identity_events.py`):** Validates synthetic Windows identity audit JSONL records (`data/training/day30/identity_events.jsonl`), rejects naive timestamps and non-integer/bool IDs, normalizes offsets to UTC, quarantines malformed records, and exports `identity_timeline.csv`, `identity_summary.json`, and `invalid_records.jsonl`.
- **Independent Monitoring Challenge (`src/day30/independent_analyser.py`):** Processes a separate synthetic Northstar Services dataset (`data/training/day30/independent_identity_events.jsonl`) across `NS-AUTH-02` and `NS-APP-04`, tracks host-scoped record IDs and review flags, and generates outputs under `reports/day30/independent/`.
- **Unit Tests & SOC Handover Notes:** Verified with `unittest` suites under `tests/day30/`, design notes and write-ups under `docs/day30/`, and triage/handover notes under `reports/day30/independent/`.

### How to Run & Verify
```powershell
python -m py_compile src/day30/analyse_identity_events.py src/day30/independent_analyser.py
python src/day30/analyse_identity_events.py --input data/training/day30/identity_events.jsonl --output-dir reports/day30/processed
python src/day30/independent_analyser.py --input data/training/day30/independent_identity_events.jsonl --output-dir reports/day30/independent
python -m unittest discover -s tests/day30 -v
```

### Scope & Limitations
- All datasets, hostnames, accounts, groups, and IPs are **synthetic training data** and do not represent live Windows Security logs, Domain Controllers, or a confirmed security incident.
- Review flags indicate triage priority only and do not prove malicious activity.
