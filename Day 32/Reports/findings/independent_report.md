# Day 32 Lab B ? Independent Investigation Report (NS-WKS-104 / NS-WKS-109)

## 1. Source Selection and Investigative Scope
- **Dataset:** Synthetic Lab B fixture under `data/training/day32/independent/` (endpoint, DNS, network-flow, identity, and sensor-health records).
- **Endpoints in Scope:** `NS-WKS-104` (`ASSET-104`, `192.0.2.104`) and `NS-WKS-109` (`ASSET-109`, `192.0.2.109`).
- **Accounts in Scope:** `ops.eng1` (`USER-104`) and `qa.runner` (`USER-109`).
- **Verdict Stance:** `NOT_DETERMINED` (defensible investigative triage only; does not determine maliciousness or compromise).

## 2. Schema Validation, Quarantine, and Provenance
- Valid normalised records: **12**
- Quarantined records: **2** (captures malformed JSON and duplicate `event_id` within `endpoint_simulator`).
- Original timestamps (`event_time_original`, `ingestion_time_original`) and source provenance (`source_file`, `line_number`) are preserved alongside UTC-normalised values.

## 3. Time Handling and Chronological Timeline
- Converts timezone-aware timestamps (including `+02:00` and `Z`) to UTC and sorts out-of-order inputs chronologically by `event_time_utc`.
- Separates `event_time_utc` from `ingestion_time_utc` so delayed ingestion (`AUTH-104-001`, `PROC-104-011`, `FLOW-204-001`) is visible without distorting event order.
- `2026-12-04T08:00:00Z` (ingested `2026-12-04T08:18:45Z`) | `AUTH-104-001` | `ASSET-104` | `user_logon` | correlations: `CORR-032-008, CORR-032-009, CORR-032-010`
- `2026-12-04T08:05:00Z` (ingested `2026-12-04T08:05:03Z`) | `PROC-104-010` | `ASSET-104` | `process_start` | correlations: `CORR-032-001, CORR-032-008`
- `2026-12-04T08:05:02Z` (ingested `2026-12-04T08:19:10Z`) | `PROC-104-011` | `ASSET-104` | `process_start` | correlations: `CORR-032-001, CORR-032-009`
- `2026-12-04T08:05:03Z` (ingested `2026-12-04T08:05:04Z`) | `DNS-104-001` | `ASSET-104` | `dns_answer` | correlations: `CORR-032-004`
- `2026-12-04T08:05:05Z` (ingested `2026-12-04T08:05:07Z`) | `CONN-104-020` | `ASSET-104` | `endpoint_network_connection` | correlations: `CORR-032-002, CORR-032-010`
- `2026-12-04T08:05:06Z` (ingested `2026-12-04T08:17:30Z`) | `FLOW-204-001` | `None` | `network_flow` | correlations: `CORR-032-002, CORR-032-004, CORR-032-011`
- `2026-12-04T08:15:00Z` (ingested `2026-12-04T08:15:02Z`) | `AUTH-104-002` | `ASSET-109` | `user_logon` | correlations: `CORR-032-006, CORR-032-007`
- `2026-12-04T08:16:00Z` (ingested `2026-12-04T08:16:02Z`) | `PROC-109-030` | `ASSET-109` | `process_start` | correlations: `CORR-032-006`
- `2026-12-04T08:16:01Z` (ingested `2026-12-04T08:16:02Z`) | `DNS-109-002` | `ASSET-109` | `dns_answer` | correlations: `CORR-032-005`
- `2026-12-04T08:16:03Z` (ingested `2026-12-04T08:16:04Z`) | `CONN-109-031` | `ASSET-109` | `endpoint_network_connection` | correlations: `CORR-032-003, CORR-032-007`
- `2026-12-04T08:16:04Z` (ingested `2026-12-04T08:16:06Z`) | `FLOW-209-002` | `None` | `network_flow` | correlations: `CORR-032-003, CORR-032-005, CORR-032-012`
- `2026-12-04T08:18:00Z` (ingested `2026-12-04T08:18:01Z`) | `HB-FLOW-001` | `ASSET-104` | `sensor_heartbeat` | correlations: `CORR-032-011, CORR-032-012`

## 4. Entity Resolution and Ambiguities (PID Reuse & Shared IP)
- **PID Reuse (`pid: 5400`):** Used by `build-runner.exe` (`PENT-104-PARENT` on `ASSET-104` at `08:05:00Z`) and later by `test-harness.exe` (`PENT-109-REUSED5400` on `ASSET-109` at `08:16:00Z`). Kept distinct via `process.entity_id`, `host.asset_id`, and timestamp.
- **Shared Destination IP (`198.51.100.77:443`):** Appears in flows from both `192.0.2.104` (`FLOW-204-001`) and `192.0.2.109` (`FLOW-209-002`) and in two separate DNS answers (`repo.qa.example.test` and `metrics.qa.example.test`).
- **Missing Flow Attribution:** Network flow records omit `host.asset_id` and `process`, so host attribution relies on IP/port/timing context rather than an explicit sensor host tag.

## 5. Correlation Links and Eight-Question Defence
- **CORR-032-001** (`PROC-104-010` -> `PROC-104-011`): `parent_process_entity_to_child_process` (`exact_synthetic_entity_reference`, confidence: `supported_but_not_conclusive`)
- **CORR-032-002** (`CONN-104-020` -> `FLOW-204-001`): `endpoint_connection_matches_network_flow` (`exact_tuple_and_bounded_time`, confidence: `supported_but_not_conclusive`)
- **CORR-032-003** (`CONN-109-031` -> `FLOW-209-002`): `endpoint_connection_matches_network_flow` (`exact_tuple_and_bounded_time`, confidence: `supported_but_not_conclusive`)
- **CORR-032-004** (`DNS-104-001` -> `FLOW-204-001`): `dns_answer_matches_network_flow_destination` (`approximate_answer_and_bounded_time`, confidence: `approximate_contextual_only`)
- **CORR-032-005** (`DNS-109-002` -> `FLOW-209-002`): `dns_answer_matches_network_flow_destination` (`approximate_answer_and_bounded_time`, confidence: `approximate_contextual_only`)
- **CORR-032-006** (`AUTH-104-002` -> `PROC-109-030`): `earlier_user_logon_context_for_endpoint_event` (`contextual_asset_user_and_preceding_time`, confidence: `contextual_only`)
- **CORR-032-007** (`AUTH-104-002` -> `CONN-109-031`): `earlier_user_logon_context_for_endpoint_event` (`contextual_asset_user_and_preceding_time`, confidence: `contextual_only`)
- **CORR-032-008** (`AUTH-104-001` -> `PROC-104-010`): `earlier_user_logon_context_for_endpoint_event` (`contextual_asset_user_and_preceding_time`, confidence: `contextual_only`)
- **CORR-032-009** (`AUTH-104-001` -> `PROC-104-011`): `earlier_user_logon_context_for_endpoint_event` (`contextual_asset_user_and_preceding_time`, confidence: `contextual_only`)
- **CORR-032-010** (`AUTH-104-001` -> `CONN-104-020`): `earlier_user_logon_context_for_endpoint_event` (`contextual_asset_user_and_preceding_time`, confidence: `contextual_only`)
- **CORR-032-011** (`HB-FLOW-001` -> `FLOW-204-001`): `sensor_heartbeat_shares_sensor_id` (`exact_synthetic_sensor_reference`, confidence: `supported_but_not_conclusive`)
- **CORR-032-012** (`HB-FLOW-001` -> `FLOW-209-002`): `sensor_heartbeat_shares_sensor_id` (`exact_synthetic_sensor_reference`, confidence: `supported_but_not_conclusive`)

## 6. Plausible Benign Explanation, Missing Evidence, and Next Steps
- **Plausible Benign Explanation:** `ops.eng1` running `build-runner.exe` -> `artifact-uploader.exe` to `repo.qa.example.test` (`198.51.100.77:443`) and `qa.runner` running `test-harness.exe` to `198.51.100.77:443` can reflect routine build/QA/telemetry activity sharing a test/staging endpoint IP.
- **Evidence Gaps:**
  - Network flow FLOW-204-001 lacks host.asset_id; host attribution relies on IP/timing context
  - Network flow FLOW-209-002 lacks host.asset_id; host attribution relies on IP/timing context
- **What Would Change the Conclusion:** Full command-line/code-signing/parent-chain audit logs, authoritative DNS/TLS server logs showing distinct virtual hosts or unexpected payloads, and verified host-to-IP DHCP/ARP mappings.
