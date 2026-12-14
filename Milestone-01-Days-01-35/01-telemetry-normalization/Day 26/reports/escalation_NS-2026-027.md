# Escalation — Case NS-2026-027

- **Case ID:** NS-2026-027
- **Priority:** P3 (initial assessment)
- **Affected Asset:** `NS-WKS-022`
- **Affected Account:** `svc_test02`

## Summary
Synthetic alert `ALT-NS-2026-027` reported off-hours utility activity around `2026-11-27T02:15:00Z` involving workstation `NS-WKS-022` and account `svc_test02`, with incomplete telemetry in the initial record.

## Work Completed
- Registered case `NS-2026-027` and validated `data/training/day26/case_NS-2026-027.json` using `src/day26/validate_case.py` (exit code `0`).
- Recorded affected asset (`NS-WKS-022`), account (`svc_test02`), and synthetic identifiers (`0x8B2`, `{TRAINING-PROC-027}`, `198.51.100.27`).
- Documented three observations, two competing hypotheses, two labelled evidence entries (`EV-027-001`, `EV-027-002`), and three testable next actions.
- Identified missing full command-line, parent-process, and corroborating authentication/network logs.

## Current Assessment
The available information is insufficient to establish unauthorized access, account compromise, or multi-host impact.

## Outstanding Questions
- Was an authorized maintenance job or automated test scheduled or executed under `svc_test02` around `2026-11-27T02:15:00Z`?
- What do Windows authentication, process creation, and network logs around `02:15Z` show for `NS-WKS-022`, `0x8B2`, and `{TRAINING-PROC-027}`?
- Does `svc_test02` or IP `198.51.100.27` appear on any other hosts during the surrounding time window?

## Requested Action
Review surrounding authentication and endpoint/service logs for `NS-WKS-022` and `svc_test02` around `2026-11-27T02:15:00Z`, verify service/test expectations, and advise whether further investigation or containment escalation is required.

## Limitations
This is synthetic training material using fictional identifiers and documentation IP `198.51.100.27`. No real endpoint was examined, no live log source was queried, and no containment or Windows configuration action was performed.
