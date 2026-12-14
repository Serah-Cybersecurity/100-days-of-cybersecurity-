# Day 25 — Windows Security Investigation

## 1. Learning Objectives
- Understand endpoint investigation methodology.
- Interpret Windows Security and Sysmon events.
- Correlate records using identifiers.
- Construct an event timeline.
- Document defensible findings.

## 2. Investigation Environment

| Component | Details |
|---|---|
| Host OS | Windows (verified via Windows PowerShell on `NS-WKS-014` synthetic training host) |
| PowerShell version | Windows PowerShell (Administrator session on workstation) |
| Python version | Python 3 (verified running `src/build_day25_timeline.py`, `unittest`, and verification scripts) |
| Git version | Git (`main` branch on local repository) |
| Data source | Synthetic JSONL (`data/training/day25_endpoint_events.jsonl`, 9 records, UTF-8) |
| Repository | `windows-endpoint-monitoring-lab` / `100-days-of-cybersecurity` workspace |

## 3. Core Concepts

### Security event versus alert versus incident
In my own words, a **security event** is a recorded fact or log entry—such as a Windows Security `4624` logon or a Sysmon `3` network connection—showing that something happened on a system. An **alert** is a notification or trigger generated when monitoring rules or analytics flag activity for review, which might turn out to be normal work, noise, or something worth investigating. An **incident** is an event or set of events that actually harms or threatens confidentiality, integrity, or availability (or warrants formal incident response handling under frameworks like NIST SP 800-61 Rev. 3). Treating every alert or event as a confirmed incident right away leads to bad triage, while ignoring alerts without checking evidence risks missing real issues.

### Observation versus inference versus hypothesis
An **observation** is what the record directly shows without guessing—for example, seeing `event_id: 4625` with `source_ip: 192.0.2.44` and `logon_id: null` at `2026-11-26T09:02:00Z`. An **inference** is a logical step drawn from observations and correlation keys—such as seeing `Sysmon 1`, `Sysmon 3`, and `Sysmon 5` all carry `process_guid: {TRAINING-PROC-001}` for `C:\Windows\System32\notepad.exe` under `logon_id: 0x4A2`. A **hypothesis** is a tentative explanation we form to test against more evidence—not a proven conclusion—such as asking whether a session needs deeper review because of a failed logon followed by a new session and network connection.

### Event correlation
Event correlation means linking records across shared identifiers so we can see how activity fits together—and where it does **not** fit together. In Case `NS-2026-025`, I checked `host` (`NS-WKS-014`), `account` (`analyst01`), `logon_id` (`0x4A1` vs. `null` vs. `0x4A2`), `process_guid` (`{TRAINING-PROC-001}` across Sysmon `1`, `3`, and `5`), and `timestamp` (`09:00:00Z` to `09:15:00Z`). One of the biggest lessons for me is not forcing connections where no key supports them: `0x4A1` (`09:00:00Z` to `09:10:00Z`) and `0x4A2` (`09:03:00Z` onward) are separate logon sessions, and a `4625` failure at `09:02:00Z` followed by a `4624` success at `09:03:00Z` does not by itself prove the same actor or a causal link.

### Evidence limitations
Every log source and dataset has boundaries. Here, `day25_endpoint_events.jsonl` is a simplified synthetic training schema using fictional records and RFC 5737 documentation IP addresses (`192.0.2.44`, `203.0.113.20`), not full native Windows Event/Sysmon logs or real attribution data. Several contextual fields are missing or `null` (like failure status/sub-status codes, command lines, parent process names, network ports/protocols, and `process_guid` on `4688`), and we don't have broader historical baselines, outside-window logs, or full audit/Sysmon configuration context.

## 4. Technical Exercises

### Exercise 1 — Dataset validation
**Objective:**
Create the 9-record synthetic JSONL training file (`data\training\day25_endpoint_events.jsonl`) in UTF-8 without BOM, verify record count, validate that each line parses cleanly as JSON in PowerShell, and record initial observations before writing timeline code.

**Commands:**
```powershell
New-Item -ItemType Directory -Force -Path "data\training" | Out-Null
Test-Path "data\training\day25_endpoint_events.jsonl"
$file = "data\training\day25_endpoint_events.jsonl"
Get-Content $file
(Get-Content $file).Count
Get-Content $file | ForEach-Object { $_ | ConvertFrom-Json }
```

**Output:**
`Test-Path` returned `True`, `(Get-Content $file).Count` returned `9`, and piping each line through `ConvertFrom-Json` parsed all nine records (`09:00:00Z` through `09:15:00Z`) cleanly into PowerShell objects without syntax errors.

**Interpretation:**
Treating each JSONL line separately lets me validate record-by-record and pinpoint any broken line; `ConvertFrom-Json` turns JSON strings into structured objects I can sort and group; a malformed line would trigger a parse error; and validating first keeps bad syntax or missing assumptions from corrupting analysis. Grouping by `logon_id` and checking `{TRAINING-PROC-001}` early showed that `0x4A1` and `0x4A2` are distinct sessions and not all nine events form one continuous chain.

**Limitations:**
This manual check confirms JSON syntax and expected training fields on the nine synthetic lines, not full native Windows Event XML schemas, real attribution, or whether the underlying activity was authorized or malicious.

### Exercise 2 — Timeline generation
**Objective:**
Build `src\build_day25_timeline.py` using Python standard-library modules (`csv`, `json`, `datetime`, `timezone`, `pathlib.Path`) to validate records, normalize timestamps to UTC, quarantine malformed/invalid entries, sort valid records chronologically, and export `reports\day25\day25_timeline.csv` while preserving the source JSONL file.

**Implementation:**
I created `src` and `tests` with `src\__init__.py` and wrote `src\build_day25_timeline.py` with `REQUIRED_FIELDS` (`timestamp`, `host`, `source`, `event_id`, `observation`), `OUTPUT_FIELDS`, timezone-aware UTC timestamp parsing, explicit `bool` rejection before checking `int` on `event_id` (since `bool` subclasses `int` in Python), quarantine output (`reports/day25/day25_invalid_records.jsonl`), and chronological CSV export (`reports/day25/day25_timeline.csv`).

**Commands:**
```powershell
python src\build_day25_timeline.py
Get-Content "reports\day25\day25_timeline.csv"
(Get-Content "reports\day25\day25_timeline.csv").Count
Get-Content "reports\day25\day25_invalid_records.jsonl"
```

**Output:**
Printed `Valid records: 9 | Invalid/quarantined records: 0`. `reports\day25\day25_timeline.csv` contained `10` lines (1 header + 9 chronologically ordered events from `2026-11-26T09:00:00Z` to `2026-11-26T09:15:00Z`), and `reports\day25\day25_invalid_records.jsonl` was empty.

**Interpretation:**
UTC normalization prevents timezone-offset ordering bugs (for example, `2026-11-26T12:00:00+03:00` equals `09:00:00+00:00` UTC, ahead of `09:30:00Z`), allowing optional fields to stay absent/null avoids rejecting valid events that don't use every field, and quarantining bad records prevents silent data loss. The generated CSV is a derived artifact—the original JSONL remains the source input.

### Exercise 3 — Unit testing
**Objective:**
Build an automated `unittest` suite in `tests\test_day25_timeline.py` covering UTC parsing, timezone offset conversion, missing/naive timestamps, integer vs. boolean/string `event_id` checks, missing/empty hostnames, optional fields absent, and quarantining malformed JSONL lines.

**Tests performed:**
Ran `python -m unittest discover -s tests -v` testing `test_utc_timestamp`, `test_timezone_conversion`, `test_reject_timestamp_without_timezone`, `test_reject_missing_timestamp`, `test_reject_non_integer_event_id`, `test_reject_boolean_event_id`, `test_reject_missing_host`, `test_reject_empty_hostname`, `test_accepts_record_with_optional_fields_absent`, and `test_quarantines_malformed_jsonl_line`.

**Results:**
`Ran 10 tests in 0.022s` with status `OK` (all 10 tests passed).

**Limitations:**
Each test checks a specific expected behavior; passing unit tests do not prove the entire pipeline or every real-world Windows log edge case is completely bug-free, and this script is a training data processor rather than a full forensic evidence-management system.

## 5. Investigation Case NS-2026-025

### Scope
Fictional training investigation **`NS-2026-025`** (not a real incident) for **Northstar Systems** covering endpoint `NS-WKS-014` and account `analyst01` on `26 November 2026` within the `09:00–09:30 UTC` investigation window.

### Data sources
Normalized synthetic JSONL training records (`data/training/day25_endpoint_events.jsonl`) representing `Security` and `Sysmon` events, plus derived timeline (`reports/day25/day25_timeline.csv`) and evidence register (`reports/day25/evidence-register.csv`, `E-001`–`E-009`, verified line-by-line against the raw JSONL).

### Timeline
Chronological sequence in UTC from `reports/day25/day25_timeline.csv`:
- `2026-11-26T09:00:00Z` (`Security`, `4624`): Successful interactive logon (`analyst01`, `logon_id: 0x4A1`, `logon_type: 2`, `source_ip: null`).
- `2026-11-26T09:02:00Z` (`Security`, `4625`): Failed interactive logon (`analyst01`, `logon_id: null`, `logon_type: 2`, `source_ip: 192.0.2.44`).
- `2026-11-26T09:03:00Z` (`Security`, `4624`): Second successful interactive logon (`analyst01`, `logon_id: 0x4A2`, `logon_type: 2`, `source_ip: null`).
- `2026-11-26T09:04:00Z` (`Security`, `4688`): Process creation recorded for `C:\Windows\System32\notepad.exe` (`analyst01`, `logon_id: 0x4A2`, `process_guid: null`).
- `2026-11-26T09:04:01Z` (`Sysmon`, `1`): Process creation with parent process information for `C:\Windows\System32\notepad.exe` (`analyst01`, `logon_id: 0x4A2`, `process_guid: {TRAINING-PROC-001}`, `parent_process_guid: {TRAINING-PROC-000}`).
- `2026-11-26T09:06:00Z` (`Sysmon`, `3`): Network connection recorded for `C:\Windows\System32\notepad.exe` (`analyst01`, `logon_id: 0x4A2`, `process_guid: {TRAINING-PROC-001}`, `source_ip: 203.0.113.20`).
- `2026-11-26T09:10:00Z` (`Security`, `4634`): Logon session ended (`analyst01`, `logon_id: 0x4A1`).
- `2026-11-26T09:12:00Z` (`Security`, `4672`): Special privileges assigned to a new logon (`analyst01`, `logon_id: 0x4A2`).
- `2026-11-26T09:15:00Z` (`Sysmon`, `5`): Process termination recorded for `C:\Windows\System32\notepad.exe` (`analyst01`, `logon_id: 0x4A2`, `process_guid: {TRAINING-PROC-001}`).

### Authentication analysis
There are two `4624` successful logons (`09:00:00Z` and `09:03:00Z`) and one `4625` failed logon (`09:02:00Z`), all for `analyst01` and showing `logon_type: 2` (interactive logon) on the logon records. The two successful logons do **not** share the same logon ID: the first uses `0x4A1` (which later ends at `09:10:00Z` via `4634`) and the second uses `0x4A2` (which carries the `notepad.exe` events and `4672` at `09:12:00Z`). The failed logon (`4625`, `logon_id: null`, `source_ip: 192.0.2.44`) does not by itself establish compromise or prove a causal link to the `09:03:00Z` `4624`.

### Process analysis
Both Security `4688` (`09:04:00Z`) and Sysmon `1` (`09:04:01Z`) record process creation for `C:\Windows\System32\notepad.exe` on `NS-WKS-014` under `analyst01` and `logon_id: 0x4A2`. Sysmon `1` adds `process_guid` (`{TRAINING-PROC-001}`) and `parent_process_guid` (`{TRAINING-PROC-000}`), whereas `4688` has `null` for both GUID fields in this dataset. They align closely in time and session around `notepad.exe`, but the supplied fields alone do not establish exact OS process-instance identity across `4688` and `Sysmon 1`, identify what `{TRAINING-PROC-000}` actually represents, or prove whether the execution was authorized or malicious.

### Network event analysis
Sysmon `3` at `2026-11-26T09:06:00Z` associates `C:\Windows\System32\notepad.exe` (`process_guid: {TRAINING-PROC-001}`, `logon_id: 0x4A2`) with `source_ip: 203.0.113.20` (an RFC 5737 documentation IP address). `ProcessGuid` helps track a specific process instance across `Sysmon 1`, `3`, and `5` without relying solely on reusable numeric PIDs. A network connection is not automatically malicious; judging whether it was expected requires destination port/protocol/direction context, network/proxy/DNS telemetry, baseline behavior for `notepad.exe` and `analyst01`, and Sysmon Event `3` configuration context.

### Event correlation
- **Hostname (`NS-WKS-014`):** Present on all 9 records, placing them on the same endpoint in the synthetic dataset.
- **Account (`analyst01`):** Present on all 9 records across authentication and process/Sysmon telemetry, though account name alone does not prove who was at the keyboard.
- **Logon ID:** `0x4A1` links `4624` (`09:00:00Z`) and `4634` (`09:10:00Z`); `4625` (`09:02:00Z`) has `logon_id: null`; `0x4A2` links `4624` (`09:03:00Z`), `4688` (`09:04:00Z`), `Sysmon 1`/`3`/`5` (`09:04:01Z`–`09:15:00Z`), and `4672` (`09:12:00Z`).
- **ProcessGuid (`{TRAINING-PROC-001}`):** Links `Sysmon 1` (`09:04:01Z`), `Sysmon 3` (`09:06:00Z`), and `Sysmon 5` (`09:15:00Z`) for `notepad.exe` in Sysmon.
- **Timestamp:** Shows exact UTC ordering (`09:00:00Z` to `09:15:00Z`), not automatic causation across separate logon IDs (`0x4A1` vs. `0x4A2`) or from `4625` to `4624`.

### Alternative explanations
The activity could reflect normal or legitimate user/administrative work and testing during the window (for example, separate logon sessions for `analyst01`, a routine or expected test involving `notepad.exe` and a documentation/test address, and expected privilege assignment), or it could warrant scrutiny if any of those actions were outside `analyst01`'s normal pattern or unapproved. Because all data is synthetic and missing key context, neither compromise nor benign activity is proven by these nine records alone.

### Findings
**Inconclusive from supplied evidence – further investigation warranted.** The supplied evidence does **not** establish unauthorized access and does **not** prove a single unbroken malicious chain or that the `09:02:00Z` failed logon caused the `09:03:00Z` logon or the `notepad.exe` and network events.

### Limitations
- Simplified synthetic training dataset with fictional events, GUIDs, and RFC 5737 documentation IP addresses (`192.0.2.44`, `203.0.113.20`), not full native Windows Event/Sysmon logs or real attribution.
- Missing or `null` contextual fields (failure status/sub-status codes, command lines, parent process names, network ports/protocols, and `process_guid` on `4688`).
- Narrow event window (`09:00:00Z`–`09:15:00Z`) without user/host historical baselines or active Sysmon/audit configuration details.

### Recommended next steps
An authorized incident response team could collect and review full native Windows Security and Sysmon Operational logs (including failure codes, command lines, parent process details, hashes, and Sysmon configuration), authentication/identity and directory logs, historical baselines for `analyst01` and `NS-WKS-014`, and endpoint/EDR plus firewall/DNS/proxy telemetry around `2026-11-26 09:00–09:30 UTC`.

## 6. Lessons Learned
I now understand much more clearly how to separate raw observations from inferences and hypotheses, why `0x4A1` and `0x4A2` must be analyzed as separate logon sessions rather than merged automatically, why `ProcessGuid` helps track process lifecycles across Sysmon events while a network event is not automatically malicious, why Python's `bool` / `int` subclass behavior requires explicit checking, and why CSV outputs are derived artifacts that should never replace the original JSONL dataset or overwrite earlier Day 24 work.

## 7. Outstanding Knowledge Gaps
- Full native Windows Event Log XML fields and exact failure status/sub-status codes for Event ID `4625` and privilege lists for Event ID `4672`.
- Real-world Sysmon configuration tuning and rule filtering (including how Event ID `1`, `3`, and `5` behave under different configs).
- Broader SIEM hunting, historical baselining, and authorized live incident response collection workflows.

## 8. Evidence Index

| Evidence ID | Filename | What it demonstrates |
|---|---|---|
| `E-001` | `data/training/day25_endpoint_events.jsonl` | 9-line synthetic JSONL dataset (`NS-WKS-014`, `analyst01`, `Security` and `Sysmon` events) validated with `ConvertFrom-Json` |
| `E-002` | `src/build_day25_timeline.py` & `tests/test_day25_timeline.py` | Python timeline generator (UTC normalization, validation, quarantine, chronological CSV export) and 10 passing `unittest` cases |
| `E-003` | `reports/day25/day25_timeline.csv` & `reports/day25/day25_invalid_records.jsonl` | Chronologically sorted 9-event timeline CSV (`10` lines with header) and empty quarantine file (`0` invalid records) |
| `E-004` | `reports/day25/evidence-register.csv` | Structured evidence register (`E-001`–`E-009`) with observations, interpretations, confidence ratings, and limitations verified against raw JSONL |
| `E-005` | `day-25/reports/ns-2026-025-final-report.md` | 81-line final investigation report covering all 10 required independent challenge sections with an `Inconclusive` disposition |

## 9. References
- [NIST SP 800-61 Rev. 3 — Incident Response Recommendations and Considerations](https://csrc.nist.gov/pubs/sp/800/61/r3/final)
- [Microsoft Learn — Windows Security Auditing Reference (`4624`, `4625`, `4634`, `4672`, `4688`)](https://learn.microsoft.com/en-us/azure/sentinel/windows-security-event-id-reference)
- [Microsoft Learn — Understanding Sysmon Events (`Event ID 1`, `Event ID 3`, `Event ID 5`)](https://learn.microsoft.com/en-us/windows/security/operating-system-security/sysmon/sysmon-events)
- [RFC 5737 — IPv4 Address Blocks Reserved for Documentation](https://datatracker.ietf.org/doc/html/rfc5737)
- [JSON Lines (JSONL) Specification](https://jsonlines.org/)
- [Python Official Documentation — `datetime`, `csv`, `json`, `pathlib`, and `unittest`](https://docs.python.org/3/library/)
- [Git Official Documentation](https://git-scm.com/docs)