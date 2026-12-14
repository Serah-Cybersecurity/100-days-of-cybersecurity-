# Day 30 Lab C - Timeline Row Triage Practice (Synthetic Data)

- **CASE:** IDENTITY-INDEP-4728
- **SEVERITY:** Pending assessment
- **STATUS:** Escalated for contextual review
- **SOURCE:** Synthetic Windows Security audit timeline (Lab B output)
- **ASSET:** Fictional host NS-AUTH-02

## OBSERVATION
A synthetic record in reports/day30/independent/identity_timeline.csv (record_id 5003, event_id 4728 at 2026-12-01T08:05:00Z) shows actor NORTHSTAR\sec.admin adding target NORTHSTAR\m.patel to group Deployment-Operators with logon_id 0x910.

## SURROUNDING CORRELATION
- Preceded in the synthetic timeline by account creation (4720) and enablement (4722) for NORTHSTAR\m.patel.
- Followed in the timeline by logon_id 0x910 appearing on NS-APP-04 (record_id 5004, event_id 4624), failed logon 4625 on NS-AUTH-02, group removal (4729), and local group changes (4732, 4733).

## ANALYST INTERPRETATION & HYPOTHESES
- The record indicates a privileged/operational group addition requiring contextual review; it does not prove malicious activity.
- Hypotheses include an authorized contractor deployment/maintenance change or unauthorized privilege staging if change tickets do not align.

## UNRESOLVED QUESTIONS
- Is there an approved change ticket for NORTHSTAR\sec.admin adding NORTHSTAR\m.patel to Deployment-Operators?
- What effective permissions or downstream systems does Deployment-Operators grant?
- Does observing logon_id 0x910 across NS-AUTH-02 and NS-APP-04 reflect separate host sessions or related activity requiring fuller telemetry?

## RECOMMENDED NEXT ACTION & TIER 1 GUARDRAIL
Escalate to identity/security escalation with the exact record_id, timestamp_utc, actor, target, group, and correlated records. Do NOT remove group membership, disable the account, or reset credentials without explicit authorization.
