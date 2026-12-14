# Windows Endpoint Setup, PowerShell Queries, and Sysmon Lab Notes

## Why Telemetry Collection Runs on Windows While Development Lives in Parrot OS

As I move into **Day 24 — Windows Endpoint Security Engineering**, I need to keep a clean separation between where I collect Windows telemetry and where I build my analysis code, tests, and documentation. Because `Get-WinEvent` queries Windows event channels and providers locally on a Windows host, I run PowerShell inspection and log checks directly on Windows, while keeping my Parrot OS VM focused on Python development, synthetic test data, automated tests, Git commits, and Markdown documentation.

| Environment | Role in Day 24 | What I Do Here | 
| ----- | ----- | ----- | 
| **Windows host** | **Primary (Telemetry & Collection)** | Run PowerShell checks (`Get-WinEvent`, `$event.ToXml()`, `[xml]`), inspect event logs, and (on my authorized machine) install and verify Sysmon. | 
| **Parrot OS VM** | **Development (Analysis, Tests & Docs)** | Write the read-only Python endpoint analyser, build synthetic JSONL fixtures, run automated tests, manage Git commits, and write documentation. | 
| **GitHub** | **Public Portfolio (Code & Docs Only)** | Share clean code, documentation, and curated screenshots—never private event logs, personal identifiers, hostnames, or raw sensitive data. | 

## 1. Read-Only Windows Environment Validation

Before touching any logs or installing tools, I started in Windows PowerShell with basic read-only system and identity checks:

* **`$PSVersionTable`:** Confirmed I am running Windows PowerShell Desktop version `5.1.26100.9818` (`BuildVersion` `10.0.26100.9818`, `CLRVersion` `4.0.30319.42000`).

* **`Get-ComputerInfo | Select-Object WindowsProductName, WindowsVersion, OsArchitecture`:** Showed `Windows 10 Pro Education`, version `2009`, `64-bit`.

* **`whoami`:** Returned `my-baby\admin` in my initial prompt.

* **`Get-Date`:** Showed local time `Wednesday, November 25, 2026 10:19:35 PM`.

Next, I checked the event logs (`Security`, `System`, `Application`) and Sysmon presence in a non-elevated PowerShell window:

```
Get-WinEvent -ListLog Security, System, Application |
    Select-Object LogName, IsEnabled, RecordCount, MaximumSizeInBytes
Get-Service -Name Sysmon* -ErrorAction SilentlyContinue
Get-WinEvent -ListLog "Microsoft-Windows-Sysmon/Operational" -ErrorAction SilentlyContinue


```

### What Happened in the Non-Elevated Prompt vs. Administrator PowerShell

* In the **non-elevated** PowerShell window, querying `Security` returned an unauthorized/not-found error on `Security`, while `System` (`IsEnabled: True`, `RecordCount: 38180`, `MaximumSizeInBytes: 20971520`) and `Application` (`IsEnabled: True`, `RecordCount: 34734`, `MaximumSizeInBytes: 20971520`) came back cleanly. Checking `Sysmon*` and `"Microsoft-Windows-Sysmon/Operational"` returned nothing because Sysmon was not installed yet.

* When I opened **Administrator: Windows PowerShell** (`C:\WINDOWS\system32`) on my authorized machine and ran `Get-WinEvent -ListLog Security, System, Application` again, `Security` appeared alongside `System` and `Application` (`IsEnabled: True`, `RecordCount: 20761`, `MaximumSizeInBytes: 20971520`).

## 2. Querying Security Events and Inspecting Structured XML

In my initial non-elevated query for `Security` events with IDs `4624, 4625, 4688` (`-MaxEvents 20`), no matching events were returned—which reminded me that empty results or access errors aren't automatically a broken script; permissions, audit policy, retention windows, or lack of recent matching activity can all play a role.

Once elevated in Administrator PowerShell, querying `-FilterHashtable @{ LogName = 'Security'; Id = 4624, 4625, 4688 } -MaxEvents 20` returned recent `Event ID 4688` (process creation) records from provider `Microsoft-Windows-Security-Auditing` (`MachineName: My-Baby`).

### Why I Prefer Structured XML Over Free-Text `Message` Parsing

When inspecting a single event (`$event.ToXml()`), I first hit a null-method error (`You cannot call a method on a null-valued expression`) when `$event` had no matching result—so I wrapped the check with a null guard (`if ($null -ne $event) { $event.ToXml() }`) and also tested inspecting a `System` event (`$sample = Get-WinEvent -LogName System -MaxEvents 1`):

```
<Event xmlns='http://schemas.microsoft.com/win/2004/08/events/event'>
  <System>...</System>
  <EventData>...</EventData>
</Event>


```

By casting `$xml = [xml]$sample.ToXml()`, I could inspect structured sections directly:

* **`$xml.Event.System`:** Exposed structured metadata such as `EventID`, `Version`, `Level`, `Task`, `Opcode`, `Keywords`, `EventRecordID`, `Channel`, and `Computer`.

* **`$xml.Event.EventData`:** Exposed named `<Data>` fields (for example, `HiveNameLength`, `HiveName`, `KeysUpdated`, `DirtyPages` on the `System` sample event, and named `<Data Name="...">` attributes on `Security` events).

Using structured XML fields instead of scraping human-readable `Message` strings is much cleaner and less brittle because `Message` is just a formatted presentation string.

## 3. Optional Sysmon Installation and Verification (Authorized Lab Machine Only)

Since I am working on my own Windows lab machine with administrative rights, I downloaded Sysmon from Microsoft's official Sysinternals source, extracted the archive into `C:\Users\Admin\Downloads\Sysmon` (`Eula.txt`, `Sysmon.exe`, `Sysmon64.exe`, `Sysmon64a.exe`), checked usage with `.\Sysmon64.exe -h` (**System Monitor v15.22**), and installed it with the documented default command:

```
cd C:\Users\Admin\Downloads\Sysmon
.\Sysmon64.exe -accepteula -i


```

### Verification and What Was Present vs. Default Configuration Limits

* **Service & Log Channel Check:** `Get-Service -Name Sysmon64` confirmed status **`Running`**, and `Get-WinEvent -ListLog "Microsoft-Windows-Sysmon/Operational"` confirmed `LogMode: Circular`, `MaximumSizeInBytes: 67108864`, `RecordCount: 35`, and `LogName: Microsoft-Windows-Sysmon/Operational`.

* **Recent Events Observed:** Querying `-LogName "Microsoft-Windows-Sysmon/Operational" -MaxEvents 10 | Select-Object TimeCreated, Id, ProviderName` showed recent Sysmon events with **`Id 5`** (process terminated) and **`Id 1`** (process creation) from `Microsoft-Windows-Sysmon`.

* **What Is Not Enabled by Default:** A default Sysmon installation focuses on process creation (`Event ID 1`) and related baseline items, while network connection monitoring (`Event ID 3`) is **not** enabled by default in the default configuration. Missing event types do not automatically mean nothing happened on the host—they can simply be disabled or filtered out by the configuration. I also will not install Sysmon or alter security settings on any school, work, or shared system without explicit permission.

## 4. Resource Allocation and Public GitHub Safety Boundaries

I kept my resource plan lean without adding extra VMs or heavy enterprise tools:

| Resource | My Practical Plan | 
| ----- | ----- | 
| **CPU** | Existing laptop CPU; no extra allocation needed | 
| **RAM** | Balance Windows host and Parrot OS VM; avoid running heavy workloads at the same time; do not increase VM RAM if Windows is strained | 
| **Storage** | Reserve roughly **1 GB** for lab files, exports, and screenshots | 
| **Python & Git** | Existing Python 3 and Git installations | 
| **Internet** | Official downloads/documentation and pushing code to GitHub | 

**Public GitHub safety rule:** I will **not** commit raw private Windows event logs, personal details, private hostnames, or sensitive identifiers into my public GitHub repository. Only clean code, synthetic fixtures, documentation, and carefully checked screenshots go into the repo.

## 5. How This Applies in Real Work and Interviews

In SOC, incident response, and detection engineering roles—including at Big Tech and global teams—engineers are expected to verify permissions safely, use `-FilterHashtable` and structured XML rather than fragile text parsing, explain why an event log or Sysmon event ID might be absent, and keep sensitive host data out of public repositories.

## 6. What I Must Document and Remember

### What to Document in My Day 24 Notes

* Outputs and observations from my read-only Windows environment checks (`$PSVersionTable`, `Get-ComputerInfo`, `whoami`, `Get-Date`, log list in non-admin vs. admin PowerShell, and Sysmon service/channel checks).

* What I observed when querying Security events (`4624`, `4625`, `4688`) and inspecting `$event.ToXml()` and `[xml]$sample.ToXml()`.

* My Sysmon v15.22 installation and verification notes (`Sysmon64` running, `Microsoft-Windows-Sysmon/Operational` circular log with `35` records, `Id 1` and `Id 5` events present, and network monitoring not enabled by default).

* My resource notes and confirmation that no sensitive personal data, private hostnames, usernames, or raw private logs will be published to GitHub.

### What I Must Remember

* **Run `Get-WinEvent` on Windows**, and keep **Parrot OS** focused on Python, tests, Git, and docs.

* **Never publish private logs, usernames, hostnames, or personal data** to GitHub.

* **Prefer `-FilterHashtable` and structured XML (`ToXml()`)** over pulling everything or parsing human-readable `Message` strings.

* **Empty results or missing Sysmon events aren't always errors**—check permissions/audit policy, retention/time window, and Sysmon configuration.

## Reference Resources

* [Microsoft Learn — `Get-WinEvent` PowerShell Documentation](https://learn.microsoft.com/en-us/powershell/module/microsoft.powershell.diagnostics/get-winevent)

* [Microsoft Learn — Sysmon Overview & Downloads](https://learn.microsoft.com/en-us/sysinternals/downloads/sysmon)

* [Microsoft Learn — Understanding Sysmon Events](https://learn.microsoft.com/en-us/windows/security/operating-system-security/sysmon/sysmon-events)

* [Microsoft Learn — Read and Tune Sysmon Events on Windows](https://learn.microsoft.com/en-us/windows/security/operating-system-security/sysmon/read-tune-sysmon-events)