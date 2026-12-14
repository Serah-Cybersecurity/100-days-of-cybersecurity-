# Endpoint Investigation Report

## 1. Case Information

- **Case reference:** `<e.g., LABB-WS-FIN-04-001>`
- **Analyst:** `<Your name or analyst handle>`
- **Date:** `<YYYY-MM-DD (UTC)>`
- **Dataset:** `<e.g., data/raw/ws_fin_04_events.jsonl (synthetic)>`
- **Host:** `<e.g., WS-FIN-04>`

## 2. Investigation Objective

State clearly what question this investigation is trying to answer and whether the available records justify further escalation or follow-up verification.

## 3. Scope and Evidence

List the exact log files, event channels, time window, and fields examined. Note whether the data is synthetic or from a local lab export, and explicitly avoid inventing fields that are absent.

## 4. Observed Facts

State **only** what the supplied records directly support (exact timestamps, host, channel, event IDs, accounts, IPs, process names, and parent names present in the evidence).

## 5. Timeline

| UTC time | Event | Source | Observation |
|---|---|---|---|
| `<YYYY-MM-DDTHH:MM:SSZ>` | `<Event ID / name>` | `<Security / Sysmon>` | `<Exact observed fields and details>` |

## 6. Analysis

Explain how records relate where the data genuinely supports correlation (for example, shared host, account, IP, or process name), and note where correlation is limited because identifiers like `ProcessGuid` or `LogonId` are missing.

## 7. Alternative Explanations

List plausible benign, administrative, operational, or misconfiguration explanations alongside suspicious/malicious hypotheses that have not yet been ruled out.

## 8. Unknowns and Evidence Gaps

Identify what cannot be established from the current records (for example, logon types, failure status codes, full executable paths, command lines, file hashes, process GUIDs, ports/DNS/proxy context, user/host baseline, or maintenance tickets).

## 9. Assessment

State the current assessment and calibrated confidence level (e.g., Low, Low-to-Moderate, Moderate). Explain the exact evidence and gaps behind that confidence level without labeling activity malicious based solely on event IDs, filenames, IPs, or log clearing.

## 10. Recommended Next Steps

List concrete, proportionate, authorized follow-up checks (such as checking full endpoint/network/identity logs, verifying asset/user context, or checking change/maintenance records) before making a final compromise determination.

## 11. Escalation

State clearly whether escalation is recommended (and to whom, per incident handling policy), why it is proportionate to the observed sequence and unknowns, and confirm no unauthorized disruptive actions are taken.

## 12. Limitations

Describe limitations of the dataset, schema, collection coverage, and tooling used in the analysis.