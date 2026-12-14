# Windows Endpoint Monitoring Lab

## 1. Project Overview

This is a defensive cybersecurity learning project focused on Windows endpoint event analysis using synthetic telemetry and a Python script in my `~/cybersecurity-journey/day-24` workspace (inside my `100-DAYS-OF-CYBERSECURITY-From-Scratch-` repository on Parrot OS), alongside hands-on Windows PowerShell, Windows Event Log, and Sysmon inspection.

The project demonstrates streaming JSONL line parsing, required-field, timestamp, and type validation, event ID counting, logon summarisation (`4624` and `4625`), chronological timeline sorting, invalid-record quarantine, automated `unittest` testing, and structured SOC triage and investigation reporting.

## 2. Objectives

- Understand Windows endpoint telemetry across Windows Security auditing logs and Sysmon operational events.
- Work with key Windows Security and Sysmon event IDs (`4624`, `4625`, `4688`, `1102`, Sysmon `1`, and Sysmon `3` in my lab runs, plus broader Windows/Sysmon event concepts).
- Read JSONL records line by line without loading an entire dataset into memory at once.
- Validate required fields (`timestamp`, `host`, `channel`, `event_id`), ISO-8601 timestamps, and integer `event_id` values before counting or sorting records.
- Summarise selected event types and logon counts (`successful_logons` and `failed_logons`) and build a chronologically sorted `timeline`.
- Generate JSON summary reports and quarantine malformed/invalid lines with line numbers and reasons rather than crashing.
- Document assumptions, missing evidence, and limitations honestly without jumping to unsupported conclusions.

## 3. Scope

This is a **local educational prototype** built for hands-on learning and portfolio documentation using synthetic telemetry.

It **does not** provide endpoint protection, antivirus functionality, enterprise EDR, automated incident response, or production SIEM capabilities. Any real Windows event exports stay strictly local on my Windows machine and are never pushed to GitHub.

## 4. Architecture

```text
Input JSONL
    -> Record parsing
    -> Validation
    -> Event summarisation
    -> Report generation
    -> Analyst review
```

## 5. Technologies

- Windows PowerShell (Administrator PowerShell 5.1 with `Get-WinEvent -FilterHashtable`, UTC formatting with `ToUniversalTime().ToString("o")`, and XML inspection via `ToXml()`)
- Windows Event Log (`Security` channel)
- Sysmon (`Microsoft-Windows-Sysmon/Operational`, optional/lab telemetry channel)
- Python 3 (Python 3.13.5 in `.venv`, using standard-library modules: `argparse`, `collections.Counter`, `datetime`, `json`, `logging`, `pathlib`, `tempfile`, `typing`, `unittest`)
- JSON / JSONL (one JSON record per line for line-by-line parsing and validation)
- Git / GitHub (`git` 2.47.3 pushing to `origin/main` in `Serah-Cybersecurity/100-DAYS-OF-CYBERSECURITY-From-Scratch-`)
- `unittest` (Python standard-library automated unit testing)

## 6. Project Structure

```text
day-24/
├── README.md
├── requirements.txt
├── .gitignore
│
├── data/
│   ├── raw/
│   │   ├── endpoint_events.jsonl
│   │   └── ws_fin_04_events.jsonl
│   ├── processed/
│   └── quarantine/
│       └── invalid_events.jsonl
│
├── src/
│   └── analyse_events.py
│
├── tests/
│   ├── test_analyse_events.py
│   └── fixtures/
│       └── out_of_order_events.jsonl
│
├── reports/
│   ├── endpoint_summary.json
│   ├── ws_fin_04_summary.json
│   └── ws_fin_04_investigation.md
│
├── docs/
│   ├── ws-fin-04-hands-on-triage.md
│   ├── architecture.md
│   ├── data_dictionary.md
│   ├── investigation_report.md
│   ├── testing.md
│   └── limitations.md
│
└── screenshots/
```

*(Note: `reports/ws_fin_04_investigation.md` and `docs/ws-fin-04-hands-on-triage.md` were created and pushed during my Day 24 lab runs; `requirements.txt` and the remaining `docs/*.md` files are included in this documentation set for my repository layout.)*

## 7. Installation

From `~/cybersecurity-journey/day-24` on Parrot OS (`Linux parrot 7.0.9+parrot7-amd64`, Python 3.13.5):

```bash
python3 -m venv .venv
source .venv/bin/activate
```

No third-party Python dependencies are required for the current implementation.

## 8. Execution

Run against the default Lab A synthetic dataset (`data/raw/endpoint_events.jsonl`):

```bash
python src/analyse_events.py
```

Run against the Lab B `WS-FIN-04` synthetic dataset (`data/raw/ws_fin_04_events.jsonl`) with custom input and report output paths:

```bash
python src/analyse_events.py \
  --input data/raw/ws_fin_04_events.jsonl \
  --output-report reports/ws_fin_04_summary.json
```

## 9. Testing

Run the automated test suite from `~/cybersecurity-journey/day-24`:

```bash
python -m unittest discover -s tests -v
```

**Actual test progression recorded in my terminal screenshots:**
- Initial test run (2026-11-25): `Ran 5 tests in 0.002s` — `OK`
- Lab B test run (2026-11-26): `Ran 6 tests in 0.006s` — `OK`
- Latest test run after adding `tests/fixtures/out_of_order_events.jsonl` (2026-11-26): `Ran 7 tests in 0.005s` — `OK` (7 passed, 0 failed)

## 10. Example Results

Using the 7 synthetic records in `data/raw/endpoint_events.jsonl` (with reserved documentation IP addresses `192.0.2.10` and `198.51.100.20`):

```text
2026-11-25 20:14:17,055 [INFO] Analysis complete
2026-11-25 20:14:17,056 [INFO] Valid records: 7
2026-11-25 20:14:17,056 [INFO] Invalid records: 0
2026-11-25 20:14:17,056 [INFO] Report: /home/user/cybersecurity-journey/day-24/reports/endpoint_summary.json
{
  "generated_at": "2026-11-25T20:14:17.054145+00:00",
  "input_file": "endpoint_events.jsonl",
  "total_valid_records": 7,
  "total_invalid_records": 0,
  "event_id_counts": {
    "4624": 1,
    "4625": 2,
    "4688": 1,
    "1": 1,
    "3": 1,
    "1102": 1
  },
  "successful_logons": 1,
  "failed_logons": 2,
  "invalid_records": []
}
```

## 11. Security Considerations

- **No unauthorised endpoint access:** PowerShell log queries and Python JSONL analysis are read-only and run on my own lab environment.
- **No private logs in the public repository:** Real Windows event exports (such as local `security-events.csv` and `security-events.json` exports) stay on my Windows host and are excluded from GitHub.
- **Input validation is performed before analysis:** Records are validated for required fields, valid ISO-8601 timestamps, and integer `event_id` values before updating counts or timeline entries.
- **The tool is read-only:** Input files are read without executing payload strings or modifying system settings, services, or live processes.
- **Findings are not automatically classified as malicious:** Event IDs, filenames like `sample.exe`, IP addresses, or `Event ID 1102` are treated as observations requiring context rather than automatic proof of compromise.

## 12. Limitations

- Currently implemented in a single script (`src/analyse_events.py`) using a simplified synthetic JSONL schema rather than full native Windows Event XML or Elastic Common Schema (ECS).
- Does not perform `ProcessGuid` or `LogonId` cross-event correlation, file hashing, duplicate detection, or cryptographic hashing of the raw input file.
- Cannot prove whether an event did not occur when logs are missing, filtered, or cleared.
- Is a learning prototype, not a production SIEM, EDR agent, or enterprise incident response platform.

## 13. Future Improvements

- Structured Windows XML parsing (`ToXml()` / `EventData` fields) in Python.
- Stricter UTC timestamp normalisation and timezone enforcement.
- Stronger schema validation (including structured data models, channel checks, and type rules).
- `ProcessGuid` and `LogonId` correlation and timeline enrichment.
- Additional unit and integration tests (including CLI error paths, quarantine output checks, and edge-case timestamps).
- SIEM integration and explicit exit-code policies.

## 14. References

- [Microsoft Sysmon Documentation](https://learn.microsoft.com/en-us/sysinternals/downloads/sysmon)
- [Microsoft `Get-WinEvent` PowerShell Documentation](https://learn.microsoft.com/en-us/powershell/module/microsoft.powershell.diagnostics/get-winevent)
- [Microsoft Windows Auditing Documentation](https://learn.microsoft.com/en-us/windows/security/threat-protection/auditing/audit-policy-recommendations)