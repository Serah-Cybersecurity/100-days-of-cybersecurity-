# Day 31 Lab B Design Document ? Case NS-EDR-032

## 1. Purpose and Scope
This document records the engineering choices for the independent endpoint telemetry pipeline (`src/day31/independent_analyser.py`), synthetic dataset (`data/training/day31/independent_endpoint_events.jsonl`), unit tests (`tests/day31/test_independent_analyser.py`), and investigation outputs under `reports/day31/findings/` for simulated case **NS-EDR-032** at **Northstar Services**.

## 2. Dataset Design (`independent_endpoint_events.jsonl`)
- **Record count:** 13 lines total (11 valid synthetic events across two endpoints, 1 duplicate `event_id` record `EVT-032-002`, and 1 malformed JSON line).
- **Endpoints and coverage:** Covers `NS-WKS-032` (Windows) and `NS-SRV-032` (Linux), spanning `process_creation` (parent-child chains `PROC-3201` -> `PROC-3202` -> `PROC-3203` and `PROC-3210` -> `PROC-3211`), `network_connection` (`198.51.100.42:8443` and `203.0.113.55:22`), `file_observation`, and `sensor_health`.
- **Timezone normalization & ordering:** `EVT-032-003` arrives with a `+03:00` offset (`2026-12-01T12:02:30+03:00`) and normalizes to `2026-12-01T09:02:30Z` so it sorts chronologically between `09:01:00Z` and `09:03:00Z`.

## 3. Pipeline Architecture and Design Choices
- **Non-crashing quarantine (`invalid_records.jsonl`):** Malformed JSON, missing/empty required fields, invalid field types, unsupported event types, non-integer/boolean/out-of-range ports, naive or unparseable timestamps, and duplicate event IDs are written to `invalid_records.jsonl` with explicit reason codes rather than halting the run.
- **Deterministic UTC timeline (`independent_timeline.csv`):** Valid records normalize to `YYYY-MM-DDTHH:MM:SSZ` and sort by `(utc_datetime, event_id)`.
- **Human-review triage flag (`needs_human_review`):** Flags outbound network connections, file observations without integrity/AV verdicts, child process lineage, and elevated/scripting/transfer process names for analyst review. This flag is an investigation aid only and never proves maliciousness (`maliciousness_verdict` remains `"not_determined"`).

## 4. Assumptions and Limitations
- All telemetry is synthetic training data (`synthetic_training_data`); no live EDR agent, SIEM, or external threat-intelligence source was queried.
- Missing context?such as full command lines, binary/file hashes, and network byte or DNS/proxy logs?prevents a conclusive maliciousness determination and requires follow-up collection.
