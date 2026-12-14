# Day 32 - Investigation Report (Northstar Services / NS-WKS-032)

## 1. Investigation Question
Which records across the available synthetic endpoint, DNS, network-flow, identity, and sensor-health observations for NS-WKS-032 (ASSET-032) and account analyst.training can be linked, how strong are those links, and what remains unknown?

## 2. Scope
- **Organisation:** Northstar Services (educational/synthetic training dataset)
- **Endpoint / Asset:** NS-WKS-032 (`ASSET-032`)
- **Account:** `analyst.training` (`USER-032`)
- **Verdict Stance:** `NOT_DETERMINED` - this educational support tool does not determine compromise or maliciousness.

## 3. Evidence Sources
- `dns_sensor_simulator`
- `endpoint_simulator`
- `identity_simulator`
- `network_sensor_simulator`
- `sensor_health_simulator`

## 4. Data-Quality Notes
- Valid normalised records: **7**
- Quarantined records: **0**
- Original timestamps (`event_time_original`, `ingestion_time_original`) are preserved alongside UTC-normalised fields (`event_time_utc`, `ingestion_time_utc`).

## 5. Timeline
- `2026-12-02T09:55:00Z` | `ID-032-001` | `identity_simulator` | `user_logon` | correlations: `CORR-032-004, CORR-032-005, CORR-032-006`
- `2026-12-02T10:00:00Z` | `EDR-032-001` | `endpoint_simulator` | `process_start` | correlations: `CORR-032-001, CORR-032-004`
- `2026-12-02T10:00:02Z` | `EDR-032-002` | `endpoint_simulator` | `process_start` | correlations: `CORR-032-001, CORR-032-005`
- `2026-12-02T10:00:04Z` | `DNS-032-001` | `dns_sensor_simulator` | `dns_answer` | correlations: `CORR-032-003`
- `2026-12-02T10:00:06Z` | `EDR-032-003` | `endpoint_simulator` | `endpoint_network_connection` | correlations: `CORR-032-002, CORR-032-006`
- `2026-12-02T10:00:07Z` | `NET-032-001` | `network_sensor_simulator` | `network_flow` | correlations: `CORR-032-002, CORR-032-003, CORR-032-007`
- `2026-12-02T10:00:10Z` | `HEALTH-032-001` | `sensor_health_simulator` | `sensor_heartbeat` | correlations: `CORR-032-007`

## 6. Correlation Links and Justifications
- **CORR-032-001** (`EDR-032-001` -> `EDR-032-002`): `parent_process_entity_to_child_process` (`exact_synthetic_entity_reference`, confidence: `supported_but_not_conclusive`, matching fields: `['process.entity_id == process.parent_entity_id']`)
- **CORR-032-002** (`EDR-032-003` -> `NET-032-001`): `endpoint_connection_matches_network_flow` (`exact_tuple_and_bounded_time`, confidence: `supported_but_not_conclusive`, matching fields: `['source_ip', 'source_port', 'destination_ip', 'destination_port', 'protocol']`)
- **CORR-032-003** (`DNS-032-001` -> `NET-032-001`): `dns_answer_matches_network_flow_destination` (`approximate_answer_and_bounded_time`, confidence: `approximate_contextual_only`, matching fields: `['dns.answers', 'network.destination_ip']`)
- **CORR-032-004** (`ID-032-001` -> `EDR-032-001`): `earlier_user_logon_context_for_endpoint_event` (`contextual_asset_user_and_preceding_time`, confidence: `contextual_only`, matching fields: `['host.asset_id', 'user.id']`)
- **CORR-032-005** (`ID-032-001` -> `EDR-032-002`): `earlier_user_logon_context_for_endpoint_event` (`contextual_asset_user_and_preceding_time`, confidence: `contextual_only`, matching fields: `['host.asset_id', 'user.id']`)
- **CORR-032-006** (`ID-032-001` -> `EDR-032-003`): `earlier_user_logon_context_for_endpoint_event` (`contextual_asset_user_and_preceding_time`, confidence: `contextual_only`, matching fields: `['host.asset_id', 'user.id']`)
- **CORR-032-007** (`HEALTH-032-001` -> `NET-032-001`): `sensor_heartbeat_shares_sensor_id` (`exact_synthetic_sensor_reference`, confidence: `supported_but_not_conclusive`, matching fields: `['sensor_id']`)

## 7. Competing Explanations
- Activity may reflect legitimate training/administrative software (`training-app.exe` and `helper-component.exe`) connecting over TLS (`443`) to a resolved service endpoint (`service.example.test` -> `203.0.113.40`).
- Alternatively, an unverified process or script could have initiated unexpected outbound activity; synthetic telemetry alone cannot distinguish benign testing from unauthorised behaviour.

## 8. Evidence Gaps
- Network flow NET-032-001 lacks host.asset_id; host attribution relies on IP/timing context

## 9. Findings
- A chronological sequence from logon (`09:55:00Z`) through `training-app.exe` (`10:00:00Z`), `helper-component.exe` (`10:00:02Z`), DNS resolution (`10:00:04Z`), endpoint connection (`10:00:06Z`), network flow (`10:00:07Z`), and sensor heartbeat (`10:00:10Z`) is observed in the synthetic fixture.
- **Maliciousness verdict:** `NOT_DETERMINED`.

## 10. Confidence and Limitations
- All records are synthetic training fixtures; process entity IDs, asset IDs, and RFC 5737 / RFC 6890 test/example IPs are non-production training values.
- DNS-to-flow correlation is approximate because shared IPs, DNS caching, or multiple clients can create false or coincidental matches.

## 11. Recommended Next Steps
- If investigating a live host rather than a training fixture, collect full command-line/image-hash/parent-chain telemetry, verify DNS client attribution and flow logs, and review analyst/session context before drawing conclusions.
