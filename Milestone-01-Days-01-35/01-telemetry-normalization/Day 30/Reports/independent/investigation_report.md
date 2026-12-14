# Day 30 Lab B - Independent Identity Investigation Report

## Scope and Guardrails
- **Synthetic Training Data Only:** All records, hosts (`NS-AUTH-02`, `NS-APP-04`), user/service accounts, groups, and IP addresses are synthetic test data for Northstar Services.
- **Read-Only Local Processing:** No live Windows Security logs, Domain Controllers, or real user accounts were accessed or modified.
- **Triage Priority vs. Proof:** Review flags highlight events or context that warrant human inspection; they **do not prove malicious activity**.

## 1. Observations (What the Processed Records Show)
- **Batch Processing Counts:** Processing `data/training/day30/independent_identity_events.jsonl` produced **13 valid record(s)**, **1 invalid record(s)**, **8 flagged for review**, and **0 duplicate host record_id pair(s)**.
- **Quarantined Record:** Line 14 was written to `reports/day30/independent/invalid_records.jsonl` with its line number and validation errors because its timestamp lacked a timezone offset and `outcome` had an unsupported value.
- **Timezone Normalization:** Non-UTC offsets (`+02:00` and `-05:00`) were normalized to UTC (`Z`) so `identity_timeline.csv` sorts chronologically across hosts.
- **Event Coverage:** The dataset spans account lifecycle (`4720`, `4722`), group changes (`4728`, `4729`, `4732`, `4733`), authentication (`4624`, `4625`), and service-account lockout/unlock (`4740`, `4767`) across `NS-AUTH-02` and `NS-APP-04`.

## 2. Hypotheses (Plausible Explanations Requiring Context)
- **Contractor Provisioning and Group Changes (`NORTHSTAR\m.patel`):** Account creation, enablement, temporary group additions/removals, and an `after-hours` note may reflect an approved onboarding or maintenance window, or unauthorized privilege staging if change tickets do not match.
- **Service Account Failures, Lockout, and Unlock (`NORTHSTAR\batch.runner`):** Failed logons (`4625`) followed by `4740`, `4767`, and `4624` could stem from stale/misconfigured service credentials or repeated authentication failures.
- **Shared `logon_id` Across Hosts (`0x910`):** Observing `0x910` on both `NS-AUTH-02` and `NS-APP-04` in synthetic records may reflect test fixture design or separate host logons rather than a confirmed single session.

## 3. Conclusions and Scope Limits
- **What Can Be Supported:** Schema enforcement, `bool`-safe integer checks, UTC timestamp normalization, non-crashing quarantine with line numbers and error reasons, and chronological CSV/JSON reporting all ran as expected, with all 14 unit tests passing.
- **What Cannot Be Claimed:** This synthetic dataset **cannot** confirm a real incident, prove compromise of any account, or prove cross-host session continuity without native Windows Security XML, logon-type details, and full Domain Controller and endpoint telemetry.

## 4. Exact Reproduction Commands
```powershell
Set-Location "C:\Users\Admin\OneDrive\Documentos\PORTFOLIO\100-days-of-cybersecurity"
python -m py_compile src/day30/independent_analyser.py
python src/day30/independent_analyser.py --input data/training/day30/independent_identity_events.jsonl --output-dir reports/day30/independent
python -m unittest discover -s tests/day30 -v
```
