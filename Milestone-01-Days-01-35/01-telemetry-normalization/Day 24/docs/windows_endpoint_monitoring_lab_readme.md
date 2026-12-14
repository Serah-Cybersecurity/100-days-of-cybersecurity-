# Windows Endpoint Monitoring Lab

## 1. Project Overview

This is a defensive cybersecurity learning project focused on Windows endpoint event analysis using synthetic telemetry and a standard-library Python script on Parrot OS, paired with hands-on Windows PowerShell, Windows Event Log, and Sysmon inspection.

The project demonstrates line-by-line JSONL event parsing, required-field and timestamp/type validation, event ID counting, logon event summarisation (`4624` and `4625`), chronological timeline sorting, invalid-record quarantine, automated `unittest` testing, and structured SOC investigation reporting.

## 2. Objectives

- Understand Windows endpoint telemetry concepts across Windows Security logs, Sysmon operational telemetry, and endpoint detection context.
- Examine Windows Security and Sysmon event concepts (including `4624`, `4625`, `4634`, `4672`, `4688`, `1102`, and Sysmon events `1`, `3`, and related process/network/audit telemetry).
- Process JSONL event records reliably using streaming line-by-line reads.
- Validate required fields, timestamp formats, and expected value types before processing records.
- Summarise selected event types and logon outcomes (`successful_logons` and `failed_logons`).
- Generate a machine-readable JSON summary report and retain invalid records separately in quarantine.
- Document investigative limitations honestly and separate observed facts from hypotheses and unknowns.

## 3. Scope

This is a **local educational prototype** built for learning and portfolio demonstration using synthetic telemetry.

It **does not** provide endpoint protection, antivirus functionality, enterprise EDR, automated incident response, or production SIEM capabilities. Real Windows event exports stay strictly local on my Windows machine and are never pushed to GitHub.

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

- Windows PowerShell (Windows PowerShell 5.1 with `Get-WinEvent -FilterHashtable` and XML inspection)
- Windows Event Log (`Security` channel auditing)
- Sysmon (optional endpoint telemetry channel: `Microsoft-Windows-Sysmon/Operational`, v15.22 / `Sysmon64`)
- Python 3 (Python 3.13.5 standard library: `argparse`, `collections.Counter`, `datetime`, `json`, `logging`, `pathlib`, `tempfile`, `typing`, `unittest`)
- JSON / JSONL (one JSON object per line for streaming and line-by-line validation)
- Git / GitHub (`git` 2.47.3, `.venv/` and real log exclusions via `.gitignore`)
- `unittest` (Python standard-library automated unit testing framework)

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
│   ├── architecture.md
│   ├── data_dictionary.md
│   ├── investigation_report.md
│   ├── testing.md
│   └── limitations.md
│
└── screenshots/
```

## 7. Installation

From `~/cybersecurity-journey/day-24` on Parrot OS (`Linux parrot 7.0.9+parrot7-amd64`, Python 3.13.5):

```bash
python3 -m venv .venv
source .venv/bin/activate
```

No third-party Python dependencies are required for the initial implementation.

## 8. Execution

Run against the default synthetic dataset (`data/raw/endpoint_events.jsonl`):

```bash
python src/analyse_events.py
```

Run against the `WS-FIN-04` synthetic dataset with custom input and report output paths:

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

**Actual test results (recorded 2026-11-26):** `Ran 7 tests in 0.005s` — `OK` (7 passed, 0 failed).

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

- **No unauthorised endpoint access:** Telemetry inspection and exports are performed strictly on authorized lab/local systems in read-only mode.
- **No private logs in the public repository:** Real Windows Security/Sysmon exports (such as local `security-events.csv` and `security-events.json` exports) stay strictly on the local Windows host and are excluded from GitHub.
- **Input validation is performed before analysis:** Incoming JSONL lines and objects are checked before incrementing event counts or building timelines.
- **The tool is read-only:** Input files are read without executing record payloads or altering endpoint configuration, firewall rules, or running processes.
- **Findings are not automatically classified as malicious:** Event IDs, filenames, IP addresses, or audit-log clearing events are treated as investigative observations requiring context rather than automatic proof of compromise.

## 12. Limitations

- Uses a simplified synthetic JSONL schema rather than full native Windows Event XML or Elastic Common Schema (ECS).
- Does not yet perform `ProcessGuid` or `LogonId` cross-event correlation, file hash verification, or deduplication/hashing of raw input files.
- Does not distinguish missing telemetry or disabled audit policies from non-occurrence of activity.
- Does not replace a production SIEM, EDR agent, or formal incident response platform.

## 13. Future Improvements

- Structured Windows XML parsing (`ToXml()` / `EventData` extraction) directly in Python.
- Stricter UTC timestamp normalisation and timezone enforcement across all inputs.
- Stronger schema validation (including allow-listed channels, typed fields, and structured `@dataclass` internal models).
- `ProcessGuid` and `LogonId` correlation and timeline enrichment.
- Additional unit and integration tests (including CLI error paths and edge-case fixtures).
- SIEM / log-pipeline integration and explicit exit-code policies.

## 14. References

- [Microsoft Sysmon Documentation](https://learn.microsoft.com/en-us/sysinternals/downloads/sysmon)
- [Microsoft `Get-WinEvent` PowerShell Documentation](https://learn.microsoft.com/en-us/powershell/module/microsoft.powershell.diagnostics/get-winevent)
- [Microsoft Windows Auditing Documentation](https://learn.microsoft.com/en-us/windows/security/threat-protection/auditing/audit-policy-recommendations)