# Day 26 Data Dictionary — Windows Incident Triage & Case Management

> **Scope & Privacy Notice:** This schema reference applies strictly to synthetic training case records (`case_NS-2026-026.json` and `case_NS-2026-027.json`) in my local `100-days-of-cybersecurity` repository (`C:\Users\Admin\OneDrive\Documentos\PORTFOLIO\100-days-of-cybersecurity`). No real organization, employee identity, internal hostname, password, token, access key, private IP address, or customer data is used.

## 1. Top-Level Case Schema

Below is the schema reference for structured JSON case records validated by `src/day26/validate_case.py` and exercised in `tests/test_day26_case.py`:

| Field | Type | Meaning |
| --- | --- | --- |
| `case_id` | String | Unique case identifier (for example, `NS-2026-026` or `NS-2026-027`). |
| `title` | String | Short, descriptive summary of the case or alert scenario. |
| `status` | String | Current workflow state controlled by allowed workflow values (such as `Open`). |
| `priority` | String | Learning priority tier (`P1`–`P4`, such as `P3`) based on impact, urgency, scope, and confidence. |
| `created_at_utc` | String | Case creation timestamp formatted as an explicit UTC ISO 8601 string (such as `2026-11-27T02:20:00Z`). |
| `updated_at_utc` | String | Last update timestamp formatted as an explicit UTC ISO 8601 string (such as `2026-11-27T02:25:00Z`). |
| `owner` | String | Assigned analyst identifier (such as `analyst01`). |
| `source` | Object | Alert origin, source system/queue, alert identifier (such as `ALT-NS-2026-027`), and UTC receipt time (`received_at_utc`). |
| `affected_assets` | Array | Systems within the case scope (such as `["NS-WKS-014"]` or `["NS-WKS-022"]`). |
| `evidence` | Array | Evidence references detailing `evidence_id`, description, path, type, UTC collection time, `is_original` boolean flag, and limitations. |
| `observations` | Array | Directly supported statements strictly reflecting what is seen or recorded in the synthetic context. |
| `hypotheses` | Array | Plausible explanations that still need testing, kept separate from direct observations. |
| `findings` | Array | Supported investigation conclusions backed by verified evidence (kept empty `[]` when compromise or conclusions are unproven). |
| `decisions` | Array | Recorded operational decisions including decision, reason, timestamp, and analyst identifier. |
| `next_actions` | Array | Specific, testable follow-up steps for continuing triage or investigation. |
| `limitations` | Array | Evidence, tooling, and investigation constraints—including synthetic data notices and missing telemetry. |

## 2. Supporting Nested Fields & Conventions

While the core table above captures the primary case fields, my Day 26 case records (`case_NS-2026-026.json` and `case_NS-2026-027.json`) also organize contextual entities, escalation status, and evidence metadata cleanly:

* **`entities` (Object):** Groups synthetic identifiers when present in the scenario, such as `accounts` (e.g., `svc_test02`, `analyst01`), `logon_ids` (e.g., `0x8B2`), `process_guids` (e.g., `{TRAINING-PROC-027}`), and documentation `ip_addresses` (e.g., `198.51.100.27`, `192.0.2.44`, `203.0.113.20`).

* **`evidence` Items (Objects):** Each entry (such as `EV-027-001` and `EV-027-002`) tracks `evidence_id`, `description`, `path`, `type`, boolean `is_original` (`true` for original synthetic record, `false` for derived triage/handover note), `collected_at_utc`, and `limitations`.

* **`escalation` (Object):** Records boolean `required` (verified as a true boolean rather than a non-boolean type in unit tests) and `reason` explaining why escalation is or isn't triggered yet.

## 3. Validator Rules & Scope Boundaries (`src/day26/validate_case.py`)

* **Exit Codes:** `0` for valid case files, `1` for schema/semantic validation errors, and `2` for syntax, file I/O, or encoding issues (such as an unexpected UTF-8 BOM in strict parsing).

* **What It Checks:** Top-level JSON object structure, required fields, allowed status/priority values, boolean field types, and explicit UTC ISO 8601 timestamps (rejecting naive or non-UTC timestamps).

* **What It Does Not Check:** Deep nested schema rules across every optional sub-field, chronological ordering between timestamps, cryptographic file hashes, or live environment/access controls.