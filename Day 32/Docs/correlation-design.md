# Correlation Design & Relationship Strength

Rather than returning a boolean match or a maliciousness score, `correlate_events.py` produces structured records containing `correlation_id`, `left_event_id`, `right_event_id`, `relationship`, `match_type`, `matching_fields`, `time_window_seconds`, `time_difference_seconds`, `confidence`, and `limitations`.

## Relationships & Caveats
- **Parent-to-Child Process (`process.entity_id == process.parent_entity_id`):** Exact synthetic reference in training data; depends on source accuracy.
- **Process-to-Endpoint Connection (`process.entity_id`):** Exact within endpoint telemetry; does not independently prove network-sensor attribution.
- **Endpoint Connection-to-Network Flow (`source_ip`, `source_port`, `destination_ip`, `destination_port`, `protocol` + time window):** Exact tuple match in the fixture, but tuple matching is not an immutable connection ID and clock/host attribution still requires scrutiny.
- **DNS Answer-to-Network Flow (`dns.answers` contains `destination_ip`, `client_ip` vs `source_ip`, time window):** Approximate correlation; shared IPs, DNS caching, or multiple clients can mislead.
- **Identity Logon-to-Endpoint Event (`host.asset_id`, `user.id`, preceding `event_time_utc`):** Contextual session relationship; does not prove a human initiated every subsequent action.
- **Sensor Heartbeat-to-Sensor Observation (`sensor_id`):** Exact synthetic sensor reference; a single heartbeat does not prove uninterrupted collection.
