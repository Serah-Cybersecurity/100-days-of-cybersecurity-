# Windows Endpoint Security Engineering Foundations

## Why Endpoint Security Comes Next in My Roadmap

In earlier labs, I worked with network telemetry (Zeek and Suricata) and SIEM/Sigma workflows. While network logs can prove that a host connected to a remote IP address over a specific port, they rarely tell the whole story on their own. A network sensor generally cannot prove **which local executable** opened that connection, **which parent process** spawned it, **what command-line arguments** were passed, or **which local user account** was active at that exact moment.

**Endpoint telemetry closes that visibility gap.** On Day 24, my goal is not to memorize Windows Event IDs like flashcards. Instead, I am focusing on how to reconstruct what actually happened on a Windows endpoint, determine which evidence directly supports a conclusion, document what remains uncertain, and communicate findings clearly to another security professional.

```text
Endpoint activity
(Users, processes, services, files, logons)
        |
        v
Windows event logging + Sysmon
(Structured records of selected endpoint activity)
        |
        v
Collection and normalisation
(PowerShell, Windows Event Forwarding, SIEM ingestion)
        |
        v
Detection and investigation
(Correlation, baselines, alert triage, evidence review)
        |
        v
Defensible security decision
(Document, escalate, recommend, verify)
```

---

## 1. Continuity Audit: Grounding Where Day 24 Begins

Before jumping into Sysmon and endpoint log analysis, I want to be honest about what my previous work actually proves versus what I still need to build independently today. Treating a guided exercise as if it were production mastery only hides gaps.

| Previous Work | Grounded Status | What It Does Not Yet Prove |
| :--- | :--- | :--- |
| **Networking, IP, DNS, TCP/UDP** | Introduced and practiced | Independent network troubleshooting |
| **Linux administration and processes** | Introduced, with practical exercises | Production Linux administration |
| **Windows fundamentals** | Introduced | Independent Windows administration |
| **Windows Event Logs** | Introduced; common security events discussed | Competent endpoint investigation |
| **Python and JSON/JSONL** | Introduced and used in projects | Maintainable, independently tested engineering |
| **SIEM and log normalisation** | Mini-SIEM project designed | A functioning, tested production-grade pipeline |
| **Suricata and Zeek** | Introduced through network monitoring projects | Independent detection tuning |
| **Threat hunting and correlation** | Integrated investigation concepts introduced | Repeatable investigations with validated evidence |

### Verifying the Five Core Prerequisites

To make sure I have a solid footing before building my endpoint analyser, I reviewed five foundational concepts:

1. **Windows Process vs. Service vs. User Account vs. Event:**
   * **Process:** An active instance of an executable running in memory (for example, `powershell.exe` with a specific Process ID (`PID`), parent process, and command-line arguments).
   * **Service:** A long-running background executable managed by the Windows Service Control Manager (`services.msc`), often starting automatically at boot under identities such as `SYSTEM`, `LocalService`, or `NetworkService`.
   * **User Account:** An identity principal (local user, domain user, or built-in service account) that authenticates and receives access tokens to run processes or interact with system resources.
   * **Event:** A structured, timestamped record written by Windows or an installed driver/agent (such as Sysmon) describing a specific system or security action.
2. **Log Source and Timestamps:** A **log source** (channel or provider) tells me *which subsystem* generated the record (such as `Security` vs. `Microsoft-Windows-Sysmon/Operational`). **Timestamps** (normalized to UTC wherever possible) allow me to sequence events accurately across multiple logs and spot gaps or clock skew.
3. **Reading a JSON Object:** Identifying key-value pairs (`"EventID": 1`), nested dictionaries, strings, integers, and arrays—and accessing fields safely in Python (such as `.get()`) so missing keys do not crash a parser.
4. **Running Python from a Terminal:** Activating a virtual environment when needed, executing scripts and unit tests from the command line, and reading tracebacks cleanly.
5. **Using Git:** Inspecting working tree changes with `git status` and `git diff`, staging files, and creating clean, incremental commits.

---

## 2. Comparing Windows Security Logs, Sysmon, and EDR Telemetry

One of the first things I needed to clarify is how built-in Windows Security logs, Sysmon, and full Endpoint Detection and Response (EDR) tools differ in practice:

| Telemetry Layer | What It Is | Key Strengths | Key Limitations |
| :--- | :--- | :--- | :--- |
| **Windows Security Logs** | Built-in OS auditing (`Security` channel) governed by Windows Audit Policy. | Captures authentication and account activity (`4624` logon, `4625` failed logon, `4740` lockout, `4672` special privileges) and basic process creation (`4688` when enabled). | Command-line logging in `4688` requires explicit policy; lacks cryptographic file hashes, process-to-network correlation, and rich file/DNS hooks out of the box. |
| **Sysmon (System Monitor)** | Microsoft Sysinternals system service and device driver logging to `Microsoft-Windows-Sysmon/Operational`. | Provides deep visibility into process creation (`Event ID 1`) with full command lines, parent process details, and file hashes (`SHA256`/`IMPHASH`), plus network connections (`Event ID 3`), file creation (`Event ID 11`), DNS queries (`Event ID 22`), and registry changes (`12`–`14`). | Purely a visibility/logging sensor—does **not** block threats, generate alerts on its own, or prevent privileged attackers from tampering with it; requires XML filtering (`EventFiltering`) to avoid noise. |
| **EDR (Endpoint Detection & Response)** | Enterprise endpoint agent combining kernel/user-mode sensors, analytics, and response actions. | Combines deep behavioral telemetry (memory, API/ETW hooks, process trees) with real-time alerting, host isolation, and remote response capabilities. | Commercial licensing cost, vendor-specific data schemas, and proprietary detection internals. |

---

## 3. Querying Windows Event Logs with Event Viewer and PowerShell

While **Windows Event Viewer** provides a graphical interface for browsing channels like `Windows Logs > Security` and `Applications and Services Logs > Microsoft > Windows > Sysmon > Operational`, **PowerShell** gives me repeatable, scriptable access for collection and export.

In modern Windows workflows, `Get-WinEvent` is preferred over legacy `Get-EventLog` because it can query both classic logs and modern operational channels while filtering efficiently at the log provider level using `-FilterHashtable`:

```powershell
# Retrieve the 10 most recent Sysmon Process Creation (Event ID 1) events
Get-WinEvent -FilterHashtable @{
    LogName = 'Microsoft-Windows-Sysmon/Operational'
    Id      = 1
} -MaxEvents 10
```

Filtering inside `-FilterHashtable` avoids pulling thousands of irrelevant records over the pipeline before filtering them in memory.

---

## 4. Day 24 Learning Outcomes and Deliverable Plan (`windows-endpoint-monitoring-lab`)

### Target Competencies
By the end of Day 24, my goal is to be able to:
1. Distinguish Windows Security logs, Sysmon telemetry, and EDR telemetry.
2. Retrieve event records using Windows Event Viewer and PowerShell (`Get-WinEvent`).
3. Explain both the purpose and limitations of key Windows Security Event IDs.
4. Explain what Sysmon captures and how its fields support endpoint investigations.
5. Read process-creation logs and interpret parent-child process relationships (`ParentImage` $\rightarrow$ `Image`, `ParentProcessId` $\rightarrow$ `ProcessId`, `CommandLine`).
6. Extract selected event fields into clean, structured JSON/JSONL.
7. Build a small, read-only Python endpoint-event analyser that never mutates source evidence.
8. Test the analyser against synthetic fixtures—including malformed JSON, missing fields, and incomplete inputs.
9. Write a cautious investigation report that separates **verified facts**, **working hypotheses**, and **unknowns / next steps**.
10. Explain how endpoint logs are forwarded into a SIEM (such as Windows Event Forwarding or log forwarder agents).

### Planned Repository Layout (`windows-endpoint-monitoring-lab`)
To keep my work structured like a real engineering project, I will organize `windows-endpoint-monitoring-lab` around five clear pieces:
* **Documented telemetry collection exercise:** Event Viewer and PowerShell `Get-WinEvent` commands/notes for Windows Security and Sysmon logs.
* **Read-only Python endpoint-event analyser:** A clean script that parses structured JSON/JSONL endpoint records, surfaces notable behaviors, and builds an ordered timeline without modifying input files.
* **Synthetic test dataset:** Controlled JSON/JSONL test records covering normal activity, suspicious parent-child chains, missing fields, and malformed inputs.
* **Automated tests:** Unit tests verifying normal matching, edge cases, and graceful error handling on broken inputs.
* **Sample investigation report:** A concise write-up distinguishing facts supported by telemetry from hypotheses and remaining investigative unknowns.

---

## 5. How This Applies in Real Work and Interviews

In SOC Analyst, Incident Response, and Detection Engineering roles—including at Big Tech and global security teams—interviewers routinely test how candidates reason through endpoint logs:
* **Tracing parent-child process chains:** Being able to inspect `ParentImage`, `Image`, `CommandLine`, and user context to spot unusual chains (such as an Office application or browser spawning `cmd.exe` or `powershell.exe`) is a core technical screen skill.
* **Disciplined investigative communication:** Separating what the logs **prove as fact** from what is a **hypothesis** or an **unknown** shows mature analytical judgment and prevents premature or inaccurate escalation.
* **Defensive Python tooling:** Writing small, read-only parsers with automated tests for malformed or incomplete data shows practical engineering habits that translate directly to real-world triage pipelines.

---

## 6. What I Must Document and Remember

### What to Document in My Day 24 Notes / `windows-endpoint-monitoring-lab`
* My **Continuity Audit** and verification of the five prerequisite checks (process vs. service vs. account vs. event, log sources/timestamps, JSON reading, Python execution, Git workflow).
* A clear comparison of **Windows Security Logs**, **Sysmon**, and **EDR** capabilities and limits.
* My target repository structure (`windows-endpoint-monitoring-lab`) and how each component supports the end-to-end endpoint investigation workflow.

### What I Must Remember
* **Endpoint telemetry answers "who and what locally":** Network logs show connections; endpoint logs show the user, process, parent process, and command line behind them.
* **Sysmon is a high-value visibility sensor, not an EDR:** It records rich host activity into `Microsoft-Windows-Sysmon/Operational` when configured properly, but does not block attacks or analyze alerts on its own.
* **Separate facts, hypotheses, and unknowns:** Never state a conclusion as a fact unless the log fields directly prove it.

---

## Reference Resources
* [Microsoft Learn — Sysmon Overview & Command-Line Reference](https://learn.microsoft.com/en-us/sysinternals/downloads/sysmon)
* [Microsoft Learn — Sysmon Built-In Windows Feature Documentation](https://learn.microsoft.com/en-us/windows/security/operating-system-security/sysmon/overview)
* [Microsoft Learn — `Get-WinEvent` PowerShell Documentation](https://learn.microsoft.com/en-us/powershell/module/microsoft.powershell.diagnostics/get-winevent)
* [Microsoft Learn — Creating `Get-WinEvent` Queries with `FilterHashtable`](https://learn.microsoft.com/en-us/powershell/scripting/samples/creating-get-winevent-queries-with-filterhashtable)