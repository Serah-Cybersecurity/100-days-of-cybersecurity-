# Day 36 — Part 5: Practical Engineering Verification

## 1. 11-Point Code Inspection Audit (`telemetry_verifier.py`)
- **Expected Input:** Event record dictionary (`dict`) containing common and event-type fields.
- **Produced Output:** Normalized dictionary (`dict`) with preserved fields, `raw_timestamp`, `timestamp_utc`, and `optional_tag`, or a `ValueError` on invalid input.
- **Required Fields:** `event_id`, `timestamp`, `host`, `event_type` (common); `process_pid` for `process`; `src_ip`, `dst_ip`, `dst_port` for `network`.
- **Missing-Field Handling:** Explicit `ValueError` rather than inventing placeholder values.
- **Invalid-Timestamp Handling:** Rejects empty/non-string, malformed, and timezone-naive timestamps (`ValueError`).
- **Raw Evidence Preservation:** Copies input and records `raw_timestamp` alongside `timestamp_utc` without overwriting original fields.
- **Silent Discarding:** Avoided inside `validate_and_normalize`; invalid/duplicate records are surfaced or quarantined explicitly in `process_batch`.
- **Error Reporting:** Descriptive `ValueError` messages and explicit quarantine reasons.
- **Duplicate Handling:** Tracked intentionally via `seen_ids` in `process_batch` and recorded as `duplicate_event_id`.
- **Alternative Event Types:** Supports both `process` and `network` schemas conditionally; rejects unknown `event_type` values.
- **Test Coverage of Failure Conditions:** Covered via `test_telemetry_verifier.py` (valid record, alternative schema, missing mandatory field, naive/malformed timestamps, empty/mixed batch with duplicates and errors).

## 2. Field Categories
- **Mandatory:** `event_id`, `timestamp`, `host`, `event_type`.
- **Conditionally Required:** `process_pid` (`process` events); `src_ip`, `dst_ip`, `dst_port` (`network` events).
- **Optional:** Fields like `optional_tag` that may be absent without invalidating the event.
- **Unavailable by Source/Audit Config:** Fields not emitted by a sensor or disabled audit policy (e.g., command lines when auditing is off).

## 3. Test Execution & Honest Reporting
- Verified `test_telemetry_verifier.py` across happy-path and edge/failure cases, recording actual test outcomes rather than assuming coverage from minimal checks.
