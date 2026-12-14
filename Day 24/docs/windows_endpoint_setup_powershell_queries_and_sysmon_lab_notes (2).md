# Windows Endpoint Setup, PowerShell Queries, and Sysmon Lab Notes

## Why Telemetry Collection Runs on Windows While Development Lives in Parrot OS

As I work through **Day 24 — Windows Endpoint Security Engineering**, I am keeping a clear separation between where I collect Windows telemetry and where I write analysis code, tests, and documentation. Because `Get-WinEvent` queries Windows event channels and providers directly on a Windows host, I run PowerShell inspection and log checks on Windows, while keeping my Parrot OS VM focused on Python development, synthetic test data, automated tests, Git workflows, and Markdown documentation.

| Environment | Role in Day 24 | What I Do Here |
| :--- | :--- | :--- |
| **Windows host** | **Primary (Telemetry & Collection)** | Run PowerShell checks (`Get-WinEvent`, `$event.ToXml()`, `[xml]`), inspect event logs, and (on my authorized machine) install and verify Sysmon. |
| **Parrot OS VM** | **Development (Analysis, Tests & Docs)** | Build the read-only Python endpoint analyser, create synthetic JSONL fixtures, run automated tests, make Git commits, and write Markdown documentation. |
| **GitHub** | **Public Portfolio (Code & Docs Only)** | Publish clean code, documentation, and curated screenshots—never private event logs, personal details, hostnames, or sensitive identifiers. |

## 1. Read-Only Windows Environment Validation

Before making any changes or querying logs in depth, I started in Windows PowerShell with read-only checks to confirm the shell version, operating system, identity, and local clock:

* **`$PSVersionTable`:** Showed Windows PowerShell Desktop version `5.1.26100.9818` (`PSCompatibleVersions` `{1.0, 2.0, 3.0, 4.0...}`, `BuildVersion` `10.0.26100.9818`, `CLRVersion` `4.0.30319.42000`, `WSManStackVersion` `3.0`, `PSRemotingProtocolVersion` `2.3`, `SerializationVersion` `1.1.0.1`).
* **`Get-ComputerInfo | Select-Object WindowsProductName, WindowsVersion, OsArchitecture`:** Returned `Windows 10 Pro Education`, version `2009`, `64-bit`.
* **`whoami`:** Returned `my-baby\admin` in my initial prompt (`C:\Users\Admin`).
* **`Get-Date`:** Showed local time `Wednesday, November 25, 2026 10:19:35 PM`.

Next, I checked the event logs (`Security`, `System`, `Application`) and checked whether Sysmon was installed or its operational channel existed in a standard (non-elevated) PowerShell prompt:

```powershell
Get-WinEvent -ListLog Security, System, Application |
    Select-Object LogName, IsEnabled, RecordCount, MaximumSizeInBytes
Get-Service -Name Sysmon* -ErrorAction SilentlyContinue
Get-WinEvent -ListLog "Microsoft-Windows-Sysmon/Operational" -ErrorAction SilentlyContinue
```

### Non-Elevated Prompt vs. Administrator PowerShell

* In the **non-elevated** PowerShell window, `Get-WinEvent -ListLog Security, System, Application` threw errors on `Security` (`Attempted to perform an unauthorized operation` and `There is not an event log on the localhost computer that matches "Security"`), while `System` (`IsEnabled: True`, `RecordCount: 38180`, `MaximumSizeInBytes: 20971520`) and `Application` (`IsEnabled: True`, `RecordCount: 34734`, `MaximumSizeInBytes: 20971520`) returned cleanly. Checking `Sysmon*` and `"Microsoft-Windows-Sysmon/Operational"` returned nothing because Sysmon had not been installed yet.
* When I opened **Administrator: Windows PowerShell** (`C:\WINDOWS\system32`) on my authorized lab machine and ran `Get-WinEvent -ListLog Security, System, Application` again, `Security` appeared alongside `System` and `Application` (`IsEnabled: True`, `RecordCount: 20761`, `MaximumSizeInBytes: 20971520`).

## 2. Querying Security Events and Inspecting Structured XML

When I first ran `Get-WinEvent -FilterHashtable @{ LogName = 'Security'; Id = 4624, 4625, 4688 } -MaxEvents 20` in the non-elevated session, it reported no matching events found (`NoMatchingEventsFound`). That was a good reminder that empty results or access errors aren't automatically a broken command—permissions, audit policy settings, log retention/time windows, or whether matching events occurred recently can all affect what comes back.

Once elevated in Administrator PowerShell, running:

```powershell
Get-WinEvent -FilterHashtable @{
    LogName = 'Security'
    Id      = 4624, 4625, 4688
} -MaxEvents 20 -ErrorAction SilentlyContinue |
    Select-Object TimeCreated, Id, ProviderName, MachineName
```

returned recent `Id 4688` (process creation) events from `Microsoft-Windows-Security-Auditing` (`MachineName: My-Baby`).

### Why I Use Structured XML Instead of Free-Text `Message` Parsing

When testing `$event = Get-WinEvent -FilterHashtable @{ LogName = 'Security'; Id = 4624 } -MaxEvents 1` and calling `$event.ToXml()`, I first hit `You cannot call a method on a null-valued expression` because `$event` was null when no `4624` matched. Adding a null check (`if ($null -ne $event) { $event.ToXml() }`) and inspecting a `System` event (`$sample = Get-WinEvent -LogName System -MaxEvents 1`, `Id 16`, `Microsoft-Windows-Kernel-General`) showed how structured XML works:

```powershell
$xml = [xml]$sample.ToXml()
$xml.Event.System
$xml.Event.EventData
```

From `$xml.Event.System`, I could read structured elements directly (`Provider`, `EventID: 16`, `Version: 0`, `Level: 4`, `Task: 0`, `Opcode: 0`, `Keywords`, `EventRecordID: 116231`, `Channel: System`, `Computer: My-Baby`), and `$xml.Event.EventData` exposed structured `<Data>` fields (`HiveNameLength`, `HiveName`, `KeysUpdated`, `DirtyPages` on that sample event, and named `<Data Name="...">` attributes on Security events).

The rendered `Message` text is meant for human display and can vary in formatting or wording, whereas structured XML gives reliable, named fields for analysis and data pipelines.

## 3. Optional Sysmon Installation and Verification (Authorized Lab Machine Only)

Because I am working on my own Windows lab machine with administrative privileges, I downloaded Sysmon from Microsoft's official Sysinternals documentation, extracted the files into `C:\Users\Admin\Downloads\Sysmon` (`Eula.txt`, `Sysmon.exe`, `Sysmon64.exe`, `Sysmon64a.exe`), checked the CLI help with `.\Sysmon64.exe -h` (**System Monitor v15.22**), and ran the documented default installation command:

```powershell
cd C:\Users\Admin\Downloads\Sysmon
.\Sysmon64.exe -accepteula -i
```

### Service, Log Channel, and Observed Events vs. Default Config Limits

* **Installation & Service State:** The installer reported `Sysmon64 installed`, `SysmonDrv installed`, `SysmonDrv started`, and `Sysmon64 started`. Running `Get-Service -Name Sysmon64 -ErrorAction SilentlyContinue` confirmed status **`Running`**.
* **Operational Channel State:** Running `Get-WinEvent -ListLog "Microsoft-Windows-Sysmon/Operational" -ErrorAction SilentlyContinue` showed `LogMode: Circular`, `MaximumSizeInBytes: 67108864`, `RecordCount: 35`, and `LogName: Microsoft-Windows-Sysmon/Operational`.
* **Recent Sysmon Events:** Querying `-LogName "Microsoft-Windows-Sysmon/Operational" -MaxEvents 10 | Select-Object TimeCreated, Id, ProviderName` returned recent records with **`Id 5`** (process terminated) and **`Id 1`** (process creation) from `Microsoft-Windows-Sysmon`.
* **Default Configuration Boundaries:** The default Sysmon configuration records process creation (`Event ID 1`) and baseline items, while network monitoring (`Event ID 3`) is **not** enabled by default. The absence of a given Sysmon event ID does not prove that activity didn't happen—it could be disabled or filtered out by the configuration, logged outside the retained window, or missed if the service wasn't running. I also strictly avoid installing Sysmon or changing security settings on any school, work, or shared device without explicit authorization.

## 4. Resource Allocation and Public GitHub Safety Boundaries

I kept my hardware and repository practices straightforward and safe:

| Resource | My Practical Plan |
| :--- | :--- |
| **CPU** | Existing laptop CPU; no extra allocation needed |
| **RAM** | Balance Windows host and Parrot OS VM; avoid heavy simultaneous load; do not increase VM RAM if Windows is struggling |
| **Storage** | Reserve roughly **1 GB** for project files, exported samples, and screenshots |
| **Python & Git** | Existing Python 3 and Git installations |
| **Internet** | Needed for official downloads/documentation and GitHub pushes |

**Public GitHub boundary:** I will **never** publish private event logs, personal information, private hostnames, or sensitive account/user data in my public GitHub repository. Only clean scripts, synthetic test fixtures, documentation, and curated screenshots go into the repo.

## 5. How This Applies in Real Work and Interviews

In SOC, incident response, and detection engineering roles—including at Big Tech and global teams—hiring teams look for engineers who respect access boundaries, query logs efficiently with `-FilterHashtable`, extract structured fields (`ToXml()`) rather than relying only on text `Message` strings, explain why an event or Sysmon ID might be absent, and keep sensitive host data out of public repositories.

## 6. What I Must Document and Remember

### What to Document in My Day 24 Notes
* Outputs and observations from my read-only Windows environment checks (`$PSVersionTable`, `Get-ComputerInfo`, `whoami`, `Get-Date`, log list in non-elevated vs. Administrator PowerShell, and Sysmon service/channel checks).
* What I observed when querying Security events (`4624`, `4625`, `4688`) and inspecting `$event.ToXml()` and `[xml]$sample.ToXml()`.
* My Sysmon v15.22 installation and verification notes (`Sysmon64` running, `Microsoft-Windows-Sysmon/Operational` circular channel with `35` records, `Id 1` and `Id 5` events observed, and network monitoring not enabled by default).
* My resource notes and confirmation that no sensitive personal data, hostnames, usernames, or raw private logs will go into public GitHub files.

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