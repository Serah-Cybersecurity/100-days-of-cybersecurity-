# Data Dictionary ? Common Educational Schema (`v1.0`)

## Core Envelope Fields
- `schema_version`: Schema version string (`"1.0"`).
- `source`: Producing simulator/sensor source identifier.
- `event_id`: Source-scoped identifier (e.g., `EDR-032-001`, `DNS-032-001`, `NET-032-001`, `ID-032-001`, `HEALTH-032-001`).
- `event_type`: Supported event category (`process_start`, `endpoint_network_connection`, `dns_answer`, `network_flow`, `user_logon`, `sensor_heartbeat`).
- `event_time` / `ingestion_time`: Source ISO-8601 strings (preserved as `*_original` and normalised to `*_utc`).

## Entity & Provenance Objects
- `host`: `asset_id` and `hostname` (included so asset tracking survives hostname changes/reuse; may be `null` on network flows).
- `user`: `id` and `name` (when available).
- `process`: `entity_id` (synthetic training identifier, not a Windows process GUID), `pid`, `parent_entity_id`, and `name`.
- `network` / `dns` / `session` / `sensor`: Event-specific attributes (`source_ip`, `source_port`, `destination_ip`, `destination_port`, `protocol`, `client_ip`, `resolver_ip`, `query`, `answers`, `session.id`, `sensor_id`, `status`).
- `provenance`: Tracks `record_origin`, `original_event_id`, `source_file`, and `line_number`.
