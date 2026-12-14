# Architecture

## Purpose

This prototype exists to give me a clear, testable, and reproducible way to parse synthetic JSONL endpoint telemetry, validate required fields and timestamps, count key event IDs and logon outcomes, isolate malformed records into quarantine, and produce JSON summaries and SOC investigation notes.

It covers small-scale local analysis and structured analytical reasoning on synthetic datasets. It is intentionally scoped as a learning prototype rather than a full endpoint monitoring platform.

## Data Flow

1. **Synthetic JSONL records are supplied:** A line-delimited JSON (`.jsonl`) file such as `data/raw/endpoint_events.jsonl` or `data/raw/ws_fin_04_events.jsonl` is provided as input.
2. **Each line is parsed independently:** The file is read line by line with line numbers so a single malformed JSON line does not prevent inspection of adjacent lines.
3. **Records are validated:** Parsed objects are checked to ensure they are dictionaries containing required fields (`timestamp`, `host`, `channel`, `event_id`), valid ISO-8601 timestamps, and integer (non-boolean) `event_id` values.
4. **Valid records are summarised:** Passing events increment `event_id_counts`, `successful_logons` (`4624`), and `failed_logons` (`4625`), and are ordered chronologically into `timeline`.
5. **Invalid records are retained separately:** Malformed JSON lines or schema-invalid records are captured with line numbers and failure reasons rather than silently dropped or crashing the run.
6. **A JSON report is generated:** Summary metrics and sorted timeline entries are written to the target JSON report file (such as `reports/endpoint_summary.json` or `reports/ws_fin_04_summary.json`), ready for analyst review.

## Components

| Component | Responsibility |
|---|---|
| Input reader | Reads JSONL records line by line with line numbers |
| Parser | Converts JSON text into Python objects and handles parse errors per line |
| Validator | Checks required fields, timestamp formats, and expected `event_id` types |
| Analyser | Counts selected event types, tracks logon outcomes, and sorts valid events chronologically |
| Reporter | Writes structured JSON summary output to disk |
| Quarantine handler | Records invalid or malformed entries with line numbers and reasons |

## Trust Boundaries

Input files are treated as **untrusted data**. Malformed syntax, missing fields, unexpected types, or unusual strings inside log fields must never cause crashes or unexpected side effects.

The tool **does not execute data contained in event records**—fields such as `process_name`, `parent_process`, `source_ip`, `destination_ip`, and `message` are treated strictly as inert data attributes.

## Known Limitations

This is a **prototype, not a production SIEM or EDR platform**. It lacks continuous agent ingestion, `ProcessGuid`/`LogonId` correlation, cryptographic file hashing/deduplication, and full Windows/ECS schema normalization.