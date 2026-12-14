# Case NS-2026-025 — Dataset Creation, Manual Validation, and Initial Investigation Notes

## Why I Validated and Grouped the Dataset Before Drawing Conclusions

Moving into **Section 5** of Day 25, my goal is to investigate a fictional endpoint casefile (**`NS-2026-025`**) for **Northstar Systems** without guessing whether the activity is malicious or forcing every event into one dramatic narrative. Before writing any Python analysis script, I created the synthetic JSONL dataset (`data\training\day25_endpoint_events.jsonl`), verified line-by-line JSON validity in PowerShell, and checked how the records group by `logon_id` and `process_guid`.

---

## 1. Case Metadata & Scope (`5.1` & `5.2`)

| Attribute | Value |
| :--- | :--- |
| **Investigation Case** | `NS-2026-025` (Fictional training case — not a real incident) |
| **Organisation** | Northstar Systems (fictional) |
| **Host** | `NS-WKS-014` |
| **Account** | `analyst01` |
| **Investigation Window** | `09:00–09:30 UTC` |
| **Date** | `26 November 2026` |
| **Data Sources** | `Security` log and `Sysmon` |
| **Dataset File** | `data\training\day25_endpoint_events.jsonl` (UTF-8, 9 lines) |
| **Schema Note** | Simplified JSONL training schema—not the full native Windows Event Log or Sysmon XML schema |
| **IP Range Note** | Documentation IP addresses (`192.0.2.44`, `203.0.113.20` per RFC 5737)—not real attribution data |

### Schema Fields Present in `day25_endpoint_events.jsonl`

- `timestamp`: Event time recorded in UTC (`ISO 8601` `Z` format).
- `host`: Endpoint generating the record (`NS-WKS-014`).
- `source`: Log source (`Security` or `Sysmon`).
- `event_id`: Windows Security or Sysmon event identifier.
- `account`: Normalised account name (`analyst01`).
- `logon_id`: Logon-session identifier where relevant (`0x4A1`, `0x4A2`, or `null`).
- `logon_type`: Logon type where relevant (`2` for interactive logons, or `null`).
- `source_ip`: Source network address where available (`192.0.2.44`, `203.0.113.20`, or `null`).
- `process_name`: Associated executable path where available (`C:\Windows\System32\notepad.exe` or `null`).
- `process_guid`: Sysmon process identifier where available (`{TRAINING-PROC-001}` or `null`).
- `parent_process_guid`: Sysmon parent process identifier where available (`{TRAINING-PROC-000}` or `null`).
- `observation`: Human-readable summary of the synthetic event.

---

## 2. Manual Dataset Creation & Validation Results (`5.3` & `5.4`)

After writing the 9 UTF-8 JSONL records to `data\training\day25_endpoint_events.jsonl` (`Test-Path` returned `True`), I ran manual inspection and validation checks in Windows PowerShell:

```powershell
$file = "data\training\day25_endpoint_events.jsonl"
Get-Content $file
(Get-Content $file).Count
Get-Content $file | ForEach-Object { $_ | ConvertFrom-Json }
```

### Verification Results
- **Line / Record Count:** `(Get-Content $file).Count` returned **`9`**.
- **JSON Syntax Check:** All 9 lines parsed cleanly through `ConvertFrom-Json` into structured PowerShell objects without errors.
- **Chronological Ordering Check:** Sorting by `timestamp` confirmed all 9 records fall between `2026-11-26T09:00:00Z` and `2026-11-26T09:15:00Z` inside the `09:00–09:30 UTC` investigation window.

### Answers to the Four Manual Validation Questions

1. **Why each line is treated separately:**
   In JSON Lines (`.jsonl`), every line is a self-contained JSON object rather than one single outer JSON array. Treating each line separately lets me validate record by record, isolate any malformed line by its exact line number, and stream or process logs cleanly without one broken line corrupting the entire file.
2. **What `ConvertFrom-Json` does:**
   `ConvertFrom-Json` parses a JSON-formatted string into a PowerShell object (`PSCustomObject`) with accessible properties (such as `.timestamp`, `.event_id`, `.logon_id`, `.process_name`, and `.process_guid`), allowing structured filtering, sorting, and grouping instead of fragile text scraping.
3. **What happens if one line contains malformed JSON:**
   `ConvertFrom-Json` throws a parse error on that specific line because the string is not valid JSON syntax, alerting me that the record is corrupted or incomplete and cannot be trusted as structured input until inspected or quarantined.
4. **Why validation should happen before analysis:**
   Running sorting, counting, correlation, or reporting on unvalidated records can silently drop events, produce misleading counts, or crash mid-investigation. Validating syntax and schema integrity first establishes a known-good baseline before drawing analytical conclusions.

---

## 3. Initial Observations on Logon Sessions (`0x4A1` vs. `0x4A2`) and Process Telemetry (`{TRAINING-PROC-001}`)

Grouping the parsed records by `logon_id` (`Group-Object logon_id`) and filtering by `process_guid` (`Where-Object { $_.process_guid -eq "{TRAINING-PROC-001}" }`) highlighted why I must **not** treat all 9 records as one single continuous chain:

### A. Two Distinct Logon Sessions (`0x4A1` vs. `0x4A2`) plus Unauthenticated Failure (`null`)
- **Logon ID `0x4A1` (`2` events):**
  - `2026-11-26T09:00:00Z` — `Security` Event `4624` (`logon_type: 2`, `source_ip: null`): Successful interactive logon for `analyst01`.
  - `2026-11-26T09:10:00Z` — `Security` Event `4634`: Logon session `0x4A1` ended.
- **Logon ID `null` (`1` event):**
  - `2026-11-26T09:02:00Z` — `Security` Event `4625` (`logon_type: 2`, `source_ip: 192.0.2.44`): Failed interactive logon for `analyst01`. Because authentication failed, no active logon session ID was established (`logon_id: null`).
- **Logon ID `0x4A2` (`6` events):**
  - `2026-11-26T09:03:00Z` — `Security` Event `4624` (`logon_type: 2`, `source_ip: null`): Second successful interactive logon for `analyst01`.
  - `2026-11-26T09:04:00Z` — `Security` Event `4688` (`process_guid: null`): Process creation recorded for `C:\Windows\System32\notepad.exe`.
  - `2026-11-26T09:04:01Z` — `Sysmon` Event `1` (`process_guid: {TRAINING-PROC-001}`, `parent_process_guid: {TRAINING-PROC-000}`): Process creation recorded for `C:\Windows\System32\notepad.exe`.
  - `2026-11-26T09:06:00Z` — `Sysmon` Event `3` (`process_guid: {TRAINING-PROC-001}`, `source_ip: 203.0.113.20`): Network connection recorded for `C:\Windows\System32\notepad.exe`.
  - `2026-11-26T09:12:00Z` — `Security` Event `4672`: Special privileges assigned to logon `0x4A2`.
  - `2026-11-26T09:15:00Z` — `Sysmon` Event `5` (`process_guid: {TRAINING-PROC-001}`): Process termination recorded for `C:\Windows\System32\notepad.exe`.

### B. Process Correlation & Field Boundaries (`{TRAINING-PROC-001}`)
- Filtering on `process_guid -eq "{TRAINING-PROC-001}"` connects the three Sysmon lifecycle records for `C:\Windows\System32\notepad.exe` under session `0x4A2`: creation (`Sysmon 1` at `09:04:01Z`), network connection (`Sysmon 3` at `09:06:00Z`), and termination (`Sysmon 5` at `09:15:00Z`).
- Security Event `4688` (`09:04:00Z`) shares the same `host` (`NS-WKS-014`), `account` (`analyst01`), `logon_id` (`0x4A2`), and `process_name` (`C:\Windows\System32\notepad.exe`) one second earlier, while `process_guid` is `null` on `4688` because `ProcessGuid` is a Sysmon identifier rather than a native Security `4688` field.
- Note also that Event `4672` (`09:12:00Z`) carries `logon_id: 0x4A2` after `4688` and `Sysmon 1`/`3`, and `4634` (`09:10:00Z`) closes `0x4A1` mid-window—reinforcing why session boundaries and missing fields (such as failure status codes, destination ports, command lines, and hashes) must be documented carefully rather than assumed away.

---

## 4. What I Must Remember

- **My job is to investigate, not to guess the answer**—do not assume the activity is malicious or that all 9 events form one continuous incident.
- **This is a simplified training schema** with synthetic records and RFC 5737 documentation IPs (`192.0.2.44`, `203.0.113.20`), not full native Windows logs or real attribution.
- **Always validate records before analysis.**

## Reference Resources

- [JSON Lines (JSONL) Specification](https://jsonlines.org/)
- [Microsoft Learn — `Get-Content` PowerShell Reference](https://learn.microsoft.com/en-us/powershell/module/microsoft.powershell.management/get-content)
- [Microsoft Learn — `ConvertFrom-Json` PowerShell Reference](https://learn.microsoft.com/en-us/powershell/module/microsoft.powershell.utility/convertfrom-json)
- [RFC 5737 — IPv4 Address Blocks Reserved for Documentation (`192.0.2.0/24`, `203.0.113.0/24`)](https://datatracker.ietf.org/doc/html/rfc5737)