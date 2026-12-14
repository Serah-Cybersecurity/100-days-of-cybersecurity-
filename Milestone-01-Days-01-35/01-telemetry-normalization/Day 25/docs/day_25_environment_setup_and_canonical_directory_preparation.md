# Technical Setup: Preparing My Day 25 Investigation Environment

## Why I Am Starting With Environment Verification and Path Discipline

Before I write timeline scripts, test parsers, or draft an investigation report for **Day 25**, I want to make sure my Windows host, tools, and project folders are set up properly—without installing a pile of extra software I don't need today.

In Section 4, the focus is on **read-only inspection**, **using what I already have**, and **making sure my files live in the right Git repository** instead of getting scattered across two different paths.

## 1. What Is Required Today vs. What Is Not Needed (`4.1`)

One habit I am keeping strict is not installing unnecessary tools just because a guide mentions them in passing. For today's Windows security investigation work, my setup breaks down like this:

| Component | Purpose | Today's Requirement |
| :--- | :--- | :--- |
| **Windows host** | Endpoint evidence source | Required |
| **PowerShell** | Read-only event inspection | Required |
| **Python 3** | Timeline generation and analysis | Required |
| **Git** | Version control | Required |
| **GitHub** | Portfolio storage | Required |
| **Parrot OS VM** | Optional secondary analysis environment | Not required |
| **Sysmon** | Endpoint telemetry | Optional for today's practical work |
| **Wireshark** | Network packet analysis | Not required today |

My primary work today runs on my Windows machine using synthetic records, without changing security settings or installing Sysmon just to finish the exercise.

## 2. Verifying My Windows Environment (`4.2`)

Opening **Administrator: Windows PowerShell**, I ran the baseline environment checks to confirm my OS, PowerShell edition/version, Python version, and Git version:

```powershell
Get-ComputerInfo |
    Select-Object WindowsProductName, WindowsVersion, OsBuildNumber

$PSVersionTable

python --version
git --version
```

From my PowerShell checks:
* **Windows:** `Windows 10 Pro Education`, Version `2009`, OS Build Number `26300`
* **PowerShell:** `PSVersion` `5.1.26100.9818` (`PSEdition` `Desktop`, `BuildVersion` `10.0.26100.9818`)
* **Python:** `Python 3.14.7`
* **Git:** `git version 2.55.0.windows.5`

Because `python` and `git` are both recognized on this host, I didn't need to install duplicate versions or fight PATH issues.

## 3. Resolving the Canonical Repository Path and Creating Directories (`4.3` & `4.4`)

While checking folders earlier, I noticed I had two places with cybersecurity/day directories:
* `C:\Users\Admin\OneDrive\Documentos\PORTFOLIO\100-days-of-cybersecurity` (where my existing `day-01` through `day-23`, `Certifications-and-Badges`, and `data` folders live)
* `C:\Users\Admin\cybersecurity-journey\day-25`

Before building out Day 25 further, I checked which path actually contained `.git` using `Test-Path`:

```powershell
Test-Path "C:\Users\Admin\OneDrive\Documentos\PORTFOLIO\100-days-of-cybersecurity\.git"
Test-Path "C:\Users\Admin\cybersecurity-journey\.git"
```

* `100-days-of-cybersecurity\.git` returned **`True`**.
* `cybersecurity-journey\.git` returned **`False`**.

That check saved me from putting work in an unversioned folder. I removed the duplicate `C:\Users\Admin\cybersecurity-journey\day-25` directory (`Remove-Item -Recurse -Force` and verified `False` with `Test-Path`), switched into `C:\Users\Admin\OneDrive\Documentos\PORTFOLIO\100-days-of-cybersecurity\day-25`, and created the canonical Day 25 subdirectories using `-Force` so repeating the command is safe:

```powershell
$canonical = "C:\Users\Admin\OneDrive\Documentos\PORTFOLIO\100-days-of-cybersecurity\day-25"
New-Item -ItemType Directory -Force -Path `
    "$canonical\src", `
    "$canonical\tests", `
    "$canonical\data\raw", `
    "$canonical\data\quarantine", `
    "$canonical\reports", `
    "$canonical\docs"
```

I also created my running investigation notes file (`docs\day25\day25-investigation-notes.md` during my initial note setup and `docs` under `$canonical\day-25`) so I can record observations, timeline checks, correlation notes, and questions as I work through the modules.

## 4. How This Setup Discipline Applies in the Job Market (Big Tech and Global Roles)

In SOC, incident response, and security engineering teams, **path awareness and safe baseline habits** matter more than flashy setups:
* Checking `.git` and directory locations before creating files prevents split work, lost notes, and messy commits.
* Using read-only checks and idempotent commands (`-Force`, `Test-Path`) avoids accidental damage or noisy changes on endpoints.
* Keeping tools lean—only using what is required for the task—shows practical engineering restraint.

## 5. What I Need to Document and Remember

### What to Document in My Notes and Repository
* My verified host and tool versions (`Windows 10 Pro Education`, `2009`, build `26300`; PowerShell `5.1.26100.9818`; `Python 3.14.7`; `git version 2.55.0.windows.5`).
* Confirmation that `C:\Users\Admin\OneDrive\Documentos\PORTFOLIO\100-days-of-cybersecurity` is the Git repository (`Test-Path ...\.git` = `True`) and `day-25` holds my `src`, `tests`, `data\raw`, `data\quarantine`, `reports`, and `docs` directories.

### What I Must Remember
* **Do not install unnecessary tools** or change host security settings just for today's exercise.
* **Verify which folder is the actual `.git` repository** before creating or committing project files.
* **Keep investigation notes updated** as I complete each module of Day 25.

## Reference Resources
* [Microsoft Learn — `Get-ComputerInfo` PowerShell Reference](https://learn.microsoft.com/en-us/powershell/module/microsoft.powershell.management/get-computerinfo)
* [Microsoft Learn — `Test-Path` PowerShell Reference](https://learn.microsoft.com/en-us/powershell/module/microsoft.powershell.management/test-path)
* [Microsoft Learn — `New-Item` PowerShell Reference](https://learn.microsoft.com/en-us/powershell/module/microsoft.powershell.management/new-item)
* [Python Official Documentation — Command Line and Environment](https://docs.python.org/3/using/cmdline.html)
* [Git Official Documentation — Reference Manual](https://git-scm.com/docs)