# Lab B Telemetry Contract ? Rule NS-D33-B01

## Required Sources & Fields
- **Sources:** Identity audit log, endpoint process-creation log, and endpoint network-connection log.
- **Required fields:** `event_id`, `event_type`, `event_time` (timezone-aware), `host.asset_id`, `user.id`; plus `group.name` on identity events, `process.entity_id` on process/network events, and `network.destination.ip` + `network.destination.port` on network events.
- **Optional / diagnostic fields:** `ingestion_time` (tracked separately from `event_time` for delay analysis), `process.pid`, `process.name`, `host.name`.

## Join Key Strength & Missing Telemetry
- **Strong join keys:** `host.asset_id`, `user.id`, and durable `process.entity_id`.
- **Weak join keys:** Reusable numeric `pid` or process `name` alone (e.g., `pid: 7410` or `ops-runner.exe` shared across distinct `process.entity_id` values).
- **Missing telemetry (`INCONCLUSIVE`):** If a network event lacks `process.entity_id`, process-to-network causality cannot be proven without guessing; treat as incomplete/inconclusive rather than fabricating a join.
- **Sensor health:** Requires active host coverage, enabled event channels, reliable clocks/timezones, and low/observable ingestion latency.
