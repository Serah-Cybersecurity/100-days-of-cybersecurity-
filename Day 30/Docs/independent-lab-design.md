# Day 30 Lab B — Independent Identity-Monitoring Design

## 1. Scenario & Investigation Question
- **Organization Context:** Synthetic Northstar Services audit batch (fictional accounts, groups, IPs, and hosts only).
- **Hosts in Scope:** `NS-AUTH-02` and `NS-APP-04`.
- **Investigation Question:** Which account lifecycle, group membership, authentication, and lockout/unlock records require analyst review, where do duplicate `(computer, record_id)` pairs or malformed records appear, and what cannot be concluded from this synthetic log slice alone?

## 2. Schema & Validation Rules
- Required keys: `timestamp`, `computer`, `record_id`, `event_id`, `actor`, `target`, `group`, `source_ip`, `logon_id`, `outcome`, `context_note`.
- `timestamp`: Non-empty ISO-8601 string with explicit timezone offset (`Z` or `±HH:MM`); naive timestamps are rejected and normalized to `YYYY-MM-DDTHH:MM:SSZ` UTC.
- `record_id` and `event_id`: Positive integers (`int`, explicitly rejecting `bool` such as `True`/`False`).
- `outcome`: Must be one of `success`, `failure`, or `informational`.
- Malformed lines or schema violations are quarantined to `invalid_records.jsonl` with `line_number`, `raw_line`, and `errors` without stopping processing of valid lines.

## 3. Review Flagging & Duplicate Detection
- **Contextual / Human Review Flags:** Account lifecycle (`4720`, `4722`, `4725`, `4726`), group membership (`4728`, `4729`, `4732`, `4733`), lockout/unlock (`4740`, `4767`), or records explicitly carrying `context_note` review cues such as `after-hours` or `unscheduled`. Flags indicate triage priority, **not** confirmed malicious intent.
- **Duplicate Detection:** Track `(computer, record_id)` across valid records; if the same `(computer, record_id)` appears more than once, retain visibility in the timeline/summary and record a duplicate-reference finding in `identity_summary.json` rather than silently overwriting or crashing.

## 4. Scope & Limitations
- Synthetic training data only; does not represent live Windows Security XML, Domain Controller replication state, or a confirmed security incident.
