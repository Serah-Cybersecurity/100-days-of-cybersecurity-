# NS-D33-001 Telemetry Requirements, Data Dictionary & Provenance

## 1. Data Dictionary Summary

| Field | Type | Required? | Source | Use | Limitation |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `event_id` | String | Yes | All sources | Deduplication & candidate trace | Depends on unique source event IDs |
| `event_type` | String | Yes | All sources | Sequence filtering | Requires normalized event naming |
| `event_time` | Timestamp | Yes | All sources | Sequence ordering & 10m window | Clock drift and timezone quality matter |
| `ingestion_time` | Timestamp | Yes in fixture | Collector | Delay analysis | May be unavailable in raw source records |
| `host.asset_id` | String | Yes | Endpoint/identity | Host join | Depends on consistent asset inventory |
| `user.id` | String | Yes | Identity/endpoint | User join | Identity mapping may differ between sources |
| `group.name` | String | Yes for identity | Identity | Target group filter (`Privileged-Operators`) | Group naming/IDs vary across directory platforms |
| `process.entity_id` | String | Yes for process/network | Endpoint | Process join | Vendor-specific in real products |
| `network.destination.ip` | String | Yes for network | Endpoint network | Context & candidate output | IP alone does not establish intent |
| `network.destination.port` | Integer | Yes for network | Endpoint network | Context & candidate output | Port alone does not establish protocol or intent |

## 2. Provenance & Transformations
- **Source values:** Original event fields (`event_id`, raw ISO timestamps, `host.asset_id`, `user.id`, `group.name`, `process.entity_id`, `network.destination.ip`, `network.destination.port`) preserved without mutation.
- **Normalized values:** Timezone-aware timestamps converted into UTC `datetime` objects (`parse_aware_utc`).
- **Derived values:** Elapsed seconds between identity, process, and network `event_time` values (`<= 600s` window check) and ingestion lag (`ingestion_time - event_time`).
- **Detection conclusion:** `REVIEW_CANDIDATE` with investigation state `NOT_DETERMINED` (never an automated malicious verdict).
