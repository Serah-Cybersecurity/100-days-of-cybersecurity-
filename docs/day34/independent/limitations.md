# Investigation Limitations ? MR-CASE-034-B

- **Synthetic Dataset & Documentation IPs:** All records are synthetic Meridian Retail training data using RFC 5737 documentation IPv4 addresses (`192.0.2.17`, `203.0.113.17`) and placeholder example domain `repo.example.net`.
- **Missing Authoritative Change Record:** `CHG-MR-2026-017` (`MR-D34-EV-003`) reflects only an unverified verbal helpdesk note and arrived late (`13:26:30Z` for a `13:12:00Z` event).
- **Telemetry & Visibility Constraints:** `MR-D34-EV-005` appears twice in `endpoint_events.jsonl`, `MR-D34-EV-007` lacks `session_id`, `bundle-017.pkg` lacks a verified hash in logs, and `edr-agent-mr-017` reports `degraded_visibility` at `13:21:00Z` (`MR-D34-EV-011`).
- **No Containment or Remediation Executed:** No host isolation, account suspension, or file removal was performed during this triage analysis.
