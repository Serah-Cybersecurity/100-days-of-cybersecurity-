# Competing Hypotheses ? MR-CASE-034-B

## Hypothesis A (Concerning ? Unauthorized Privilege / Account Abuse)
An unauthorized or improperly elevated workflow added `it-support-17` to `Local-Support-Admins` (`MR-D34-EV-001`) and ran `svc-device-update` activity (`MR-D34-EV-002`, `MR-D34-EV-004`, `MR-D34-EV-005`) to fetch an unverified package from `203.0.113.17` (`MR-D34-EV-007`, `MR-D34-EV-008`) and stage `bundle-017.pkg` (`MR-D34-EV-009`) under a verbal change note (`MR-D34-EV-003`) and degraded sensor visibility (`MR-D34-EV-011`).

- **Supporting Evidence:** `MR-D34-EV-001` (local group change), `MR-D34-EV-003` (`unverified_verbal_note` with late arrival), `MR-D34-EV-008` (`192.0.2.17` -> `203.0.113.17:443`), `MR-D34-EV-009` (`unverified_in_log` file), `MR-D34-EV-011` (`degraded_visibility`).
- **Weakening Evidence / Tensions:** `svc-device-update` uses a `service_or_scheduled` logon (`MR-D34-EV-002`) with upgrade-themed binaries (`device-upgrade-runner.exe`, `pkg-fetcher.exe`, `bundle-017.pkg`), and `it-support-17`'s `support-diag.exe` (`MR-D34-EV-006`) is not linked to the `MR-SES-202` network/file chain.
- **Missing Evidence:** Authoritative change ticket approval, file hash/signature verification for `bundle-017.pkg`, destination ownership context for `repo.example.net` / `203.0.113.17`, and complete telemetry during `degraded_visibility`.

## Hypothesis B (Benign ? Planned Workstation Upgrade / Maintenance)
A legitimate workstation upgrade workflow (`CHG-MR-2026-017`) involved `admin-ops-04` granting `it-support-17` local support rights (`MR-D34-EV-001`) while `svc-device-update` executed `device-upgrade-runner.exe` and `pkg-fetcher.exe` (`MR-D34-EV-004`, `MR-D34-EV-005`), connected over HTTPS to `203.0.113.17` (`MR-D34-EV-007`, `MR-D34-EV-008`), and staged `bundle-017.pkg` (`MR-D34-EV-009`), with only informal ticket tracking and agent batching delay (`MR-D34-EV-011`) in the log feed.

- **Supporting Evidence:** `MR-D34-EV-002` (`service_or_scheduled` logon for `svc-device-update`), `MR-D34-EV-003` (`CHG-MR-2026-017` referenced), `MR-D34-EV-004`/`MR-D34-EV-005`/`MR-D34-EV-009` (consistent upgrade naming and `MR-SES-202` session flow).
- **Weakening Evidence / Tensions:** `CHG-MR-2026-017` is explicitly `unverified_verbal_note` and arrived late (`13:26:30Z`), `bundle-017.pkg` has `hash_status: unverified_in_log`, and `MR-D34-EV-011` flags `degraded_visibility`.
- **Missing Evidence:** Confirmed change-control approval record, approved repository allowlist confirmation for `repo.example.net` / `203.0.113.17`, and verified package integrity.

## What Would Change the Conclusion
- **Toward closure as expected:** Authoritative verification of approved `CHG-MR-2026-017` for `MR-WKS-017`, `it-support-17`, and `svc-device-update`, plus confirmed legitimate package hash/repository provenance and clean sensor status.
- **Toward incident response:** Proof that `CHG-MR-2026-017` was unauthorized, `bundle-017.pkg` or `203.0.113.17` is malicious/unauthorized, or `Local-Support-Admins` was abused for unauthorized access or staging.
