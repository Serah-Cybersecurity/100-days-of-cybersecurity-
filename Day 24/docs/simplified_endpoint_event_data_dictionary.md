# Data Dictionary

> **Schema Notice:** This document describes **this project's simplified training schema** used for synthetic JSONL labs and unit tests. It is **not** the native Windows Event XML schema and is **not** full Elastic Common Schema (ECS) compliance.

## Schema Fields

| Field | Type | Meaning | Required |
|---|---|---|---|
| `timestamp` | String | Event timestamp (ISO-8601 format, e.g., `2026-11-25T09:01:00Z`) | Yes |
| `host` | String | Endpoint or workstation name (e.g., `WS-FIN-04`) | Yes |
| `channel` | String | Event channel or source label (e.g., `Security`, `Sysmon`) | Yes |
| `event_id` | Integer | Event type identifier (e.g., `4624`, `4625`, `4688`, `1102`, `1`, `3`) | Yes |
| `username` | String | Account associated with the record, if supplied | No |
| `source_ip` | String | Source IP address associated with the event, if supplied | No |
| `process_name` | String | Process image or executable name, if supplied | No |
| `parent_process` | String | Parent process image name, if supplied | No |
| `destination_ip` | String | Destination IP address associated with network telemetry, if supplied | No |
| `message` | String | Human-readable training description of the synthetic event, if supplied | No |

## Important Notes on Schema Fidelity

- Real Windows `Security` and `Sysmon` events include detailed XML `EventData` attributes (`SubjectUserSid`, `TargetLogonId`, `LogonType`, `CommandLine`, `Hashes`, `ProcessGuid`, `ParentProcessGuid`, ports, and status codes) that are intentionally simplified or omitted in these synthetic training records.
- Never assume fields such as `ProcessGuid`, `LogonId`, hashes, or command lines exist unless they are explicitly present in the inspected telemetry.