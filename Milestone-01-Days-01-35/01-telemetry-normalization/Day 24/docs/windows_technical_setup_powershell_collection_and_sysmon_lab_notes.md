# Windows Technical Setup, PowerShell Collection, and Sysmon Lab Notes

## Why Environment Setup Comes Before Analysis

When working on Windows endpoint telemetry, the environment setup is half the battle. PowerShell's `Get-WinEvent` cmdlet queries the Windows Event Log service locally on Windows, so my Parrot OS VM cannot pull local Windows event logs directly with `Get-WinEvent`. Keeping clear boundaries between Windows, Parrot OS, and GitHub keeps my workflow clean, safe, and easy to explain.

| Environment | Role | How I Use It | 
| ----- | ----- | ----- | 
| **Windows host** | Primary telemetry & collection | PowerShell inspection, Event Viewer checks, Windows Security logs, optional Sysmon setup/verification, and controlled lab checks | 
| **Parrot OS VM** | Development & documentation | Python endpoint event analyser, synthetic JSONL test fixtures, automated tests, Git commits, and Markdown documentation | 
| **GitHub** | Public code & documentation | Public scripts, tests, and docs only—no private event logs, personal info, credentials/tokens, or sensitive host identifiers | 

## 1. Read-Only Windows Environment Checks

Before running deeper log queries or changing anything, I started with read-only PowerShell checks to understand the system baseline:

```
$PSVersionTable
Get-ComputerInfo | Select-Object WindowsProductName, WindowsVersion, OsArchitecture
whoami
Get-Date


```

Here is what each check tells me:

* **`$PSVersionTable`:** Shows the PowerShell version and edition (for example, Windows PowerShell `5.1` on Desktop edition), which helps me know how cmdlets and XML objects behave.

* **`Get-ComputerInfo`:** Shows the Windows product name, version, and architecture (such as 64-bit), helping me pick the right architecture binary when needed.

* **`whoami`:** Shows the current security context/account running the shell—a quick reminder of whether I am running as a standard user or an elevated administrator.

* **`Get-Date`:** Shows the local system date and time, which helps me keep event timestamps and log windows straight.

Next, I checked the event logs (`Security`, `System`, `Application`) and whether Sysmon was already present:

```
Get-WinEvent -ListLog Security, System, Application |
    Select-Object LogName, IsEnabled, RecordCount, MaximumSizeInBytes

Get-Service -Name Sysmon* -ErrorAction SilentlyContinue
Get-WinEvent -ListLog "Microsoft-Windows-Sysmon/Operational" -ErrorAction SilentlyContinue


```

One practical lesson I hit right away: in a non-elevated PowerShell window, querying or listing the `Security` log can return an unauthorized/access error, whereas running in an **Administrator** PowerShell session on an authorized machine lets me inspect `Security` (`IsEnabled: True`, along with `System` and `Application`). Also, if `Get-Service -Name Sysmon*` or `Get-WinEvent -ListLog "Microsoft-Windows-Sysmon/Operational"` returns nothing before installation, that simply means Sysmon isn't installed or registered yet.

## 2. Inspecting Windows Security Events and Structured XML

To query recent Security events efficiently, I used `-FilterHashtable` so filtering happens during retrieval rather than pulling everything first and filtering afterward:

```
Get-WinEvent -FilterHashtable @{
    LogName = 'Security'
    Id = 4624, 4625, 4688
} -MaxEvents 20 -ErrorAction SilentlyContinue |
    Select-Object TimeCreated, Id, ProviderName, MachineName


```

When no events come back for a given ID or time window, that isn't automatically a broken command—it can mean those events didn't occur recently or the relevant audit policy isn't generating them.

To inspect an event's **structured XML** safely (avoiding a null method error if no matching event is returned):

```
$event = Get-WinEvent -FilterHashtable @{
    LogName = 'Security'
    Id = 4624
} -MaxEvents 1 -ErrorAction SilentlyContinue

if ($null -ne $event) {
    $event.ToXml()
}


```

And to explore XML nodes cleanly in PowerShell:

```
$sample = Get-WinEvent -LogName System -MaxEvents 1
$xml = [xml]$sample.ToXml()
$xml.Event.System
$xml.Event.EventData


```

Why structured XML matters so much: the human-readable `Message` field is a rendered presentation of an event, whereas the XML contains structured elements and named `<Data>` fields that are far more reliable when building parsing or normalisation logic.

## 3. Optional Sysmon Installation and Verification (Authorized Lab Only)

Sysmon is optional for the core Python analyser and synthetic test work—I can complete those using synthetic fixtures and Windows Security logs alone. However, on my own authorized Windows test machine, I downloaded the official Microsoft Sysinternals Sysmon package (System Monitor v15.22), extracted it into a dedicated folder (`C:\Users\Admin\Downloads\Sysmon`), and tested it in an elevated PowerShell window:

```
cd C:\Users\Admin\Downloads\Sysmon
Get-ChildItem
.\Sysmon64.exe -h
.\Sysmon64.exe -accepteula -i


```

After installing, I verified the service and operational log channel and checked recent events:

```
Get-Service -Name Sysmon64 -ErrorAction SilentlyContinue
Get-WinEvent -ListLog "Microsoft-Windows-Sysmon/Operational"
Get-WinEvent -LogName "Microsoft-Windows-Sysmon/Operational" -MaxEvents 10 |
    Select-Object TimeCreated, Id, ProviderName


```

What I observed and need to keep in mind:

* `Sysmon64` and `SysmonDrv` installed and started cleanly, writing to `Microsoft-Windows-Sysmon/Operational` (`Circular` log mode) with recent events such as process creation (`Id 1`) and process termination (`Id 5`).

* With a default Sysmon installation, process creation is logged, while network connection monitoring (`Event ID 3`) is **not** enabled by default in the default configuration—so I shouldn't expect every Sysmon event type to appear out of the box.

* I only do this on a machine I own/am authorized to administer, without touching managed work/school systems or disabling security controls.

## 4. Hardware Resources and Privacy Guardrails

This lab doesn't require extra virtual machines or a heavy enterprise SIEM footprint:

* **CPU & RAM:** Use my existing laptop and existing Parrot OS VM without overloading both at once; I will not increase VM RAM if Windows is already stretched.

* **Storage:** Keep roughly **1 GB** free for project files, lab notes, and screenshots.

* **Tools:** Existing Python 3 and Git setups, plus internet access for official documentation and pushing public code.

* **Privacy & sanitization:** I will keep private event logs, personal information, credentials/tokens, and sensitive host/account details out of public GitHub repositories, and curate/crop screenshots carefully before publishing.

## 5. Portfolio Screenshots Kept for `windows-endpoint-monitoring-lab`

Here is how I organized the authentic screenshots I captured during setup and verification:

| Suggested Filename | What It Shows | Why I Kept It | 
| ----- | ----- | ----- | 
| `01_windows_powershell_environment.png` | `$PSVersionTable`, `Get-ComputerInfo`, `whoami`, and `Get-Date` | Establishes PowerShell version, OS/architecture, user context, and system time | 
| `02_non_admin_security_log_error.png` | Non-elevated `Get-WinEvent -ListLog Security, System, Application` output | Shows real permission/log behavior before elevating to Administrator | 
| `03_sysmon_check_and_empty_security_query.png` | Initial Sysmon check and `4624, 4625, 4688` query with no matches | Shows honest troubleshooting and why empty results happen | 
| `04_admin_event_logs_and_4688_events.png` | Elevated `Get-WinEvent -ListLog` and recent `4688` events | Confirms access to `Security` and real `Microsoft-Windows-Security-Auditing` events | 
| `05_event_xml_inspection.png` | Null-safe check and `$event.ToXml()` output | Shows structured XML inspection rather than relying only on `Message` | 
| `06_parsed_xml_system_eventdata.png` | `[xml]$sample.ToXml()`, `$xml.Event.System`, and `$xml.Event.EventData` | Shows accessing structured XML sections cleanly in PowerShell | 
| `07_sysmon_extracted_files.png` | Extracted Sysmon files (`Eula.txt`, `Sysmon.exe`, `Sysmon64.exe`, `Sysmon64a.exe`) | Shows clean extraction of the official package before running | 
| `08_sysmon64_help_and_directory.png` | `cd` into Sysmon folder, `Get-ChildItem`, and `.\Sysmon64.exe -h` (v15.22) | Proves running from the right directory and checking CLI options | 
| `09_sysmon64_installation.png` | `.\Sysmon64.exe -accepteula -i` installing and starting `Sysmon64`/`SysmonDrv` | Shows verified installation output on an authorized test host | 
| `10_sysmon_service_and_log_channel.png` | `Sysmon64` service (`Running`) and `Microsoft-Windows-Sysmon/Operational` log info | Confirms service status, circular log mode, max size, and record count | 
| `11_sysmon_recent_events_id1_id5.png` | Recent Sysmon events showing `Id 5` and `Id 1` | Confirms live Sysmon telemetry generation after setup | 

## 6. How This Applies in Real Work and Interviews

In SOC, incident response, and detection engineering roles—including at Big Tech and global teams—interviewers look for engineers who verify system state safely, use `-FilterHashtable` and structured XML rather than brittle text parsing, explain why logs or event IDs might be absent, and keep sensitive telemetry out of public codebases.

## 7. What I Must Document and Remember

### What to Document in My Day 24 Notes

* Outputs and observations from my read-only Windows environment checks (`$PSVersionTable`, `Get-ComputerInfo`, `whoami`, `Get-Date`, event log listing, and Sysmon service/channel check).

* What I observed when querying Security events (`4624`, `4625`, `4688`) and inspecting structured XML (`$event.ToXml()` / `[xml]`).

* My Sysmon v15.22 installation and verification notes on an authorized machine—including what events appeared (`Id 1`, `Id 5`) versus what is not enabled by default (such as network connection monitoring `Id 3`).

* My resource/environment notes and confirmation that no sensitive personal data, hostnames, usernames, or raw private logs go into public GitHub files.

### What I Must Remember

* **Run `Get-WinEvent` on Windows**, and keep **Parrot OS** focused on Python, tests, Git, and docs.

* **Never publish private logs, usernames, hostnames, or personal data** to GitHub.

* **Prefer `-FilterHashtable` and structured XML (`ToXml()`)** over pulling everything or parsing human-readable `Message` strings.

* **Empty results or missing Sysmon events aren't always errors**—check audit policy, retention/time window, and Sysmon configuration.

## Reference Resources

* [Microsoft Learn — `Get-WinEvent` PowerShell Documentation](https://learn.microsoft.com/en-us/powershell/module/microsoft.powershell.diagnostics/get-winevent)

* [Microsoft Learn — Sysmon Overview & Downloads](https://learn.microsoft.com/en-us/sysinternals/downloads/sysmon)

* [Microsoft Learn — Understanding Sysmon Events](https://learn.microsoft.com/en-us/windows/security/operating-system-security/sysmon/sysmon-events)

* [Microsoft Learn — Read and Tune Sysmon Events on Windows](https://learn.microsoft.com/en-us/windows/security/operating-system-security/sysmon/read-tune-sysmon-events)