# Day 35 — Part 4: Cross-Platform Consolidation (Linux Read-Only Triage)

## 1. Read-Only Inspection Observations (Sanitized)
- **System & Environment (`uname -a`, `/etc/os-release`, `python3 --version`):** Recorded kernel/architecture, Parrot OS release details, and Python 3 version.
- **Journal & SSH Logs (`journalctl -n 30 --no-pager`, `journalctl -u ssh --since "today" --no-pager`):** Inspected recent journal entries and today's SSH unit output without interactive paging.
- **Processes, Sockets & Services (`ps -eo pid,ppid,user,lstart,comm --sort=start_time | tail -n 20`, `ss -tunap`, `systemctl --type=service --state=running`):** Reviewed recent process lineage/start times, numeric TCP/UDP sockets, and active systemd services.

## 2. Facts vs. Gaps & Unknowns
- **Observed Facts:** Live host/OS metadata, recent journal/service output, and point-in-time process/socket/service state as returned by read-only commands.
- **Gaps & Unknowns:** Processes that started and exited between snapshots, potential PID reuse, unpermitted or rotated/volatile log entries, and application-layer traffic content/intent not visible in socket state alone.

## 3. Checkpoint Answers (Questions 1–9)
1. **What can a Linux authentication record establish?** Whether an authentication succeeded or failed, the account/service involved, the recorded timestamp, and (when present) source details—bounded by what that specific log records.
2. **Why does a successful authentication not prove the account owner's physical involvement?** Shared or service accounts, SSH keys, remote/forwarded sessions, automation, or credential abuse can authenticate under an account name without proving who physically sat at the keyboard or intended the action.
3. **What can process information establish?** Live or recently listed process attributes—such as `PID`, `PPID`, `USER`, start time (`lstart`), and command/process name (`comm`)—at the moment inspected.
4. **Why is a current process listing not a complete historical execution record?** Processes can start and exit before inspection, PIDs can be reused, and a live `ps` snapshot lacks full historical execution telemetry unless audit or endpoint logging captured it.
5. **What can socket information establish?** Observed listening or active sockets, local/remote IP addresses and ports, socket states, and process associations where permissions allow.
6. **Why does a socket record not prove data exfiltration?** A socket only shows network endpoint/connection state—not application payload, data sensitivity, transfer volume/direction, or whether the traffic was authorized and benign.
7. **How would you investigate missing authentication records?** Check whether the service/unit exists and its exact unit name (`ssh` vs. `sshd`), check log rotation and journal persistence/time window, verify read permissions, and check whether flat log files, another daemon, or external forwarding stores those records.
8. **Why should you not assume Linux telemetry exposes the same fields as Windows telemetry?** Different kernels, audit subsystems, log formats, and daemons expose different fields and availability states—forcing Windows assumptions onto Linux creates false expectations or missed fields.
9. **What investigation principles remain consistent across operating systems?** Validating scope and evidence quality first, normalizing timestamps, separating proven facts from assumptions/unknowns, correlating carefully across sources, considering alternative explanations, separating impact from confidence, and choosing an honest disposition and handoff.
