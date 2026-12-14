# Architecture

## Purpose

This prototype gives me a clear, testable, and reproducible way in `~/cybersecurity-journey/day-24` to parse synthetic JSONL endpoint telemetry, validate required fields and timestamps, count event IDs and logon events (`4624` and `4625`), sort valid events chronologically into a `timeline`, isolate malformed or invalid records without crashing, and write JSON summary reports.

It covers local learning experiments and investigation exercises on synthetic datasets (`endpoint_events.jsonl`, `ws_fin_04_events.jsonl`, and test fixtures). It is intentionally a prototype rather than a production endpoint monitoring system.

## Data Flow

1. **Synthetic JSONL records are supplied:** A `.jsonl` file (defaulting to `data/raw/endpoint_events.jsonl` or passed via `--input`, such as `data/raw/ws_fin_04_events.jsonl`) is read.
2. **Each line is parsed independently:** The file is read line by line with line numbers so a malformed JSON line does not stop processing of remaining lines.
3. **Records are validated:** Each parsed JSON object is checked for dictionary type, required fields (`timestamp`, `host`, `channel`, `event_id`), parseable ISO-8601 timestamp, and integer (non-boolean) `event_id`.
4. **Valid records are summarised:** Valid records update `event_id_counts`, `successful_logons` (`4624`), and `failed_logons` (`4625`), and are sorted chronologically into `timeline` using parsed UTC `datetime` keys.
5. **Invalid records are retained separately:** Lines that fail JSON decoding or validation are captured with line numbers and failure reasons in `invalid_records` / quarantine output instead of crashing the run.
6. **A JSON report is generated:** Summary statistics and the sorted `timeline` are written to the target JSON report file (such as `reports/endpoint_summary.json` or `reports/ws_fin_04_summary.json`) for review.

## Components

In `src/analyse_events.py`, these responsibilities are currently organized as helper and entry-point functions within the script:

| Component | Responsibility |
|---|---|
| Input reader | Reads JSONL records line by line with line numbers |
| Parser | Converts JSON text into Python objects and catches JSON parse errors per line |
| Validator | Checks required fields, timestamp formats, and integer `event_id` values |
| Analyser | Counts event IDs and logon outcomes (`4624`/`4625`) and sorts valid events chronologically |
| Reporter | Writes JSON summary and timeline output to the report file |
| Quarantine handler | Records invalid or malformed entries with line numbers and failure reasons |

## Trust Boundaries

Input files are treated as **untrusted data**. Malformed JSON lines, missing fields, unexpected types, or arbitrary strings inside event fields must never crash the script or execute code.

The tool **does not execute data contained in event records**—values in `process_name`, `parent_process`, `source_ip`, `destination_ip`, and `message` are handled strictly as data.

## Known Limitations

This is a **prototype, not a production SIEM or EDR platform**. Currently all core logic resides in `src/analyse_events.py` without separate `parser.py` / `validator.py` / `reporting.py` modules, `ProcessGuid` or `LogonId` correlation, raw file hashing/deduplication, or full Windows/ECS schema normalization.