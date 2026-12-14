# Evidence Inventory & Provenance ? MR-CASE-034-B

| Record ID | Stream | Raw `event_time` | UTC `event_time` | `ingestion_time` (UTC) | Key Fields & Notes |
| --- | --- | --- | --- | --- | --- |
| `MR-D34-EV-010` | `sensor_health.jsonl` | `2026-12-13T13:02:00Z` | `13:02:00Z` | `13:02:02Z` | Baseline `healthy` heartbeat on `edr-agent-mr-017` |
| `MR-D34-EV-001` | `identity_events.jsonl` | `2026-12-13T13:05:00Z` | `13:05:00Z` | `13:05:06Z` | `admin-ops-04` added `it-support-17` to `Local-Support-Admins` (`MR-SES-101`) |
| `MR-D34-EV-002` | `identity_events.jsonl` | `2026-12-13T15:10:00+02:00` | `13:10:00Z` | `13:10:09Z` | Non-UTC `+02:00` offset normalizes to `13:10:00Z`; `svc-device-update` (`MR-SES-202`) |
| `MR-D34-EV-003` | `identity_events.jsonl` | `2026-12-13T13:12:00Z` | `13:12:00Z` | `13:26:30Z` | `CHG-MR-2026-017` (`unverified_verbal_note`); late ingestion (+14m30s) |
| `MR-D34-EV-004` | `endpoint_events.jsonl` | `2026-12-13T13:14:00Z` | `13:14:00Z` | `13:14:04Z` | `device-upgrade-runner.exe` (`MR-PROC-501`, PID `5120`, `svc-device-update`, `MR-SES-202`) |
| `MR-D34-EV-005` | `endpoint_events.jsonl` | `2026-12-13T13:16:00Z` | `13:16:00Z` | `13:16:05Z` | `pkg-fetcher.exe` (`MR-PROC-502`, PID `6140`, child of `MR-PROC-501`); **appears twice** |
| `MR-D34-EV-007` | `network_events.jsonl` | `2026-12-13T13:17:10Z` | `13:17:10Z` | `13:17:14Z` | DNS query `repo.example.net` -> `203.0.113.17` (no `session_id`) |
| `MR-D34-EV-008` | `network_events.jsonl` | `2026-12-13T13:17:30Z` | `13:17:30Z` | `13:17:35Z` | TCP `443` from `192.0.2.17` to `203.0.113.17` (`MR-PROC-502`, `MR-SES-202`) |
| `MR-D34-EV-009` | `file_events.jsonl` | `2026-12-13T13:19:00Z` | `13:19:00Z` | `13:19:07Z` | Created `C:\ProgramData\MeridianRetail\upgrades\bundle-017.pkg` (`MR-PROC-502`) |
| `MR-D34-EV-011` | `sensor_health.jsonl` | `2026-12-13T13:21:00Z` | `13:21:00Z` | `13:21:45Z` | `degraded_visibility` warning on `edr-agent-mr-017` |
| `MR-D34-EV-006` | `endpoint_events.jsonl` | `2026-12-13T13:24:00Z` | `13:24:00Z` | `13:24:03Z` | `support-diag.exe` (`MR-PROC-503`, reuses PID `6140`, `it-support-17`, `MR-SES-101`) |
