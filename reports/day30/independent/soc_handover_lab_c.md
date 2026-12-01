# Day 30 Lab C - Tier 1 SOC Identity Handover (Synthetic Training)

- **CASE:** IDENTITY-TRAIN-030
- **SEVERITY:** Pending assessment
- **STATUS:** Escalated for contextual review
- **SOURCE:** Synthetic Windows Security audit record (training data only)
- **ASSET:** Fictional domain controller NS-DC-01

## OBSERVATION
A synthetic group-management record (record_id 3003, event_id 4728 at 2026-11-30T09:05:00Z) indicates NORTHSTAR\j.lee was added to group Finance-Approvers by actor NORTHSTAR\it.admin.

## CORRELATION & EVIDENCE
- Actor: NORTHSTAR\it.admin
- Target: NORTHSTAR\j.lee
- Group: Finance-Approvers
- Related timeline context: Preceded by synthetic account creation (4720) and enablement (4722) and followed in the sample set by group removal (4729) and logon_id 0x7A1 appearing on NS-DC-01 and NS-WKS-014.

## ANALYST INTERPRETATION & HYPOTHESES
- The record shows a privileged/sensitive-named group addition, not confirmed compromise.
- Possible explanations include an unrecorded/pending provisioning change or an unauthorized group change; effective permissions and change approval are not established from the event alone.

## UNRESOLVED QUESTIONS
- Is there an approved access request or change ticket for NORTHSTAR\j.lee entering Finance-Approvers?
- What effective permissions or downstream nested access does Finance-Approvers grant?
- Is NORTHSTAR\it.admin authorized to modify Finance-Approvers membership?
- Are there additional related directory or endpoint events outside this synthetic slice?

## RECOMMENDED NEXT ACTION & GUARDRAIL
Escalate to the appropriate identity/security escalation queue to verify change approval and group scope. Do NOT remove the account, disable the user, or reset credentials without explicit authorization.
