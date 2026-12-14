# Data Dictionary

> **Schema Notice:** This document describes **this project's simplified training schema** used in my synthetic JSONL files (`data/raw/endpoint_events.jsonl`, `data/raw/ws_fin_04_events.jsonl`, and `tests/fixtures/out_of_order_events.jsonl`). It is **not** the native Windows Event schema and is **not** full Elastic Common Schema (ECS) compliance.

## Schema Fields

| Field | Type | Meaning | Required |
|---|---|---|---|
| `timestamp` | String | Event timestamp (ISO-8601 string, such as `2026-11-25T09:01:00Z`) | Yes |
| `host` | String | Endpoint or workstation name (such as `WS-TEST-01` or `WS-FIN-04`) | Yes |
| `channel` | String | Event channel or source label (such as `Security` or `Sysmon`) | Yes |
| `event_id` | Integer | Event type identifier (such as `4624`, `4625`, `4688`, `1102`, `1`, `3`) | Yes |
| `username` | String | Account associated with the record, if supplied | No |
| `source_ip` | String | Source IP address associated with the event, if supplied | No |
| `process_name` | String | Process image or executable name, if supplied | No |
| `parent_process` | String | Parent process image name, if supplied | No |
| `destination_ip` | String | Destination IP address associated with network telemetry, if supplied | No |
| `message` | String | Human-readable training description of the event, if supplied | No |

## Notes on Real Windows Telemetry vs. This Simplified Schema

- Real Windows `Security` and `Sysmon` events contain detailed XML `EventData` attributes—as I saw when inspecting a real `4688` event via `ToXml()` in PowerShell (`SubjectUserSid`, `SubjectUserName`, `SubjectDomainName`, `SubjectLogonId`, `NewProcessId`, `NewProcessName`, `CommandLine`, `ParentProcessName`, `MandatoryLabel`)—that are simplified or omitted in these synthetic JSONL records.
- Never assume fields like `CommandLine`, `ProcessGuid`, `LogonId`, file hashes, or ports are present when working with records that do not include them.