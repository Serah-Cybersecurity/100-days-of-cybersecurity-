# Chronological Timeline (Normalized UTC) ? MR-CASE-034-B

1. **13:02:00 UTC** (`ingestion_time: 13:02:02 UTC`) ? `MR-D34-EV-010`: `edr-agent-mr-017` reports `healthy` status on `MR-WKS-017`.
2. **13:05:00 UTC** (`ingestion_time: 13:05:06 UTC`) ? `MR-D34-EV-001`: `admin-ops-04` adds `it-support-17` to `Local-Support-Admins` in session `MR-SES-101`.
3. **13:10:00 UTC** (raw: `2026-12-13T15:10:00+02:00`; `ingestion_time: 13:10:09 UTC`) ? `MR-D34-EV-002`: `svc-device-update` authenticates (`service_or_scheduled`) in session `MR-SES-202`.
4. **13:12:00 UTC** (`ingestion_time: 13:26:30 UTC`) ? `MR-D34-EV-003`: Ticket `CHG-MR-2026-017` recorded with status `unverified_verbal_note`; arrives late (`14m30s` after event time).
5. **13:14:00 UTC** (`ingestion_time: 13:14:04 UTC`) ? `MR-D34-EV-004`: `device-upgrade-runner.exe` (`MR-PROC-501`, PID `5120`) starts under `svc-device-update` (`MR-SES-202`).
6. **13:16:00 UTC** (`ingestion_time: 13:16:05 UTC`) ? `MR-D34-EV-005` (duplicate line in `endpoint_events.jsonl`): `pkg-fetcher.exe` (`MR-PROC-502`, PID `6140`) starts as child of `MR-PROC-501` under `svc-device-update` (`MR-SES-202`). Deduplicated to one logical start event.
7. **13:17:10 UTC** (`ingestion_time: 13:17:14 UTC`) ? `MR-D34-EV-007`: DNS query for `repo.example.net` resolves to `203.0.113.17` (no `session_id` recorded).
8. **13:17:30 UTC** (`ingestion_time: 13:17:35 UTC`) ? `MR-D34-EV-008`: Outbound TCP `443` connection from `192.0.2.17` to `203.0.113.17` linked to `MR-PROC-502` (`MR-SES-202`).
9. **13:19:00 UTC** (`ingestion_time: 13:19:07 UTC`) ? `MR-D34-EV-009`: `MR-PROC-502` creates `C:\ProgramData\MeridianRetail\upgrades\bundle-017.pkg` (`hash_status: unverified_in_log`).
10. **13:21:00 UTC** (`ingestion_time: 13:21:45 UTC`) ? `MR-D34-EV-011`: `edr-agent-mr-017` reports `degraded_visibility` (`Delayed event batching on workstation agent`).
11. **13:24:00 UTC** (`ingestion_time: 13:24:03 UTC`) ? `MR-D34-EV-006`: `support-diag.exe` (`MR-PROC-503`) starts under `it-support-17` (`MR-SES-101`) using numeric PID `6140`.
