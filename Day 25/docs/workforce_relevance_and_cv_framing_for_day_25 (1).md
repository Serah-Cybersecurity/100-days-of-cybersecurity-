# Workforce Relevance and CV Framing — Day 25 Windows Endpoint Investigation

## Why Section 10 Matters for My Career Strategy

After completing all the technical work for Case `NS-2026-025`—validating `data\training\day25_endpoint_events.jsonl`, building `src\build_day25_timeline.py`, passing all 10 unit tests in `tests\test_day25_timeline.py`, generating `reports\day25\day25_timeline.csv` and `reports\day25\evidence-register.csv`, and writing my 10-section final report (`day-25\reports\ns-2026-025-final-report.md`)—**Section 10** focuses on how to translate this lab into real job readiness without overstating what it is.

As a beginner aiming for global security roles, how accurately I describe my projects matters just as much as the code and reports themselves. Hiring managers and security engineers spot exaggerated claims right away. Being upfront that this is a **synthetic defensive investigation project**—and explaining the exact engineering, correlation, and documentation habits I practiced—shows integrity and analytical maturity.

## 1. How My Day 25 Work Maps to Real Security Roles

Every component I built and verified during Day 25 practices a core part of a security analyst's day-to-day workflow:

| Project Capability | Workplace Relevance | How I Practiced It in Day 25 (Verified Artifacts) |
| :--- | :--- | :--- |
| **Event interpretation** | SOC alert triage | Examined Windows Security (`4624`, `4625`, `4634`, `4672`, `4688`) and Sysmon (`1`, `3`, `5`) records carefully on `NS-WKS-014` rather than guessing malice from a single event. |
| **Authentication analysis** | Identity and access investigations | Separated the two successful interactive logons (`4624` under `0x4A1` at `09:00:00Z` vs. `0x4A2` at `09:03:00Z`), analyzed the `4625` failed logon (`09:02:00Z`, `logon_id: null`, `source_ip: 192.0.2.44`), and tracked `4634` (`09:10:00Z`) and `4672` (`09:12:00Z`). |
| **Process correlation** | Endpoint investigations | Compared Security `4688` (`09:04:00Z`, `process_guid: null`) with Sysmon `1` (`09:04:01Z`, `process_guid: {TRAINING-PROC-001}`, `parent_process_guid: {TRAINING-PROC-000}`) for `C:\Windows\System32\notepad.exe` under session `0x4A2`. |
| **Sysmon analysis** | Endpoint detection and monitoring | Correlated `{TRAINING-PROC-001}` across Sysmon `1` (creation), Sysmon `3` (`09:06:00Z`, `source_ip: 203.0.113.20`), and Sysmon `5` (`09:15:00Z`, termination) while noting missing port/protocol, baseline, and Sysmon configuration context. |
| **Timeline creation** | Incident investigation | Normalized ISO 8601 timestamps to UTC and sorted all 9 records chronologically into `reports\day25\day25_timeline.csv` (`10` lines including header). |
| **Data validation** | Security data engineering | Validated required fields, non-empty strings, timezone-aware timestamps, and true integer `event_id` values (explicitly rejecting Python `bool` values) while routing invalid lines to `reports\day25\day25_invalid_records.jsonl` (`0` quarantined on the clean dataset). |
| **Python automation** | Repeatable analyst workflows | Built `src\build_day25_timeline.py` using Python standard-library modules (`csv`, `json`, `datetime`, `timezone`, `pathlib`) as a repeatable processor that keeps the original JSONL dataset intact. |
| **Unit testing** | Quality assurance | Created `tests\test_day25_timeline.py` with 10 `unittest` cases covering UTC parsing, `+03:00` offset conversion, naive/missing timestamps, string/boolean `event_id`, missing/empty hostnames, optional fields absent, and malformed JSONL quarantine (`Ran 10 tests in 0.022s` — `OK`). |
| **Evidence register** | Investigation documentation | Built and programmatically verified `reports\day25\evidence-register.csv` (`E-001`–`E-009` mapped to `line-1`–`line-9`) with explicit `High`/`Moderate` confidence ratings and evidence limitations. |
| **Written report** | Analyst communication and escalation | Produced an 81-line structured final report (`day-25\reports\ns-2026-025-final-report.md`) covering all 10 required sections and ending with a clear, defensible disposition (`Inconclusive from supplied evidence – further investigation warranted`). |

## 2. Accurate CV and Portfolio Description

### Strict Accuracy Standard
* **What I must never claim:** I never claim that I investigated a real security incident, analyzed live enterprise intrusion logs, or caught a real threat actor.
* **What I clearly state:** This is a **synthetic defensive investigation project** built to practice repeatable log validation, UTC timeline generation, identifier correlation, evidence registration, and structured reporting.

### Verified CV Project Description
> **Windows Endpoint Investigation Casefile:** Built a Python-based investigation workflow using synthetic Windows Security and Sysmon telemetry. Validated JSONL records, normalised timestamps, generated chronological event timelines, correlated authentication and process activity, and documented investigation findings, evidence limitations and recommended follow-up.

### How I Apply This Framing Across My Applications
* **On my CV / Resume:** Use concise, verified phrasing like the project summary above, highlighting Python standard-library automation, unit testing (`unittest`), Windows Security/Sysmon event correlation (`logon_id`, `process_guid`), and structured investigation reporting.
* **In my GitHub README:** Explicitly note that Case `NS-2026-025` uses a fictional training dataset (`data/training/day25_endpoint_events.jsonl`), link directly to `src/build_day25_timeline.py`, `tests/test_day25_timeline.py`, `reports/day25/day25_timeline.csv`, `reports/day25/evidence-register.csv`, and my final report, and preserve my original Day 24 files alongside Day 25.
* **In technical interviews:** Walk through how I separate **observations** from **inferences** and **hypotheses**, why `0x4A1` and `0x4A2` are separate logon sessions, why a failed logon (`4625`) or network event (`Sysmon 3`) is not automatic proof of compromise, and why stating dataset limitations and follow-up telemetry needs is essential before escalating.

## 3. What I Must Remember Going Forward

* **Precision builds credibility:** Global tech and security teams value analysts who describe synthetic lab work honestly and never overclaim what partial telemetry proves.
* **End-to-end engineering + analysis stands out:** Pairing defensive data validation and unit tests with disciplined investigation notes and an evidence register shows both technical execution and clear communication.
* **Evidence discipline stays constant:** Always keep source JSONL datasets intact, treat CSV timelines as derived outputs, and base conclusions strictly on verified correlation keys.

## Reference Resources

* [NIST SP 800-61 Rev. 3 — Incident Response Recommendations and Considerations](https://csrc.nist.gov/pubs/sp/800/61/r3/final)
* [SANS — SOC & Incident Handling Resources](https://www.sans.org/cyber-security-skills/incident-handling/)
* [Microsoft Learn — Windows Security Auditing Reference (`4624`, `4625`, `4634`, `4672`, `4688`)](https://learn.microsoft.com/en-us/azure/sentinel/windows-security-event-id-reference)
* [Microsoft Learn — Sysmon Documentation (`Event ID 1`, `Event ID 3`, `Event ID 5`)](https://learn.microsoft.com/en-us/windows/security/operating-system-security/sysmon/)