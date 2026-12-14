# Investigation Methodology ? Northstar Services (`NS-WKS-032`)

## Purpose
This toolkit supports structured, reproducible triage over synthetic endpoint, DNS, network-flow, identity, and sensor-health records for `NS-WKS-032` (`ASSET-032`) and account `analyst.training` (`USER-032`). It is an educational investigation-support tool, not a commercial EDR, SIEM, malware scanner, or compromise-determination engine.

## Workflow
1. **Safe Ingestion (`load_events.py`):** Read JSONL line by line with line numbers and source file names; quarantine malformed JSON without halting valid records.
2. **Validation & Quarantine (`validate_events.py`):** Check required fields, types, timezone-aware timestamps, IP/port ranges, and source-scoped `event_id` uniqueness; record missing optional fields as correlation gaps rather than hard failures.
3. **Normalisation & Indexing (`normalise_events.py`):** Preserve original timestamps alongside UTC-normalised values and raw provenance; build indexes only for present entity identifiers.
4. **Explainable Correlation (`correlate_events.py`):** Emit structured candidate links with matching fields, time deltas, confidence labels, and limitations.
5. **Timeline & Reporting (`build_timeline.py`, `investigate.py`):** Order events chronologically by `event_time_utc`, flag coverage gaps, and leave maliciousness as `NOT_DETERMINED` when evidence is inconclusive.
