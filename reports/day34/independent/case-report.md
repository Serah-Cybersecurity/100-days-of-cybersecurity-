# Case Report ? MR-CASE-034-B (Meridian Retail)

## Executive Summary
Alert `MR-ALERT-034-B` (`MR-CASE-034-B`) triggered around privileged group/account and workstation activity on `MR-WKS-017` (`MR-ASSET-017`, `192.0.2.17`) during `13:00?14:30 UTC`. After normalizing timestamps, deduplicating `MR-D34-EV-005`, rejecting false PID `6140` reuse between `MR-PROC-502` and `MR-PROC-503`, and accounting for an unverified change reference (`CHG-MR-2026-017`) plus `degraded_visibility` (`MR-D34-EV-011`), the case remains **open as inconclusive** (`KEEP_OPEN_INCONCLUSIVE`) pending external verification.

## Key Findings
- `admin-ops-04` added `it-support-17` to `Local-Support-Admins` at `13:05:00 UTC` (`MR-D34-EV-001`, `MR-SES-101`).
- `svc-device-update` logged in (`MR-D34-EV-002`, `15:10:00+02:00` -> `13:10:00Z`, `MR-SES-202`), launched `device-upgrade-runner.exe` (`MR-D34-EV-004`) and `pkg-fetcher.exe` (`MR-D34-EV-005`), queried `repo.example.net` (`MR-D34-EV-007` -> `203.0.113.17`), connected over TCP `443` (`MR-D34-EV-008`), and created `bundle-017.pkg` (`MR-D34-EV-009`).
- `MR-D34-EV-006` (`support-diag.exe`, `it-support-17`, `MR-SES-101`) shares numeric PID `6140` with `pkg-fetcher.exe` (`MR-PROC-502`) at a different time and session and is not part of the `MR-SES-202` process chain.
- `CHG-MR-2026-017` (`MR-D34-EV-003`) is unverified and arrived late (`13:26:30Z`), while `MR-D34-EV-011` indicates `degraded_visibility` at `13:21:00Z`.
