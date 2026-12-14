# Host & Network Telemetry Reality Notes

## Windows Host (Read-Only PowerShell Checks)
- **Environment:** Windows PowerShell `5.1.26100.9818` on `Windows 10 Pro Education` (Version `2009`, OS Build `26300`)[cite: 15, 20].
- **Logs & Defender:** `Microsoft-Windows-Sysmon/Operational` (`True`) and `Security` (`True`) channels were present; `WinDefend` was `Running` (`Automatic`), and `System` showed routine service/update/kernel events[cite: 15, 20, 21].
- **Caveat:** Present channels and running Defender do not by themselves prove complete endpoint coverage or commercial EDR deployment[cite: 16, 19].

## Linux VM (Parrot OS Read-Only Checks)
- **Environment:** `Parrot Security 7.4 (echo)` (Debian 13.6 base), kernel `7.2.11+parrot7.1-amd64`, session as `user` (`uid=1000`) on `seat0`[cite: 17, 22].
- **Observations & Limits:** `ps` ordered processes by start time, `ss -tunap` showed active sockets (DHCP/NTP), `journalctl` noted non-privileged journal visibility limits unless elevated or in `adm`/`systemd-journal`, `command -v auditctl` was not found, and `systemctl is-active auditd` was `inactive`[cite: 14, 17, 22, 23].
- **Watch-Outs:** Always combine PID, PPID, start time, command, user, and socket context to avoid PID reuse mistakes, and treat keyword `grep` filters over `journalctl` as rough text filters rather than complete audit queries.

## macOS (Conceptual) & Network Sensors (Zeek, Suricata, Wireshark)
- **macOS:** Conceptual comparison only (Unified Logging and Endpoint Security framework) without live macOS hardware testing.
- **Network Formats:** Zeek correlates connection/DNS logs via `uid`; Suricata EVE JSON correlates events via `flow_id`; Wireshark provides deep packet inspection bounded by encryption, vantage point, and capture drops.
