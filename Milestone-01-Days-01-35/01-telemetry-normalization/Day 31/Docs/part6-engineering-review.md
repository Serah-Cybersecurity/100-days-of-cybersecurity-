# Day 31 Part 6 ? Security Engineering & Production Review

## Section 25 ? Guided Implementation Hardening (`analyse_endpoint_telemetry.py`)
- **Normalized UTC export in `write_timeline()`:** Validated records retain a parsed UTC `datetime` (`_parsed_time`) during chronological sorting and export `timestamp_utc` formatted as canonical UTC (`YYYY-MM-DDTHH:MM:SSZ`) rather than leaving raw offset strings (`+03:00`, `-05:00`) in the CSV, while stripping `_parsed_time` after building summaries and process links so no internal helper keys leak into output columns.
- **Boundary & failure test coverage (`tests/day31/test_endpoint_telemetry.py`):**
  1. Positive timezone offset (`+03:00` -> `Z` in `endpoint_timeline.csv`)
  2. Negative timezone offset (`-05:00` -> `Z` in `endpoint_timeline.csv`)
  3. Non-string timestamps (`int`, `bool`, `list`, `None` rejected/quarantined cleanly)
  4. Empty or whitespace-only timestamps (`""`, `"   "` rejected/quarantined)
  5. Malformed JSON lines quarantined with diagnostic reasons while valid lines still process
  6. Duplicate `event_id` values quarantined cleanly
  7. Unexpected field types (`bool`/`str` `destination_port`, out-of-range ports, or non-string string fields rejected/quarantined)

## Section 26 ? 13 Production-Quality Considerations
1. **Reliable ingestion at scale:** Buffered stream/queue ingestion and batching to absorb log spikes without drops.
2. **Authentication and authorisation:** Mutual TLS or strong agent tokens plus least-privilege RBAC/ABAC on APIs and stores.
3. **Encryption in transit and at rest:** TLS over network hops and managed encryption keys with audit logging on stored telemetry.
4. **Data retention and deletion controls:** Tiered lifecycle policies and auditable deletion workflows for compliance and storage cost control.
5. **Tenant separation:** Strict logical or cryptographic isolation by tenant ID across ingestion queues, storage partitions, and queries.
6. **Schema versioning:** Explicit `schema_version` fields and backward-compatible parsing as sensors and exporters evolve.
7. **Monitoring of ingestion failures:** Metrics and alerts on quarantine/parse error rates, dropped events, and dead-letter queues.
8. **Agent-health monitoring:** Heartbeats, gap detection, and alerts for silent/crashed sensors or clock skew.
9. **Backpressure and retry handling:** Bounded queues, `Retry-After` / exponential backoff with jitter, and prioritizing no data loss.
10. **Search and correlation at scale:** Indexed/columnar storage, consistent GUIDs/field names, and time-partitioned queries.
11. **Access auditing:** Immutable audit logs tracking who queried or exported sensitive endpoint records and when.
12. **Privacy and data-governance controls:** PII minimization, field redaction/hashing before export, and purpose limits.
13. **Detection testing and quality measurement:** Version-controlled detection rules tested against sample/attack data with false-positive and coverage tracking.
