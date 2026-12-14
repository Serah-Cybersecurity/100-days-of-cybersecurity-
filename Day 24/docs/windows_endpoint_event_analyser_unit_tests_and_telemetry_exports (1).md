# Windows Endpoint Event Analyser, Unit Tests, and Telemetry Exports

## What I Built in Labs A, A2, and A3

In **Lab A**, **Lab A2**, and **Lab A3**, I built a small, testable **Python endpoint event analyser** in Parrot OS (`~/cybersecurity-journey/day-24`) to read synthetic JSONL endpoint events, validate essential fields, count event types and logon outcomes, write a summary JSON report, isolate invalid records into quarantine, test the logic with `unittest`, and practice exporting sample Windows Security events locally from PowerShell.

This is not an antivirus product or an EDR platform—it is a focused, testable log-analysis utility using Python's built-in standard library.

## 1. Creating and Validating the Synthetic Dataset (`data/raw/endpoint_events.jsonl`)

**JSONL (JSON Lines)** stores one JSON object per line rather than one large JSON document. Processing records line by line is practical in security operations because a tool can validate and handle one event at a time without loading an entire dataset into memory at once. Keep in mind that these seven records are fabricated training data with reserved documentation IP addresses (`192.0.2.10` and `198.51.100.20`), and real Windows/Sysmon schemas are much richer.

In Parrot OS, I created `data/raw/endpoint_events.jsonl` with seven lines (`4624` successful logon, two `4625` failed logons, `4688` process creation, Sysmon `1` process creation, Sysmon `3` network connection, and `1102` audit log cleared), then verified line count and JSON object parsing:

```
wc -l data/raw/endpoint_events.jsonl
python3 -c '
import json
with open("data/raw/endpoint_events.jsonl", encoding="utf-8") as f:
    for i, line in enumerate(f, 1):
        obj = json.loads(line)
        assert isinstance(obj, dict)
print("All 7 lines parsed as valid JSON objects.")
'

```

My terminal output confirmed `7 data/raw/endpoint_events.jsonl` and `All 7 lines parsed as valid JSON objects.`. To avoid corrupting this clean base file, I put malformed test cases into separate test inputs rather than editing `data/raw/endpoint_events.jsonl`.

## 2. Designing and Running `src/analyse_events.py`

In `src/analyse_events.py`, I separated event validation (`validate_event`), JSONL stream analysis (`analyse_events`), and file output/logging (`main`) using `pathlib.Path`, `json`, `collections.Counter`, `datetime`, and `logging`:

* **`validate_event` & `_is_valid_iso_timestamp`:** Checks that an event is a dictionary (`dict`), verifies required fields (`timestamp`, `host`, `channel`, `event_id`) exist and are non-empty, validates ISO-8601 timestamp strings (supporting trailing `Z`), and checks that `event_id` is an integer (`int`) and not a boolean (`bool`).

* **`analyse_events`:** Iterates line by line with line numbers, catches `json.JSONDecodeError` or non-object JSON lines as invalid records with a clear `reason` and line number, increments valid record and `event_id` counters, and tracks `successful_logons` (`4624`) and `failed_logons` (`4625`).

* **`main`:** Verifies `INPUT_FILE` exists, creates `reports/` and `data/quarantine/` if needed, writes `reports/endpoint_summary.json`, and writes quarantined invalid records to `data/quarantine/invalid_events.jsonl`.

Running `python src/analyse_events.py` on my seven synthetic records produced:

* `Valid records: 7`

* `Invalid records: 0`

* `event_id_counts`: `"4624": 1`, `"4625": 2`, `"4688": 1`, `"1": 1`, `"3": 1`, `"1102": 1`

* `successful_logons: 1` and `failed_logons: 2`

Inspecting `cat reports/endpoint_summary.json` and `cat data/quarantine/invalid_events.jsonl` matched those expected counts.

## 3. Honest Limitations of This First Implementation

A script running cleanly does not make it a production-ready security tool. Right now, my implementation does **not**:

* Validate that `host` is a string or restrict `channel` to an approved allow-list.

* Compute or store a cryptographic hash of the raw input file or detect duplicate records.

* Use a bounded-memory reporting design for massive log files.

* Normalize timestamps into a single consistent UTC representation or validate source-specific event schemas.

* Correlate `ProcessGuid` or `LogonId` across events, distinguish missing telemetry from "no activity occurred," or build an analyst-ready investigation timeline.

* Avoid embedding full raw invalid records inside the summary report (acceptable for this synthetic lab, though sensitive fields require careful handling in production).

## 4. Automated Unit Tests (`tests/test_analyse_events.py`)

To verify my validation and quarantine logic automatically without altering tests just to pass, I created `tests/test_analyse_events.py` using `unittest` and ran:

```
python -m unittest discover -s tests -v

```

My terminal run executed all five tests (`test_analyse_events_quarantines_malformed_lines`, `test_invalid_event_id_type`, `test_invalid_timestamp`, `test_missing_host`, and `test_valid_event`) in `0.002s` with status `OK`.

## 5. Exporting Genuine Windows Telemetry Locally (Lab A3)

On my authorized Windows host in Administrator PowerShell, I queried up to 30 Security events (`4624, 4625, 4688`) with `Get-WinEvent -FilterHashtable`, inspected `TimeCreated, Id, RecordId, ProviderName`, and exported both a CSV and a structured JSON archive (preserving UTC `TimeCreated` and `EventXml` via `$_.ToXml()`) into `$env:USERPROFILE\Documents\Day24-Exports` (`security-events.csv` and `security-events.json`).

Saving `EventXml` inside JSON is useful for a learning archive, not a full field-level normalization pipeline. **Most importantly, `security-events.csv` and `security-events.json` stay strictly local on my Windows machine and will never be pushed to GitHub**, because real logs can contain machine names, usernames, SIDs, IP addresses, or other sensitive information.

## 6. How This Applies in the Job Market (Big Tech & Global Roles)

SOC, detection engineering, and incident response teams value engineers who write small, testable tools, isolate malformed records cleanly instead of crashing or silently dropping them, state tool limitations candidly, and keep sensitive host telemetry out of public code repositories.

## 7. What I Must Document and Remember

### What to Document in My Notes / Repository

* My `data/raw/endpoint_events.jsonl` dataset, `src/analyse_events.py` design, and the expected vs. actual counts from `reports/endpoint_summary.json`.

* My documented list of limitations (missing schema checks, no file hash/deduplication, no `ProcessGuid`/`LogonId` correlation, no timeline builder, and raw invalid record handling).

* My `tests/test_analyse_events.py` test suite and `python -m unittest discover -s tests -v` results.

* Notes on any local PowerShell exports (`security-events.csv` / `security-events.json`)—explicitly confirming they stay local and never enter GitHub.

### What I Must Remember

* **JSONL is one JSON value per line**—great for streaming and line-by-line validation.

* **A working script is not automatically a production-grade security tool**—document its gaps honestly.

* **Never push real Windows exports or sensitive host/user data to public GitHub.**

## Reference Resources

* [JSON Lines Official Specification](https://jsonlines.org/)

* [Python Official Documentation — `unittest` Framework](https://docs.python.org/3/library/unittest.html)

* [Microsoft Learn — `Get-WinEvent` PowerShell Documentation](https://learn.microsoft.com/en-us/powershell/module/microsoft.powershell.diagnostics/get-winevent)