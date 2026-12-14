# NS-D33-001 Evaluation Report

## 1. Commands Executed (Actual Environment Observations)
- **Evaluator run:** `python src/day33/detection_engine.py data/training/day33/detection_events.jsonl`
  - `Valid records: 6`
  - `Invalid records: 0`
  - `Review candidates: 1`
- **Unit test run:** `python -m unittest discover -s tests/day33 -p "test_*.py" -v`
  - `Ran 4 tests in 0.021s` -> `OK`

## 2. Actual Observed Candidate Output (`reports/day33/findings/detection_results.json`)
- **Candidate ID:** `CAND-001` (`rule_id: "NS-D33-001"`, `severity_label: "MEDIUM_REVIEW_TRAINING"`, `conclusion: "NOT_DETERMINED"`)
- **Source Event IDs:** `["D33-E001", "D33-E002", "D33-E003"]`
- **Elapsed time from identity event:** `360.0` seconds (6 minutes, within the 600-second / 10-minute window)
- **Matched fields:** `host.asset_id = "ASSET-001"`, `user.id = "S-1-5-21-1001"`, `group.name = "Privileged-Operators"`, `process.entity_id = "PROC-001"`, `network.destination.ip = "198.51.100.24"`, `network.destination.port = 443`
- **Non-matching records in fixture:** `D33-E004` + `D33-E005` had no matching network event; `D33-E006` had `user.id = "S-1-5-21-9999"` and `process.entity_id = "PROC-999"` rather than `S-1-5-21-2002` and `PROC-002` despite sharing `ASSET-002` and `pid = 5200`.

## 3. Unit Test Verification Summary (`tests/day33/test_detection_engine.py`)
- `test_boundary_exact_ten_minutes_vs_over_ten_minutes`: passed (`10m0s` matched; `10m01s` did not match).
- `test_malformed_duplicate_and_naive_timestamp_quarantined`: passed (1 valid record kept, 3 invalid/duplicate/naive-timestamp lines quarantined).
- `test_out_of_order_and_non_target_group_excluded`: passed (out-of-order sequence ordered by UTC timestamp; non-target group `Domain-Users` excluded).
- `test_sample_fixture_designed_behavior`: passed (6 valid, 0 invalid, 1 candidate `["D33-E001", "D33-E002", "D33-E003"]`, `NOT_DETERMINED`).

## 4. Limitations, Gaps & Unresolved Questions
- **Synthetic data boundary:** All tested records are synthetic fixtures; passing unit tests does not establish operational precision, recall, or production readiness.
- **Missing operational context:** No change-ticket status, binary signing/hash data, network/TLS metadata, or sensor-health telemetry is evaluated by the script.
- **Unresolved review question:** Before proposing `NS-D33-001` beyond a local test candidate, how should missing `user.id` on network records or delayed/out-of-ingestion-window events be handled?

## 5. Section 7 Test Matrix (`T01`?`T10`)

| Test ID | Scenario | Expected | Actual | Status | Explanation |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `T01` | Complete positive sequence | Match | `<record observed output>` | `<Pass/Fail after run>` | Identity -> process -> network on same asset, user, and `process.entity_id` within 10m |
| `T02` | Missing network event | No match | `<record observed output>` | `<Pass/Fail after run>` | Incomplete sequence does not generate a candidate |
| `T03` | Different user | No match | `<record observed output>` | `<Pass/Fail after run>` | Mismatched `user.id` breaks correlation |
| `T04` | Different asset | No match | `<record observed output>` | `<Pass/Fail after run>` | Mismatched `host.asset_id` breaks correlation |
| `T05` | Different process entity | No match | `<record observed output>` | `<Pass/Fail after run>` | Different `process.entity_id` rejected even with matching name/PID lookalike |
| `T06` | Exactly 10 minutes | Match | `<record observed output>` | `<Pass/Fail after run>` | Inclusive upper bound (`+600s`) matches |
| `T07` | 10 minutes + 1 second | No match | `<record observed output>` | `<Pass/Fail after run>` | Outside 10m window (`+601s`) does not match |
| `T08` | Missing timezone | Reject record | `<record observed output>` | `<Pass/Fail after run>` | Naive timestamp without offset/`Z` is quarantined |
| `T09` | Duplicate event ID | Reject duplicate | `<record observed output>` | `<Pass/Fail after run>` | Repeated `event_id` is quarantined after first occurrence |
| `T10` | Late ingestion | Match by event time | `<record observed output>` | `<Pass/Fail after run>` | Window uses `event_time` (`+480s`), not delayed `ingestion_time` |

## 6. Insufficient Telemetry Note (`INCONCLUSIVE`)
- **Evaluation status:** `INCONCLUSIVE` (when required process instance correlation context is missing).
- **Reason:** A network event without `process.entity_id` cannot be reliably tied to a specific process instance.
- **Impact:** Process-to-network causality cannot be proven without guessing or fabricating a join.
- **Next step:** Check whether the telemetry source can emit a durable process instance identifier or whether an alternative, defensible correlation method exists.
