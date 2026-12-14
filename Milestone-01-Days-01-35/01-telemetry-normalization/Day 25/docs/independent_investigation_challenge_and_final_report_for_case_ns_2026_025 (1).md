# Independent Investigation Challenge and Final Report — Case NS-2026-025

## Why I Wrote an Independent Ten-Part Assessment From the Evidence

For **Section 8** of Day 25, the monitoring team asks whether the failed authentication attempt on **Northstar Systems** workstation `NS-WKS-014` (`analyst01`, `26 November 2026`, `09:00–09:30 UTC`) led to unauthorized access, and whether the later process and network activity is related to it.

Before drafting the report in PowerShell (`day-25\reports\ns-2026-025-final-report.md`), I verified with `Test-Path` that `data\training\day25_endpoint_events.jsonl`, `reports\day25\day25_timeline.csv`, and `reports\day25\evidence-register.csv` all existed (`True`), wrote the 81-line UTF-8 report without BOM, and ran `Select-String` (`^## \d+\.`) to confirm all ten numbered sections were present and properly structured.

## 1. Executive Summary

The nine normalized synthetic records in Case `NS-2026-025` show two separate interactive logon sessions (`0x4A1` and `0x4A2`) for `analyst01` on `NS-WKS-014`, one failed interactive logon (`4625` at `09:02:00Z` with `source_ip: 192.0.2.44`), `notepad.exe` creation, network, and termination telemetry (`{TRAINING-PROC-001}`) under `0x4A2`, a `0x4A1` session-end event (`4634` at `09:10:00Z`), and a special-privileges event (`4672` at `09:12:00Z`) under `0x4A2`. Based strictly on the supplied records, the evidence **does not establish unauthorized access** and **does not prove a single unbroken malicious chain** across the window. Further authorized investigation and baseline/telemetry context are required before reaching a definitive security conclusion.

## 2. Sequence of Events (UTC)

1. **`2026-11-26T09:00:00Z` (`Security`, Event `4624`):** Successful interactive logon (`logon_type: 2`) for `analyst01` on `NS-WKS-014` with `logon_id: 0x4A1` and `source_ip: null`.
2. **`2026-11-26T09:02:00Z` (`Security`, Event `4625`):** Failed interactive logon (`logon_type: 2`) for `analyst01` on `NS-WKS-014` with `logon_id: null` and `source_ip: 192.0.2.44`.
3. **`2026-11-26T09:03:00Z` (`Security`, Event `4624`):** Second successful interactive logon (`logon_type: 2`) for `analyst01` on `NS-WKS-014` with `logon_id: 0x4A2` and `source_ip: null`.
4. **`2026-11-26T09:04:00Z` (`Security`, Event `4688`):** Process creation recorded for `C:\Windows\System32\notepad.exe` (`analyst01`, `logon_id: 0x4A2`, `process_guid: null`, `parent_process_guid: null`).
5. **`2026-11-26T09:04:01Z` (`Sysmon`, Event `1`):** Process creation with parent process information recorded for `C:\Windows\System32\notepad.exe` (`analyst01`, `logon_id: 0x4A2`, `process_guid: {TRAINING-PROC-001}`, `parent_process_guid: {TRAINING-PROC-000}`).
6. **`2026-11-26T09:06:00Z` (`Sysmon`, Event `3`):** Network connection recorded for `C:\Windows\System32\notepad.exe` (`analyst01`, `logon_id: 0x4A2`, `process_guid: {TRAINING-PROC-001}`, `source_ip: 203.0.113.20`).
7. **`2026-11-26T09:10:00Z` (`Security`, Event `4634`):** Logon session ended for `analyst01` on `NS-WKS-014` with `logon_id: 0x4A1`.
8. **`2026-11-26T09:12:00Z` (`Security`, Event `4672`):** Special privileges assigned to a new logon for `analyst01` on `NS-WKS-014` with `logon_id: 0x4A2`.
9. **`2026-11-26T09:15:00Z` (`Sysmon`, Event `5`):** Process termination recorded for `C:\Windows\System32\notepad.exe` (`analyst01`, `logon_id: 0x4A2`, `process_guid: {TRAINING-PROC-001}`).

## 3. Two Successful Logon Sessions and Their Identifiers

There are two Event ID `4624` entries (`09:00:00Z` and `09:03:00Z`), both showing `account: analyst01` and `logon_type: 2` (interactive logon) on `NS-WKS-014`, but they **do not share the same logon ID**:

* **Session `0x4A1`:** Begins at `09:00:00Z` (`4624`) and later ends at `09:10:00Z` (`4634`). No process or network events in this dataset carry `0x4A1`.

* **Session `0x4A2`:** Begins at `09:03:00Z` (`4624`) and is associated with `notepad.exe` process creation (`4688` at `09:04:00Z` and `Sysmon 1` at `09:04:01Z`), network activity (`Sysmon 3` at `09:06:00Z`), special privileges (`4672` at `09:12:00Z`), and process termination (`Sysmon 5` at `09:15:00Z`).

Because `0x4A1` and `0x4A2` have distinct logon session identifiers, I treat them as separate logon sessions rather than merging them into one session.

## 4. Failed Logon Analysis

Event ID `4625` at `2026-11-26T09:02:00Z` records a failed interactive logon (`logon_type: 2`) for `analyst01` on `NS-WKS-014` with `logon_id: null` and `source_ip: 192.0.2.44`.

A failed logon shows an unsuccessful authentication attempt—not a completed session (`logon_id` is `null`) and not proof of compromise. The fact that `4625` at `09:02:00Z` is followed one minute later by `4624` (`0x4A2`) at `09:03:00Z` for `analyst01` on `NS-WKS-014` does not by itself establish that the same actor made both attempts or that the failed attempt caused or enabled the `09:03:00Z` logon.

## 5. Process Correlation Analysis

Both Security Event ID `4688` (`09:04:00Z`) and Sysmon Event ID `1` (`09:04:01Z`) record process creation for `C:\Windows\System32\notepad.exe` on `NS-WKS-014` under `analyst01` and `logon_id: 0x4A2`.

* **Sysmon additions:** Event `1` adds `process_guid` (`{TRAINING-PROC-001}`) and `parent_process_guid` (`{TRAINING-PROC-000}`), whereas `4688` has `process_guid: null` and `parent_process_guid: null` in this synthetic schema.

* **What is linked:** `{TRAINING-PROC-001}` ties together `Sysmon 1` (`09:04:01Z`), `Sysmon 3` (`09:06:00Z`), and `Sysmon 5` (`09:15:00Z`) as creation, network activity, and termination of that tracked `notepad.exe` instance in Sysmon under session `0x4A2`.

* **What is not established:** The dataset alone does not identify what `{TRAINING-PROC-000}` represents beyond the synthetic parent GUID string, show full command lines or process IDs/hashes, or prove whether launching `notepad.exe` was authorized or malicious.

## 6. Network-Event Analysis

At `2026-11-26T09:06:00Z`, `Sysmon` Event ID `3` records a network connection associated with `C:\Windows\System32\notepad.exe`, `process_guid: {TRAINING-PROC-001}`, `logon_id: 0x4A2`, and `source_ip: 203.0.113.20` (a documentation-range IP address in this synthetic case).

`ProcessGuid` is useful because numeric process IDs can be reused over time, helping link creation (`Event 1`), network activity (`Event 3`), and termination (`Event 5`) to a specific tracked process instance. However, a network connection event does not automatically indicate malicious activity; assessing whether it was expected requires destination port/protocol/direction context, network/proxy/DNS logs, user and host baselines, and awareness of how Sysmon Event `3` is configured and filtered.

## 7. Limitations of the Dataset

* **Synthetic training schema and documentation IPs:** The nine records are simplified fictional training data with synthetic GUIDs and RFC 5737 documentation addresses (`192.0.2.44`, `203.0.113.20`), not full native Windows Event Log or Sysmon records or real attribution data.

* **Missing or `null` contextual fields:** Failure sub-status/reason codes on `4625`, command lines, parent process names, network ports/protocols, and `process_guid` on `4688` are absent or `null` in the supplied records.

* **Limited scope and baseline visibility:** The dataset covers a narrow slice of events between `09:00:00Z` and `09:15:00Z` without historical baselines for `analyst01` or `NS-WKS-014`, outside-window context, or active Sysmon/audit configuration details.

## 8. Assessment of Whether the Evidence Establishes Unauthorized Access

**No.** The supplied evidence does not establish that unauthorized access occurred on `NS-WKS-014` or that the `09:02:00Z` failed logon led to the `09:03:00Z` logon or the `09:04:00Z`–`09:15:00Z` `notepad.exe` and network activity. While `0x4A2` includes a second `4624` logon, `notepad.exe` execution and network activity (`{TRAINING-PROC-001}`), and a `4672` special-privileges event at `09:12:00Z`, those facts alone do not prove unauthorized access, malicious intent, or a direct causal link between the `09:02:00Z` failure and subsequent session activity.

## 9. Recommended Additional Evidence for Authorized IR Follow-Up

An authorized incident response team could review:

* Full native Windows Security (`4624`, `4625`, `4634`, `4672`, `4688`) and Sysmon Operational logs (including failure status codes, command lines, parent process details, hashes, and active Sysmon configuration).

* Identity/authentication and directory logs, plus logon history and work/change baselines for `analyst01` and `NS-WKS-014`.

* Endpoint/EDR telemetry and network/firewall/DNS/proxy logs covering `NS-WKS-014` and relevant addresses/ports around `2026-11-26 09:00–09:30 UTC`.

## 10. Final Disposition

**Inconclusive from supplied evidence – further investigation warranted.** The current records provide clear chronological observations and session/process groupings (`0x4A1` vs. `0x4A2` and `{TRAINING-PROC-001}`), but cannot confirm or rule out unauthorized access or malicious activity without additional telemetry and baseline context.

## 11. How Section 8 Applies in the Job Market (Big Tech and Global Roles)

In SOC analyst, detection engineering, and incident response interviews, hiring managers regularly give practical scenario prompts where there is no neat "evil hacker" flag in the data:

* **Big Tech and global teams care about epistemic honesty:** Can you tell the difference between fact, correlation, hypothesis, and unproven assumption? Overclaiming from partial logs is one of the fastest ways to lose credibility in a technical interview or incident review.

* **Structured communication wins:** Delivering a crisp executive summary, exact chronological facts, clear session/process/network analysis, honest limitations, and a decisive disposition shows you can write reports that engineering leads, incident commanders, and auditors can trust.

## 12. What I Need to Document and Remember

### What to Document in My Notes and Deliverables

* Save my complete, original Section 8 response in my Day 25 investigation documentation (such as `docs/day25/08-independent-investigation-challenge.md` and `day-25/reports/ns-2026-025-final-report.md`) so all 10 required challenge sections are clearly labeled and easy to find.

* Keep my exact references to `data/training/day25_endpoint_events.jsonl`, `reports/day25/day25_timeline.csv`, and `reports/day25/evidence-register.csv` (`E-001`–`E-009`) consistent.

### What I Must Remember

* **Do not copy worked explanations**—write my Section 8 analysis in my own words from the dataset.

* **Do not invent evidence**—every detail I cite must come from the supplied records, and missing details must be labeled as missing.

* **Do not label activity malicious simply because there is a failed logon (`4625`) or a network connection (`Sysmon 3`)**.

* **The quality of my reasoning is the assessment.**

## Reference Resources

* [NIST SP 800-61 Rev. 3 — Incident Response Recommendations and Considerations](https://csrc.nist.gov/pubs/sp/800/61/r3/final)

* [Microsoft Learn — Windows Security Auditing Reference (`4624`, `4625`, `4634`, `4672`, `4688`)](https://learn.microsoft.com/en-us/azure/sentinel/windows-security-event-id-reference)

* [Microsoft Learn — Sysmon Events Overview (`Event ID 1`, `Event ID 3`, `Event ID 5`)](https://learn.microsoft.com/en-us/windows/security/operating-system-security/sysmon/sysmon-events)

* [RFC 5737 — IPv4 Address Blocks Reserved for Documentation](https://datatracker.ietf.org/doc/html/rfc5737)