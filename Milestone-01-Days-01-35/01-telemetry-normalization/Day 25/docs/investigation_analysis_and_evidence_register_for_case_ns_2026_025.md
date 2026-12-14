# Investigation Analysis and Evidence Register — Case NS-2026-025

## Why I Analysed the Timeline Step by Step Before Writing Any Conclusion

Once `src\build_day25_timeline.py` turned `data\training\day25_endpoint_events.jsonl` into `reports\day25\day25_timeline.csv` (`Valid records: 9 | Invalid/quarantined records: 0`, `10` lines including header, and an empty `reports\day25\day25_invalid_records.jsonl`), I moved into **Section 7** to examine what the evidence actually supports.

Rather than jumping to "malicious" or "benign" or stitching every event into a single story, I walked through the sequence, authentication records, process creation records, network telemetry, correlation boundaries, and evidence register (`reports\day25\evidence-register.csv`) in order.

## 1. Chronological Sequence and Needed Context (`7.1`)

Inspecting `reports\day25\day25_timeline.csv` across `NS-WKS-014` and `analyst01` (`2026-11-26`, `09:00–09:30 UTC` window) establishes this exact sequence:

| Time UTC | Event | Observation | Additional Context Needed |
| :--- | :--- | :--- | :--- |
| `09:00` (`09:00:00Z`) | `4624` (`Security`) | First successful interactive logon (`account: analyst01`, `logon_id: 0x4A1`, `logon_type: 2`, `source_ip: null`) | Source/authentication details, workstation context, and expected baseline for `analyst01` |
| `09:02` (`09:02:00Z`) | `4625` (`Security`) | Failed interactive logon (`account: analyst01`, `logon_id: null`, `logon_type: 2`, `source_ip: 192.0.2.44`) | Failure sub-status/reason, network context for documentation IP `192.0.2.44`, and surrounding attempt history |
| `09:03` (`09:03:00Z`) | `4624` (`Security`) | Second successful interactive logon (`account: analyst01`, `logon_id: 0x4A2`, `logon_type: 2`, `source_ip: null`) | Authentication method/source context and baseline for a second interactive session under `0x4A2` |
| `09:04` (`09:04:00Z`) | `4688` (`Security`) | Process creation recorded for `C:\Windows\System32\notepad.exe` (`logon_id: 0x4A2`, `process_guid: null`) | Parent process details, command line (if audited), and why `process_guid` is `null` in this record |
| `09:04:01` (`09:04:01Z`) | `Sysmon 1` (`Sysmon`) | Process creation with parent process info for `C:\Windows\System32\notepad.exe` (`logon_id: 0x4A2`, `process_guid: {TRAINING-PROC-001}`, `parent_process_guid: {TRAINING-PROC-000}`) | Command line, hash/integrity details, and context for `{TRAINING-PROC-000}` |
| `09:06` (`09:06:00Z`) | `Sysmon 3` (`Sysmon`) | Network connection recorded for `C:\Windows\System32\notepad.exe` (`logon_id: 0x4A2`, `process_guid: {TRAINING-PROC-001}`, `source_ip: 203.0.113.20`) | Destination port, protocol, direction/field semantics, and baseline for `notepad.exe` network activity |
| `09:10` (`09:10:00Z`) | `4634` (`Security`) | Logon session ended (`account: analyst01`, `logon_id: 0x4A1`) | Confirmation of session `0x4A1` closure and whether any expected activity occurred between `09:00` and `09:10` |
| `09:12` (`09:12:00Z`) | `4672` (`Security`) | Special privileges assigned to a new logon (`account: analyst01`, `logon_id: 0x4A2`) | Specific privileges assigned and whether privilege assignment on `0x4A2` aligns with expected administrative/session activity |
| `09:15` (`09:15:00Z`) | `Sysmon 5` (`Sysmon`) | Process termination recorded for `C:\Windows\System32\notepad.exe` (`logon_id: 0x4A2`, `process_guid: {TRAINING-PROC-001}`) | Exit code/reason and behavioral context across the process's lifetime (`09:04:01Z`–`09:15:00Z`) |

## 2. Authentication, Process, and Network Investigation (`7.2`–`7.4`)

### A. Authentication Records (`7.2`)
Filtering `day25_timeline.csv` for `4624`, `4625`, `4634`, and `4672` shows:
* **Successful logons (`4624`):** **Two** (`09:00:00Z` and `09:03:00Z`).
* **Failed logons (`4625`):** **One** (`09:02:00Z`, with `source_ip: 192.0.2.44` and `logon_id: null`).
* **Account recorded:** `analyst01`.
* **Logon types shown:** Logon Type `2` (interactive logon) on the `4624` and `4625` events (`null` on `4634` and `4672` in this schema).
* **Logon IDs present:** `0x4A1`, `null` (on failed logon `4625`), and `0x4A2`.
* **Same logon ID across the two successful logons?** **No**—the first `4624` uses `0x4A1` and the second `4624` uses `0x4A2`.
* **Does the failed logon prove compromise?** **No.** Event `4625` records an unsuccessful logon attempt; in native Windows logs it includes failure details and may include source and process context depending on version and circumstances, but a failed attempt alone does not establish compromise or link causally to the `09:03:00Z` `4624`.
* **Extra information needed before assessing the failed logon:** Native `4625` status/sub-status codes or failure reason, source/network context for `192.0.2.44`, and historical logon/failure context for `analyst01` and `NS-WKS-014`.

### B. Process Creation Comparison: Security `4688` vs. Sysmon `1` (`7.3`)
Filtering `day25_timeline.csv` for `*notepad.exe` highlights both `4688` (`09:04:00Z`) and `Sysmon 1` (`09:04:01Z`):
* Both describe process creation and both identify `C:\Windows\System32\notepad.exe` on `NS-WKS-014` for `analyst01` under `logon_id` `0x4A2`.
* In this dataset, `Sysmon 1` adds `process_guid` (`{TRAINING-PROC-001}`) and `parent_process_guid` (`{TRAINING-PROC-000}`), whereas `4688` has `null` for both GUID fields (and in real Sysmon setups, Event `1` can also capture command line, parent process details, and hashes, while `4688` reflects Windows process-creation auditing and logon/process IDs).
* **What I can infer:** Both occur one second apart in session `0x4A2` for `notepad.exe` on `NS-WKS-014`, consistent with launching `notepad.exe` in that session.
* **What I cannot establish from the supplied data alone:** Exact OS process-instance identity across `4688` and `Sysmon 1` without matching PID/GUID fields, what `{TRAINING-PROC-000}` actually represents, or whether the launch was authorized or malicious.

### C. Network Event: Sysmon `3` (`7.4`)
* **Associated process & `ProcessGuid`:** `C:\Windows\System32\notepad.exe` with `process_guid` `{TRAINING-PROC-001}` at `2026-11-26T09:06:00Z` (`logon_id: 0x4A2`).
* **Address recorded:** `203.0.113.20` (recorded in `source_ip` in this synthetic schema; an RFC 5737 documentation IP address).
* **Why `ProcessGuid` is useful:** Numeric PIDs can be reused over time, whereas `ProcessGuid` helps uniquely track a specific process instance across creation (`Sysmon 1`), network activity (`Sysmon 3`), and termination (`Sysmon 5`).
* **Why a network connection isn't automatically malicious & what else helps assess it:** Network connections can come from normal or expected activity; assessing whether it was expected requires port/protocol/direction context, proxy/firewall/DNS logs, baseline behavior for `notepad.exe` and `analyst01`, and knowing how Sysmon Event `3` is configured and filtered in the environment (since Event `3` is not enabled or filtered identically in every Sysmon configuration).

## 3. Event Correlation and Evidence Register Verification (`7.5` and `7.6`)

Grouping `day25_timeline.csv` by `logon_id` (`0x4A1` count `2`, `null` count `1`, `0x4A2` count `6`) and tracking `{TRAINING-PROC-001}` across `Sysmon 1`, `3`, and `5` reinforces why I do not force relationships across unlinked records:

| Correlation Key | Records to Compare | Interpretation |
| :--- | :--- | :--- |
| **Hostname** (`NS-WKS-014`) | All 9 records | All 9 records list `host: NS-WKS-014` in this dataset, pointing to the same endpoint in the training records. |
| **Account** (`analyst01`) | Authentication (`4624`, `4625`, `4634`, `4672`) and process/Sysmon (`4688`, Sysmon `1`, `3`, `5`) events | All 9 records show `account: analyst01`, though account name alone does not prove who physically operated the endpoint. |
| **Logon ID** | `4624`, `4688`, Sysmon records, `4634`, `4672` | `0x4A1` links `4624` (`09:00:00Z`) and `4634` (`09:10:00Z`); `4625` (`09:02:00Z`) has `logon_id: null`; `0x4A2` links `4624` (`09:03:00Z`), `4688` (`09:04:00Z`), `Sysmon 1`/`3`/`5` (`09:04:01Z`–`09:15:00Z`), and `4672` (`09:12:00Z`). |
| **`ProcessGuid`** (`{TRAINING-PROC-001}`) | `Sysmon 1`, `3`, and `5` | Links creation (`09:04:01Z`), network connection (`09:06:00Z`), and termination (`09:15:00Z`) of `notepad.exe` in Sysmon under `0x4A2`. |
| **Timestamp** | All 9 records | Establishes UTC ordering (`09:00:00Z` through `09:15:00Z`), not automatic causation between separate logon IDs (`0x4A1` vs. `0x4A2`) or from `4625` to `4624`. |

I generated `reports\day25\evidence-register.csv` (`10` lines including header; entries `E-001` through `E-009` mapped to `line-1` through `line-9` with `observation`, `interpretation`, `confidence`, and `limitation`) and ran a Python verification check against `data\training\day25_endpoint_events.jsonl` (`PASS: Verified 9 rows against data\training\day25_endpoint_events.jsonl (refs, timestamps, event IDs, confidence, limitations).`), checking `$LASTEXITCODE` (`0`) after removing the temporary script.

## 4. How Section 7 Applies in the Job Market (Big Tech and Global Roles)

In SOC Tier 1/2, incident response, and security monitoring interviews at Big Tech and global companies, interviewers often hand you a small log sequence just like `NS-2026-025` and ask: *"Walk me through what happened."*

* **What gets candidates rejected:** Guessing malice immediately, treating two different logon IDs (`0x4A1` and `0x4A2`) as one unbroken chain, or claiming a failed logon proves compromise.

* **What gets candidates hired:** Walking through exact timestamps, checking correlation keys honestly, explaining why `ProcessGuid` matters and why a network event isn't automatically malicious, rating evidence confidence accurately, and stating what extra context is needed.

## 5. What I Need to Document and Remember

### What to Document in My Notes and Deliverables

* Complete written chronological timeline (`09:00` to `09:15` UTC) with observations and needed additional context (`docs\day25\day25-investigation-notes.md`).

* Answers to all authentication (`7.2`), process (`7.3`), and network (`7.4`) investigation questions.

* Completed correlation table (`7.5`) and `reports/day25/evidence-register.csv` (`7.6`) using `E-001`–`E-009` and `High` / `Moderate` / `Low` confidence levels tied to the specific interpretation.

### What I Must Remember

* **Do not jump straight to a conclusion**—work through sequence, telemetry questions, correlation, and evidence quality first.

* **Do not force relationships where correlation keys don't support them** (such as `0x4A1` vs. `0x4A2`, or assuming `4625` caused `4624`).

* **Confidence measures how strongly the evidence supports the specific interpretation**, not how attached I am to a story.

## Reference Resources

* [Microsoft Learn — Understanding Sysmon Events (`Event ID 1`, `Event ID 3`, `Event ID 5`)](https://learn.microsoft.com/en-us/windows/security/operating-system-security/sysmon/sysmon-events)

* [Microsoft Learn — Administrative Tools and Logon Types Reference](https://learn.microsoft.com/en-us/windows-server/identity/securing-privileged-access/reference-tools-logon-types)

* [Microsoft Learn — Audit Process Creation (`Event ID 4688`)](https://learn.microsoft.com/en-us/windows/security/threat-protection/auditing/audit-process-creation)

* [Microsoft Learn — Windows Security Auditing Reference (`4624`, `4625`, `4634`, `4672`)](https://learn.microsoft.com/en-us/azure/sentinel/windows-security-event-id-reference)