# Endpoint Investigation Report

## 1. Case Information

* **Case reference:** `<e.g., LAB-B-WS-FIN-04>`

* **Analyst:** `<Your name or handle>`

* **Date:** `<YYYY-MM-DD (UTC)>`

* **Dataset:** `<e.g., data/raw/ws_fin_04_events.jsonl (synthetic)>`

* **Host:** `<e.g., WS-FIN-04>`

## 2. Investigation Objective

State the specific question being investigated and whether the available telemetry warrants further investigation or escalation.

## 3. Scope and Evidence

List the exact files, event channels (`Security`, `Sysmon`), time window, and fields present in the evidence. Note clearly that synthetic lab records use simplified fields and documentation IPs.

## 4. Observed Facts

List **only** what the supplied records directly support (exact timestamps, host, channel, event IDs, accounts, source/destination IPs, process names, and parent process names actually present).

## 5. Timeline

| UTC time | Event | Source | Observation | 
| ----- | ----- | ----- | ----- | 
| `<YYYY-MM-DDTHH:MM:SSZ>` | `<Event ID / summary>` | `<Security / Sysmon>` | `<Exact observed values from the record>` | 

## 6. Analysis

Explain how records relate where the data genuinely supports correlation (such as shared host, account, IP address, or process name), without claiming causation from timing alone or inventing missing identifiers like `ProcessGuid` or `LogonId`.

## 7. Alternative Explanations

List plausible benign, administrative, operational, or misconfiguration explanations alongside potential unauthorized or malicious hypotheses that have not been proven or excluded.

## 8. Unknowns and Evidence Gaps

Identify what cannot be determined from the supplied records alone (such as logon type, failure status codes, full executable path, command line, file hashes, `ProcessGuid`, `LogonId`, destination port/DNS/proxy context, account/host role, or change tickets).

## 9. Assessment

State the current assessment and calibrated confidence level, and explain the exact evidence and missing context supporting that confidence level without labeling activity malicious solely based on event IDs, filenames, IPs, or log clearing.

## 10. Recommended Next Steps

List concrete, proportionate, authorized follow-up checks needed to verify or rule out hypotheses before reaching a compromise conclusion.

## 11. Escalation

State whether escalation is recommended (and to whom per incident handling policy), explain why it is proportionate, and confirm no unauthorized disruptive actions are taken.

## 12. Limitations

Describe limitations of the dataset, simplified schema, collection/audit visibility, and prototype analysis tooling.