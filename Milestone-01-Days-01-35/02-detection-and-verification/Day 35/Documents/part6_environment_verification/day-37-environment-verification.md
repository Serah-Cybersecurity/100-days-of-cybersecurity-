# Day 37 — Part 6: Environment and Tool Verification

## 1. Windows Host Baseline (Read-Only)
- **Runtime & CLI Versions:** PowerShell `5.1.26100.10248`, Python `3.14.7`, Git `2.55.0.windows.5`.
- **OS Identity & Build:** `Microsoft Windows 11 Pro Education`, Version `10.0.26300`, Build `26300` (`64-bit`).
- **Services & Event Log Channels:** `WinDefend` (`Running`, `Automatic`), `Sysmon64` (`Running`); `Microsoft-Windows-Sysmon/Operational` (`IsEnabled: True`, `RecordCount: 51075`) and `Windows PowerShell` (`IsEnabled: True`, `RecordCount: 12248`).

## 2. Parrot OS Baseline (Read-Only)
- **System & Tooling:** `Linux parrot 7.2.11+parrot7.1-amd64` (`x86_64`), `Parrot Security 7.4 (echo)`, Python `3.13.5`, Git `2.47.3`.
- **Live State & Logs:** Captured point-in-time process listing (`ps -eo pid,ppid,user,comm --sort=start_time | tail -n 20`), socket snapshot (`ss -tunap`), and latest 20 journal entries (`journalctl -n 20 --no-pager`), noting that live `ps`/`ss` outputs are snapshots rather than full execution or payload history.

## 3. Tool Limitations & Honest Reporting
- **Not Present in Local Lab:** Commercial EDR, central enterprise SIEM, Windows Active Directory domain controller, enterprise identity infrastructure (SSO/IdP), fleet-wide production endpoint telemetry, and enterprise SOAR/ticketing platforms.
- **How Gaps Are Handled:** Validation, correlation, triage, and engineering verification rely on read-only local host checks, synthetic/test data, and explicit documentation of missing enterprise infrastructure rather than overstating lab capabilities.
