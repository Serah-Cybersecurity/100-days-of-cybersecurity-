# Case NS-2026-025: Dataset Validation, Timeline Ordering, and Correlation Notes

## Why I Am Validating and Grouping Records Before Drawing Conclusions

For **Day 25** (`NS-2026-025` — fictional training case on host `NS-WKS-014`, account `analyst01`, window `09:00–09:30 UTC` on `26 November 2026`), I didn't want to treat the nine synthetic JSONL events in `data\training\day25_endpoint_events.jsonl` as one single, unbroken attack chain right out of the gate. In real triage, jumping straight from "unusual sequence" to "one continuous incident" is a fast way to miss session boundaries or overstate what the telemetry proves.

So in PowerShell from `C:\Users\Admin\OneDrive\Documentos\PORTFOLIO\100-days-of-cybersecurity`, I validated the dataset, ordered the events by `timestamp`, filtered on `process_guid`, and grouped the records by `logon_id` while recording my notes in `day-25\docs\ns-2026-025-initial-validation.md`.

## 1. Manual JSONL Validation and Why It Comes First

Before analyzing patterns, I checked line count (`9`) and parsed every line individually through `ConvertFrom-Json` so I could inspect fields cleanly in a table:

* **Why each line is treated separately:** JSONL stores one standalone JSON object per line rather than one giant JSON array. Checking line by line lets me verify each record independently and spot the exact line if something is broken.
* **What `ConvertFrom-Json` does:** It converts a JSON string on a line into a PowerShell object (`PSCustomObject`) whose properties (like `.timestamp`, `.event_id`, `.logon_id`, `.process_name`, and `.process_guid`) I can sort, filter, and display.
* **What happens if one line has malformed JSON:** `ConvertFrom-Json` throws a JSON parsing error on that line—showing that the record is malformed and shouldn't be trusted blindly alongside valid records.
* **Why validation happens before analysis:** Validating syntax, count, and field presence first keeps bad or incomplete data from quietly distorting counts, timelines, or correlation logic later.

## 2. Chronological Ordering and Boundary Notes

Sorting `$events` by `timestamp` puts all nine records in chronological order across `Security` and `Sysmon`:

| Timestamp (UTC) | Event ID | Source | Logon ID | Source IP | Process GUID | Summary / Role |
| :--- | :---: | :--- | :--- | :--- | :--- | :--- |
| `2026-11-26T09:00:00Z` | `4624` | `Security` | `0x4A1` | *(null)* | *(null)* | Successful interactive logon (`logon_type: 2`) |
| `2026-11-26T09:02:00Z` | `4625` | `Security` | *(null)* | `192.0.2.44` | *(null)* | Failed interactive logon (`logon_type: 2`) |
| `2026-11-26T09:03:00Z` | `4624` | `Security` | `0x4A2` | *(null)* | *(null)* | Second successful interactive logon (`logon_type: 2`) |
| `2026-11-26T09:04:00Z` | `4688` | `Security` | `0x4A2` | *(null)* | *(null)* | Process creation recorded (`C:\Windows\System32\notepad.exe`) |
| `2026-11-26T09:04:01Z` | `1` | `Sysmon` | `0x4A2` | *(null)* | `{TRAINING-PROC-001}` | Process creation with parent process info (`{TRAINING-PROC-000}`) |
| `2026-11-26T09:06:00Z` | `3` | `Sysmon` | `0x4A2` | `203.0.113.20` | `{TRAINING-PROC-001}` | Network connection recorded for the process |
| `2026-11-26T09:10:00Z` | `4634` | `Security` | `0x4A1` | *(null)* | *(null)* | Logon session ended |
| `2026-11-26T09:12:00Z` | `4672` | `Security` | `0x4A2` | *(null)* | *(null)* | Special privileges assigned to a new logon |
| `2026-11-26T09:15:00Z` | `5` | `Sysmon` | `0x4A2` | *(null)* | `{TRAINING-PROC-001}` | Process termination recorded |

Even at a glance, a few boundaries stand out:
* **Two distinct logon IDs (`0x4A1` vs. `0x4A2`):** `0x4A1` starts at `09:00:00Z` (`4624`) and ends at `09:10:00Z` (`4634`). Meanwhile, `0x4A2` starts at `09:03:00Z` (`4624`) after a `4625` failed logon at `09:02:00Z` (`logon_id: null`, `source_ip: 192.0.2.44`).
* **Field presence on `4688`:** The `4688` record at `09:04:00Z` shows `C:\Windows\System32\notepad.exe` under `0x4A2`, with `process_guid: null` in this simplified dataset.
* **Event ordering:** Event `4672` (`09:12:00Z`) appears in the log stream after `4688` and Sysmon `1`/`3`, and `4634` (`09:10:00Z`) closes `0x4A1` mid-window—a reminder not to treat all nine records as one continuous chain without checking session IDs and missing fields.

## 3. Process GUID Correlation (`{TRAINING-PROC-001}`) and Logon ID Grouping

Filtering `$events` where `$_.process_guid -eq "{TRAINING-PROC-001}"` and sorting by `timestamp` isolates the three Sysmon records tied to that process instance for `C:\Windows\System32\notepad.exe` under `logon_id` `0x4A2`:
1. `2026-11-26T09:04:01Z` — `Sysmon` Event `1` (process creation, `parent_process_guid`: `{TRAINING-PROC-000}`)
2. `2026-11-26T09:06:00Z` — `Sysmon` Event `3` (network connection, `source_ip`: `203.0.113.20`)
3. `2026-11-26T09:15:00Z` — `Sysmon` Event `5` (process termination)

Grouping all nine records by `logon_id` with `Group-Object logon_id` makes the session split even clearer:
* **`Logon ID: 0x4A1` (Count: 2):** `4624` (`09:00:00Z`) and `4634` (`09:10:00Z`).
* **`Logon ID: null` (Count: 1):** `4625` (`09:02:00Z`, `source_ip: 192.0.2.44`).
* **`Logon ID: 0x4A2` (Count: 6):** `4624` (`09:03:00Z`), `4688` (`09:04:00Z`), Sysmon `1` (`09:04:01Z`), Sysmon `3` (`09:06:00Z`), `4672` (`09:12:00Z`), and Sysmon `5` (`09:15:00Z`).

## 4. What I Must Remember for This Casefile

* **Separate `0x4A1` and `0x4A2` before drawing conclusions**—do not assume all nine records represent one continuous incident.
* **Check exact field presence** (such as `process_guid: null` on the `4688` record or `logon_id: null` on the `4625` record) before inferring links.
* **Keep raw/synthetic data cleanly separated** and verify file paths and `git status` before staging any changes.

## Reference Resources

* [JSON Lines (JSONL) Specification](https://jsonlines.org/)
* [Microsoft Learn — `ConvertFrom-Json` PowerShell Reference](https://learn.microsoft.com/en-us/powershell/module/microsoft.powershell.utility/convertfrom-json)
* [Microsoft Learn — `Group-Object` PowerShell Reference](https://learn.microsoft.com/en-us/powershell/module/microsoft.powershell.utility/group-object)
* [Microsoft Learn — Windows Security Auditing Reference (`4624`, `4625`, `4634`, `4672`, `4688`)](https://learn.microsoft.com/en-us/windows/security/threat-protection/auditing/audit-logon)
* [Microsoft Sysinternals — Sysmon Documentation](https://learn.microsoft.com/en-us/sysinternals/downloads/sysmon)