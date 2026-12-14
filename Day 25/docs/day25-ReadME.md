# Day 26 — Windows Incident Triage & Security Case Management

## Overview

Day 26 builds directly on my Day 24 endpoint telemetry work and my Day 25 timeline reconstruction and investigation analysis (`Case NS-2026-025`). While Day 24 focused on collecting and inspecting Windows Event Logs and Sysmon records and Day 25 focused on building a UTC timeline, evidence register, and investigation report, Day 26 moves one level higher into **defensive security operations**: taking a security alert or suspicious event and managing it as a structured, traceable operational case from intake to triage decision, handover, and closure or escalation.

All datasets, alerts, hosts, accounts, and case records in this project are **fictional and synthetic**—created for defensive training and portfolio demonstration, never from real organizational logs or live intrusions.

## Why These Distinctions Matter

In day-to-day security operations, keeping operational terms distinct prevents premature conclusions and sloppy escalations:

* **Event:** Something a system recorded (such as Windows Security `4624`, `4625`, `4688`, or Sysmon `1`, `3`, `5`).
* **Alert:** A signal or rule trigger indicating that activity *may* require analyst attention.
* **Case:** The managed, structured record of an investigation—tracking intake details, scope, evidence, hypotheses, priority, decisions, and handovers.
* **Incident:** An event or series of events assessed as having compromised—or threatened—security in a way that requires formal incident response.
* **Finding:** A specific, evidence-backed determination established during analysis (with explicit confidence and limitations).
* **Escalation:** A structured transfer of a case to a higher tier, incident response lead, or specialist team when impact, urgency, scope, or confidence warrants deeper action.

An alert is not automatically an incident, and opening a case is not proof of malicious activity. My goal as an analyst is to establish clearly what is **known**, what is **suspected**, what remains **unknown**, and what should happen **next**.

## Repository Continuity & Prerequisite Check

My existing Day 24 and Day 25 work stays intact in this repository (`100-days-of-cybersecurity` / `windows-endpoint-monitoring-lab`) without overwriting earlier deliverables:

* **Preserved Day 25 Inputs & Code:** `data/training/day25_endpoint_events.jsonl`, `src/build_day25_timeline.py`, and `tests/test_day25_timeline.py` (10 passing unit tests).
* **Preserved Day 25 Reports & Notes:** `reports/day25/day25_timeline.csv`, `reports/day25/day25_invalid_records.jsonl`, `reports/day25/evidence-register.csv` (`E-001`–`E-009`), `docs/day25/day25-investigation-notes.md`, and `day-25/reports/ns-2026-025-final-report.md`.
* **Day 26 Addition Strategy:** All Day 26 case-management scripts, synthetic case records, triage outputs, tests, and documentation are added in dedicated Day 26 paths so each day's progression remains transparent and reproducible.

Before starting Day 26 implementation, I verify repository readiness from the root (`C:\Users\Admin\OneDrive\Documentos\PORTFOLIO\100-days-of-cybersecurity`) using non-destructive checks (`Get-Location`, `python --version`, `git --version`, `git status -s`, and `Test-Path` on the existing Day 25 dataset, script, and tests)—recording and troubleshooting any missing item rather than rebuilding existing work.

## Measurable Learning Outcomes

1. Explain the difference between an **alert**, a **case**, an **incident**, a **finding**, and an **escalation**.
2. Describe the end-to-end lifecycle of a security case from intake to closure.
3. Assign a defensible priority using **impact**, **urgency**, **scope**, and **confidence**—not just an alert's raw severity label.
4. Record the alert's source, UTC timestamps, affected asset, account, supporting evidence, and initial hypothesis.
5. Maintain a strict separation between **observed facts**, **analyst interpretation**, and **unverified hypotheses**.
6. Preserve original synthetic evidence and document any derived or transformed outputs.
7. Create structured case records in **JSON** and validate them programmatically with **Python**.
8. Apply a consistent triage decision: **close as benign/expected with justification**, **continue investigating**, or **escalate**.
9. Produce a concise, actionable **handover** that another analyst can pick up without guesswork.
10. State the **limitations** of my conclusion honestly without overstating what the evidence proves.

## Practical Deliverable: Security Case Management Toolkit

Today's deliverable adds a small, tested **Security Case Management Toolkit** using synthetic Windows alert data, including:

* A structured **case register** tracking case IDs, status, priority factors, and dispositions.
* Validated **JSON case records** capturing intake metadata, facts vs. hypotheses, evidence links, and triage decisions.
* **Python validation logic and automated `unittest` coverage** checking schema rules, required fields, timestamps, and invalid input handling.
* A concise **analyst handover report** and documented **case-management workflow** ready for peer review.

## Reference Resources

* [NIST SP 800-61 Rev. 3 — Incident Response Recommendations and Considerations](https://csrc.nist.gov/pubs/sp/800/61/r3/final)
* [SANS — SOC & Incident Handling Resources](https://www.sans.org/cyber-security-skills/incident-handling/)
* [Microsoft Learn — Windows Security Auditing Reference (`4624`, `4625`, `4634`, `4672`, `4688`)](https://learn.microsoft.com/en-us/azure/sentinel/windows-security-event-id-reference)
* [Microsoft Learn — Sysmon Events Overview (`Event ID 1`, `Event ID 3`, `Event ID 5`)](https://learn.microsoft.com/en-us/windows/security/operating-system-security/sysmon/sysmon-events)
* [Python Official Documentation — `json` & `unittest`](https://docs.python.org/3/library/json.html)