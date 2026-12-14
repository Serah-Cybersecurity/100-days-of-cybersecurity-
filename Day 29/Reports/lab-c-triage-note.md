# Day 29 — Lab C: Tier 1 Privileged Group Addition Triage Note

## Metadata
- **Alert / Case ID:** `SYN-LABC-4728-001`
- **Evidence Source & Event IDs:** Synthetic Windows Security window in `data/training/day29/lab_c_alert_window.json` (`4720`, `4728`, `4624`, `4672`)
- **Timestamp (UTC / Local):** `2026-11-30T20:15:00Z` (`2026-11-30 23:15:00 EAT`)
- **Recording Host (DC):** `DC01.corp-sim.example` (Single-DC lab simulation; multi-DC replication check N/A)
- **Actor (Subject):** `adm.jdoe` (`S-1-5-21-555001-555002-555003-1105`, Logon ID `0x4A91B`)
- **Affected Member:** `svc.payroll-sync` (`S-1-5-21-555001-555002-555003-2109`, service account)
- **Target Group:** `Privileged-Ops-Sim` (`S-1-5-21-555001-555002-555003-5120`, privileged role)

## 1. Observation (Established Facts)
- Event `4728` on `DC01.corp-sim.example` recorded actor `adm.jdoe` adding member `svc.payroll-sync` to `Privileged-Ops-Sim` at `2026-11-30T20:15:00Z`.
- Within `data/training/day29/lab_c_alert_window.json`, surrounding synthetic records show `4720` at `20:10:00Z`, `4624` at `20:18:10Z`, and `4672` at `20:18:12Z` referencing `svc.payroll-sync` (`S-1-5-21-555001-555002-555003-2109`).
- No unauthorized containment or account/group changes were executed during Tier 1 triage.

## 2. Interpretation (Suspicious or Inconsistent Signals)
- A privileged group addition involving a service account (`svc.payroll-sync`) outside standard business hours, followed shortly by logon/privilege events (`4624`, `4672`), warrants governance and security review.
- However, group membership and surrounding events alone do not prove malicious compromise, unauthorized intent, or effective privilege abuse.

## 3. Unknowns
- Whether a valid change request, maintenance window, or IAM ticket authorized adding `svc.payroll-sync` to `Privileged-Ops-Sim`.
- Whether logs outside the `20:00:00Z`–`20:30:00Z` synthetic window or on other DCs contain additional context.
- What effective permissions `Privileged-Ops-Sim` grants across target systems.

## 4. Recommended Next Action (Escalation)
- Escalate to IAM / Tier 2 SOC with the alert metadata and window fixture reference to verify change/approval tickets and inspect full surrounding telemetry.
- Hold any account disablement, group removal, password reset, or policy change pending authorized owner/incident decision.

## 5. Conclusion
- **Status:** Escalated for contextual and authorization review (not confirmed compromise and not dismissed as routine).

## 6. Evidence Preservation & Processing Notes
- **Raw Evidence Handling:** Preserve original source logs/exports untouched according to organizational retention and chain-of-custody rules; do not overwrite or clear source records.
- **Filtering, Parsing & Time-Zone Notes (Documented Separately):** Event filtering to the `2026-11-30T20:00:00Z`–`20:30:00Z` window, field extraction, and UTC-to-local (`EAT`) timestamp display are analytical transformations documented here separately from raw evidence.
