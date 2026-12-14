# Lab B Endpoint Investigation, Analyser Upgrade, and Triage Report

## How I Approached Lab B on `WS-FIN-04`

For **Lab B**, I worked through the independent endpoint investigation challenge for the fictional workstation **`WS-FIN-04`** inside my Parrot OS virtual environment (`~/cybersecurity-journey/day-24` inside `~/cybersecurity-journey`). Instead of treating a string of seemingly alarming Windows Security and Sysmon event IDs as automatic proof of an intrusion, I focused on building a reproducible analysis workflow, sorting events chronologically, separating observed facts from unproven hypotheses, identifying missing evidence, and making a proportionate escalation call.

All records used in this lab are fabricated training data with documentation/example IP addresses (`203.0.113.45` in `TEST-NET-3` and `198.51.100.70` in `TEST-NET-2`), and all timestamps are UTC.

## 1. Creating and Validating `data/raw/ws_fin_04_events.jsonl`

With my virtual environment active (`(.venv)`), I created `data/raw/ws_fin_04_events.jsonl` containing the six synthetic events for `WS-FIN-04` (`09:01:00Z` through `09:10:00Z`), then verified the line count and parsed every line with `json.loads()`:

```
cat << 'EOF' > data/raw/ws_fin_04_events.jsonl
{"timestamp":"2026-11-25T09:01:00Z","host":"WS-FIN-04","channel":"Security","event_id":4625,"username":"user_a","source_ip":"203.0.113.45","message":"Failed logon"}
{"timestamp":"2026-11-25T09:02:00Z","host":"WS-FIN-04","channel":"Security","event_id":4625,"username":"user_a","source_ip":"203.0.113.45","message":"Failed logon"}
{"timestamp":"2026-11-25T09:03:00Z","host":"WS-FIN-04","channel":"Security","event_id":4624,"username":"user_a","source_ip":"203.0.113.45","message":"Successful logon"}
{"timestamp":"2026-11-25T09:04:00Z","host":"WS-FIN-04","channel":"Sysmon","event_id":1,"username":"user_a","process_name":"sample.exe","parent_process":"explorer.exe","message":"Sysmon process creation"}
{"timestamp":"2026-11-25T09:05:00Z","host":"WS-FIN-04","channel":"Sysmon","event_id":3,"username":"user_a","process_name":"sample.exe","destination_ip":"198.51.100.70","message":"Synthetic network connection"}
{"timestamp":"2026-11-25T09:10:00Z","host":"WS-FIN-04","channel":"Security","event_id":1102,"username":"user_a","message":"Audit log cleared"}
EOF
wc -l data/raw/ws_fin_04_events.jsonl
python -c '
import json
with open("data/raw/ws_fin_04_events.jsonl", encoding="utf-8") as f:
    for i, line in enumerate(f, 1):
        obj = json.loads(line)
        assert isinstance(obj, dict)
print("All 6 WS-FIN-04 lines parsed cleanly.")
'


```

My terminal output confirmed `6 data/raw/ws_fin_04_events.jsonl` and `All 6 WS-FIN-04 lines parsed cleanly.`.

## 2. Upgrading `src/analyse_events.py` and Running It on `WS-FIN-04`

To support multiple datasets cleanly without overwriting Lab A outputs, I upgraded `src/analyse_events.py` with `argparse` (`--input` and `--output-report`), event ID groupings (`LOGON_EVENT_IDS = {4624, 4625}`, `PROCESS_NETWORK_EVENT_IDS = {1, 3, 4688}`, `AUDIT_CLEARED_EVENT_ID = 1102`), timezone-aware UTC timestamp parsing (`parse_iso_timestamp`), and chronological sorting for the `timeline` list in the output JSON.

Running:

```
python src/analyse_events.py \
  --input data/raw/ws_fin_04_events.jsonl \
  --output-report reports/ws_fin_04_summary.json
cat reports/ws_fin_04_summary.json


```

produced `Valid records: 6`, `Invalid records: 0`, `event_id_counts` (`"4625": 2`, `"4624": 1`, `"1": 1`, `"3": 1`, `"1102": 1`), `successful_logons: 1`, `failed_logons: 2`, and a timestamp-ordered `timeline` array starting with the `09:01:00Z` and `09:02:00Z` `4625` records.

## 3. Expanding Unit Tests and Writing `reports/ws_fin_04_investigation.md`

I expanded `tests/test_analyse_events.py` (`TestEventValidationAndAnalysis`) to cover validation checks, quarantine behavior for malformed/incomplete lines, and chronological sorting/event groupings, then ran:

```
python -m unittest discover -s tests -v


```

All **6 tests** passed (`Ran 6 tests in 0.006s - OK`).

Next, I drafted `reports/ws_fin_04_investigation.md` covering:

* **Summary counts & chronological timeline (UTC):** Six valid records from `09:01:00Z` to `09:10:00Z` ordered strictly by timestamp.

* **Observed facts vs. investigative hypotheses:** Explicitly separating what appears in the six records (two `4625` events and one `4624` event for `user_a` from `203.0.113.45`, Sysmon `1` for `sample.exe` with parent `explorer.exe`, Sysmon `3` for `sample.exe` to `198.51.100.70`, and `Security` `1102` under `user_a` at `09:10:00Z`) from unproven hypotheses—without claiming causation between the failures and the successful logon, calling `sample.exe` or `198.51.100.70` malicious on their own, or assuming `1102` was meant to cover tracks.

* **Missing evidence & proportionate escalation:** Noting missing details (logon types, failure status codes, full executable paths/command lines, file hashes, `ProcessGuid`/`LogonId`, destination port/protocol/DNS context, user/host role and maintenance tickets) and recommending proportionate SOC/IR triage with calibrated confidence rather than inventing fields or over-claiming malice.

## 4. Reproducible `README.md` and Git Push to `origin/main`

I wrote `README.md` inside `~/cybersecurity-journey/day-24` so any reviewer can create `.venv`, run `src/analyse_events.py` on both the Lab A and Lab B (`WS-FIN-04`) datasets, and run `python -m unittest discover -s tests -v`.

While updating `~/cybersecurity-journey`, I first resolved an unstaged-edit rebase message (`git add .` before committing), committed my changes (`Complete Day 24 Lab B WS-FIN-04 analyzer, tests, report, and README`), and pushed cleanly to `origin/main` (`7251632..dcd7a5d main -> main`).

## 5. How This Applies in the Job Market (Big Tech & Global Roles)

In SOC, incident response, and detection engineering interviews and day-to-day triage, disciplined restraint is critical: stating exact observations, labeling hypotheses clearly, calling out missing telemetry without fabricating it, backing changes with passing unit tests, and keeping execution steps reproducible in `README.md` show you can be trusted with real investigations.

## 6. What I Must Document and Remember

### What to Document in My Notes / Repository

* My `WS-FIN-04` synthetic JSONL input file and my investigation report (`reports/ws_fin_04_investigation.md`—chronological timeline, event counts, logon sequence, process/network telemetry, `1102` highlight, facts vs. hypotheses, missing evidence, and proportionate escalation + confidence statement).

* How I upgraded my Python analyzer (`src/analyse_events.py`) and unit tests (`tests/test_analyse_events.py`) to support chronological sorting and investigation summaries.

* Clear `README.md` instructions so any reviewer can reproduce my analyzer output and tests cleanly.

### What I Must Remember

* **Never turn suspicious Event IDs, filenames, IPs, or `1102` into automatic proof of malice.**

* **Never invent missing log fields** (`CommandLine`, hashes, `ProcessGuid`, logon type, ports, or intent).

* **Calibrate my escalation and confidence** to the actual evidence and explicitly state what I still need to verify.

## Reference Resources

* [SANS — Windows Event Log Analysis & Incident Response Resources](https://www.sans.org/white-papers/)

* [Microsoft Learn — Windows Security Auditing Reference (`4624`, `4625`, `1102`)](https://learn.microsoft.com/en-us/windows/security/threat-protection/auditing/audit-logon)

* [Microsoft Learn — Understanding Sysmon Events (`Event ID 1`, `Event ID 3`)](https://learn.microsoft.com/en-us/windows/security/operating-system-security/sysmon/sysmon-events)

* [RFC 5737 — IPv4 Address Blocks Reserved for Documentation](https://www.rfc-editor.org/rfc/rfc5737)