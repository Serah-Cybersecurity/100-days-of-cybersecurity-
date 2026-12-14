# NS-WKS-028 Workstation Review — Evidence & Limitations Summary

## 1. Review Artifacts
- **Collection JSON:** `reports/day28/processed/NS-WKS-028-collection.json`
- **SHA-256 Checksum:** `reports/day28/processed/NS-WKS-028-collection.json.sha256.txt`
- **Validation Output:** `reports/day28/processed/NS-WKS-028-validation.txt`
- **Scope:** Read-only probe collection modeling scenario host `NS-WKS-028` (`synthetic_scenario_model_on_training_host`) on a local Windows training host.

## 2. What This Collection Can Establish
- **Point-in-Time Host & Service Snapshot:** Captures OS caption/version/build/architecture, calculated elapsed uptime from `LastBootUpTime` in UTC, presence/state/start mode across six selected services (`WinDefend`, `MpsSvc`, `wuauserv`, `EventLog`, `Dnscache`, `LanmanWorkstation`), and bounded `System` event metadata within `-LookbackHours` and `-MaxSystemEvents`.
- **Structural & Digest Integrity:** Confirms the JSON artifact satisfies Lab B's structural checks (`VALIDATION PASSED`) and has not changed since its SHA-256 hash was recorded.

## 3. What This Collection Cannot Establish
- **Root Cause or Security Verdict:** Does not prove what caused intermittent workstation issues, confirm service/policy suitability for Northstar Services, or establish whether an endpoint is clean or compromised.
- **Direct Remote Host Telemetry:** Reflects a local training host modeling `NS-WKS-028`, not a direct read from a separate remote `NS-WKS-028` workstation.
- **Full Event Coverage, Time Sync, or Chain of Custody:** Limited by the lookback window and `-MaxSystemEvents` cap, omits full event messages/XML/`.evtx` exports and `Security` logs, does not verify NTP clock accuracy, and does not constitute formal chain of custody.