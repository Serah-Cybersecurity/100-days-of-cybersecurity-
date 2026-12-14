# Investigation Report: NS-EDR-032

## 1. Case Reference
- **Case ID:** NS-EDR-032 (Simulated training exercise for Northstar Services)
- **Dataset Type:** synthetic_training_data (Not production telemetry)
- **Maliciousness Verdict:** not_determined

## 2. Investigation Scope
Validate, normalize to UTC, sort chronologically, quarantine invalid/duplicate entries, reconstruct process lineage, summarize network observations, and flag records needing human review across synthetic endpoint telemetry.
## 3. Dataset Provenance
- **Source Path:** data\training\day31\independent_endpoint_events.jsonl
- **Valid Records Processed:** 11
- **Quarantined Records:** 2

## 4. Endpoint Identifiers
- **NS-SRV-032** (OS: Linux; Users: root,svc_backup; Events: 5; Flagged for review: 3
- **NS-WKS-032** (OS: Windows; Users: jdoe; Events: 6; Flagged for review: 4

## 5. Collection and Event-Time Information
- **Earliest Event (UTC):** 2026-12-01T09:00:00Z
- **Latest Event (UTC):** 2026-12-01T09:10:00Z
- Non-UTC offsets (such as +03:00) are converted to UTC before chronological sorting.
## 6. Observations
- **Event Type Counts:** {"file_observation": 2, "network_connection": 2, "process_creation": 5, "sensor_health": 2}
- **Records Flagged for Human Review:** 7

## 7. Process Relationships
- `2026-12-01T09:01:00Z` [NS-WKS-032] `explorer.exe` (`PROC-3201`) <- parent `None` (`None`)
- `2026-12-01T09:02:30Z` [NS-WKS-032] `powershell.exe` (`PROC-3202`) <- parent `explorer.exe` (`PROC-3201`)
- `2026-12-01T09:03:00Z` [NS-WKS-032] `curl.exe` (`PROC-3203`) <- parent `powershell.exe` (`PROC-3202`)
- `2026-12-01T09:07:00Z` [NS-SRV-032] `systemd` (`PROC-3210`) <- parent `None` (`None`)
- `2026-12-01T09:08:00Z` [NS-SRV-032] `rsync` (`PROC-3211`) <- parent `systemd` (`PROC-3210`)

## 8. Network Observations
- `2026-12-01T09:04:00Z` [NS-WKS-032] `curl.exe` (user `jdoe`) -> `198.51.100.42:8443`
- `2026-12-01T09:09:00Z` [NS-SRV-032] `rsync` (user `svc_backup`) -> `203.0.113.55:22`

## 9. Evidence Gaps
- Command-line arguments, binary hashes, TLS/JA4 metadata, file hashes/contents, and external threat intelligence context are absent from this synthetic dataset.- Quarantined lines had malformed JSON or duplicate event IDs and require ingestion/source inspection rather than timeline inclusion.
## 10. Hypotheses
- Hypothesis A (Benign/Administrative): `powershell.exe` -> `curl.exe` on `NS-WKS-032` and `rsync` on `NS-SRV-032` represent authorized administrative or scheduled automation activity.- Hypothesis B (Anomalous/Needs Verification): A user-session shell spawning `powershell.exe` and `curl.exe` with outbound traffic to `198.51.100.42:8443` and a file observation warrants corroboration with command lines and file/network logs.
## 11. Findings
- 2 record(s) were quarantined into `invalid_records.jsonl` without crashing the pipeline.- Human review flags highlight outbound network connections, file observations without verdicts, and child/utility process creations; they do not prove compromise.
## 12. Conclusion
Maliciousness is **NOT DETERMINED** from the available synthetic telemetry alone.
## 13. Recommended Next Steps
- Collect full process command lines, parent/child user context, file paths/hashes, and proxy/DNS/firewall logs for `NS-WKS-032` and `NS-SRV-032`.- Verify whether `jdoe` and `svc_backup` had scheduled maintenance or script execution windows around `2026-12-01T09:00:00Z`?`09:10:00Z`.
## 14. Escalation Decision
- **Escalate for Analyst Review / Secondary Telemetry Collection** (do not declare a confirmed security incident solely from synthetic triage flags).
## 15. Limitations
- Synthetic training data only
- No real EDR platform or live host telemetry was used
- No external threat-intelligence verdict was supplied
- Human review flags indicate triage ambiguity rather than confirmed maliciousness
- The dataset may not represent complete endpoint activity
