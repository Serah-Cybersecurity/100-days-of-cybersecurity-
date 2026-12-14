# Case Brief ? MR-CASE-034-B (Meridian Retail)

- **Case ID / Alert ID:** `MR-CASE-034-B` / `MR-ALERT-034-B`
- **Target Asset & Host:** `MR-ASSET-017` / `MR-WKS-017` (`192.0.2.17`)
- **Identities Observed:** `it-support-17`, `admin-ops-04`, `svc-device-update`
- **Investigation Window:** `2026-12-13 13:00?14:30 UTC`
- **Alert Validation (Task A):** Alert `MR-ALERT-034-B` flags valid account privilege/group activity followed by workstation execution and network activity (`T1078` / `T1078.003`). Referenced evidence IDs (`MR-D34-EV-001`, `MR-D34-EV-002`, `MR-D34-EV-005`, `MR-D34-EV-007`, `MR-D34-EV-009`) exist in the synthetic streams and justify scoping and investigation, but change approval (`CHG-MR-2026-017`) remains unverified.
- **Scope (Task B):**
  1. **Asset:** `MR-ASSET-017` / `MR-WKS-017` (`192.0.2.17`).
  2. **Users:** `it-support-17` (local group addition target and later diagnostic process), `admin-ops-04` (actor adding `it-support-17` to `Local-Support-Admins`), and `svc-device-update` (service authentication, updater/fetcher processes, and file creation).
  3. **Sessions:** `MR-SES-101` (`it-support-17`) and `MR-SES-202` (`svc-device-update`); DNS record `MR-D34-EV-007` lacks an explicit `session_id` field.
  4. **Processes:** `MR-PROC-501` (`device-upgrade-runner.exe`, PID `5120`), `MR-PROC-502` (`pkg-fetcher.exe`, PID `6140` in `MR-SES-202`), and `MR-PROC-503` (`support-diag.exe`, PID `6140` in `MR-SES-101`). PID `6140` is reused across sessions/processes and is not treated as a single continuous process lineage.
  5. **Time Range:** `13:00?14:30 UTC` on `2026-12-13` (all event times fall within this window; late ingestion for `MR-D34-EV-003` arrives 14m30s after its event time).
  6. **Related Alerts:** Only `MR-ALERT-034-B` is present in this dataset; no adjacent alerts are recorded.
  7. **Relevant Sources:** Identity, endpoint process, network, file, and sensor-health logs; authoritative change-management records are external and not yet verified in SOC logs.
