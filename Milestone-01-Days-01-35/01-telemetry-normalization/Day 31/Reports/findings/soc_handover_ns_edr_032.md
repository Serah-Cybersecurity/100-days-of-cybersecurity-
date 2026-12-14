# Endpoint Alert Handover

## Case information
- Case reference: NS-EDR-032
- Alert reference: Simulated endpoint triage case NS-EDR-032 (data/training/day31/independent_endpoint_events.jsonl)
- Endpoint: NS-WKS-032 (primary flagged chain); NS-SRV-032 (secondary host in dataset)
- Operating system: Windows (NS-WKS-032); Linux (NS-SRV-032)
- Account: jdoe (NS-WKS-032); svc_backup and root (NS-SRV-032)
- Analyst: Tier 1 SOC Analyst (Simulated Triage)
- Date/time: 2026-12-02 (event window: 2026-12-01T09:00:00Z to 2026-12-01T09:10:00Z)

## Alert summary
Simulated endpoint telemetry for Northstar Services (NS-EDR-032) was validated and triaged. Alert labels and automated review flags are treated as triage signals only and do not establish maliciousness.

## Evidence reviewed
- data/training/day31/independent_endpoint_events.jsonl (13 synthetic JSONL lines)
- reports/day31/findings/independent_timeline.csv (11 valid records sorted by UTC timestamp and event_id)
- reports/day31/findings/independent_summary.json (event counts, host profiles, process links, network observations, 7 human-review flags)
- reports/day31/findings/invalid_records.jsonl (2 quarantined records: duplicate event_id EVT-032-002 and malformed JSON)

## Observations
- 11 valid records and 2 quarantined records were processed across NS-WKS-032 (6 valid events, 4 flagged for review) and NS-SRV-032 (5 valid events, 3 flagged for review).
- EVT-032-003 arrived with a +03:00 offset (2026-12-01T12:02:30+03:00) and normalized to 2026-12-01T09:02:30Z.
- On NS-WKS-032 (jdoe): explorer.exe (PROC-3201) -> powershell.exe (PROC-3202, 09:02:30Z) -> curl.exe (PROC-3203, 09:03:00Z), followed by network connection to 198.51.100.42:8443 (EVT-032-005, 09:04:00Z) and file observation (EVT-032-006, 09:05:00Z).
- On NS-SRV-032: systemd (PROC-3210, root, 09:07:00Z) -> rsync (PROC-3211, svc_backup, 09:08:00Z), followed by network connection to 203.0.113.55:22 (EVT-032-010, 09:09:00Z) and file observation (EVT-032-011, 09:10:00Z).
- Sensor health heartbeats were recorded on both endpoints (EVT-032-001 and EVT-032-007).

## Analysis
- Separating raw observations, normalized UTC records, enrichment (synthetic host/OS context and documentation IP ranges), human-review flags, and analyst reasoning keeps facts distinct from interpretation.
- 7 of 11 valid records were flagged for human review due to outbound network connections, unverified file observations, child process lineage, or elevated/scripting/transfer process names; flags do not prove compromise.

## Hypotheses
- Benign / operational: jdoe executed an approved script or utility over port 8443 and wrote a local file, while svc_backup ran a scheduled rsync backup over port 22.
- Review-worthy / anomalous: An unverified or unauthorized script chain (explorer.exe -> powershell.exe -> curl.exe) initiated outbound traffic and file activity on NS-WKS-032, or ingestion/task behavior requires corroboration.

## Evidence gaps
- No process command lines, parent/child PIDs, or binary/file hashes are present.
- No DNS, proxy, firewall, or backup/SSH logs are available to corroborate network and file observations.
- Quarantined lines (duplicate EVT-032-002 and malformed JSON) lack upstream collector or exporter logs explaining their root cause.

## Assessment
- Keep open and escalate to a senior/Tier 2 analyst for secondary telemetry review. Maliciousness is NOT DETERMINED; evidence does not support closing as a false positive or declaring a confirmed incident.

## Recommended next steps
- Collect full command lines, file paths/hashes, and proxy/DNS/firewall logs for NS-WKS-032 and NS-SRV-032 through authorized channels.
- Check with jdoe and system owners regarding expected PowerShell/curl or backup activity around 2026-12-01T09:00:00Z-09:10:00Z.
- Route any isolation, account, or control-change request through the formal SOC/IR approval workflow rather than acting unilaterally.

## Limitations
- All data is synthetic training telemetry (synthetic_training_data) using documentation-range IPs; no live EDR sensor, SIEM, or threat-intelligence feed was queried.
- Missing forensic and network context limits conclusions to triage and follow-up investigation.
