# Lab C SOC Endpoint Triage Workflow and Hands-On Notes

## Why Triage Discipline Matters Before Calling "Compromised"

In **Lab C**, I practiced working through an enterprise SOC endpoint alert ticket where a detection rule flags a workstation based on combined authentication events and endpoint process telemetry. A rule firing on suspicious-looking events is an investigative lead—not automatic proof of a breach. Jumping straight to *"the workstation was hacked"* creates false alarms, wastes incident response effort, and risks disruptive containment during routine administrative or user activity.

Instead, I followed a structured **7-step SOC endpoint triage workflow** across both my Windows PowerShell telemetry checks and my Parrot OS workspace (`~/cybersecurity-journey/day-24`), documenting what is known, what is suspected, what is unknown, and what follow-up checks are needed before making a compromise determination.

## 1. Hands-On Verification on Windows and Parrot OS

Before writing up my triage checklist, I verified how raw Windows event timestamps and XML fields support real correlation and data-quality checks:

* **Checking UTC Normalization & Audit Log Clearing on Windows:** Using `Get-WinEvent -FilterHashtable` in Administrator PowerShell, I checked `Security` for `Event ID 1102` and queried `4624, 4625, 4688` while converting `TimeCreated` to ISO-8601 UTC (`$_.TimeCreated.ToUniversalTime().ToString("o")`) so timestamps can be compared reliably across systems without timezone confusion.
* **Inspecting Structured XML `EventData` Fields:** On a sample `Event ID 4688` record (`$sample.ToXml()`), I extracted `Event.EventData.Data` fields (`SubjectUserSid`, `SubjectUserName`, `SubjectLogonId`, `NewProcessId`, `NewProcessName`, `CommandLine`, `ParentProcessName`, and `MandatoryLabel`). Seeing those exact fields reinforces why correlation works only when fields like `SubjectLogonId`, full process paths, and `CommandLine` are actually present—and why we never invent them when analyzing simplified JSONL records.
* **Correlating `WS-FIN-04` Groupings & Chronological Timeline in Parrot OS:** In `~/cybersecurity-journey/day-24` with `.venv` active, I inspected `reports/ws_fin_04_summary.json` using Python to review `logon_sequence`, `process_and_network_events`, and the full 6-event chronological `timeline` (`09:01:00Z` to `09:10:00Z` UTC).

## 2. Applying the 7-Step SOC Endpoint Triage Checklist (`WS-FIN-04`)

I recorded my hands-on triage checklist in `docs/ws-fin-04-hands-on-triage.md` and applied each step to the `WS-FIN-04` alert sequence:

| Triage Step | What I Checked & Applied on `WS-FIN-04` |
| :--- | :--- |
| **1. Validate the Alert** | Confirmed the affected host (`WS-FIN-04`), account (`user_a`), event channels (`Security` and `Sysmon`), and UTC observation window (`2026-11-25T09:01:00Z` to `09:10:00Z`), noting that the rule trigger requires scoped triage rather than immediate breach declaration. |
| **2. Check Data Quality** | Verified all six synthetic timestamps use consistent ISO-8601 UTC (`Z`) formatting with `6` valid records and `0` quarantined records. Flagged `Security` `Event ID 1102` at `09:10:00Z` and noted that on real telemetry we must verify collection continuity, agent health, and audit policy coverage because missing logs do not prove nothing happened. |
| **3. Build a Timeline** | Arranged all six records strictly chronologically: `09:01:00Z` (`4625` failed logon from `203.0.113.45`) $\rightarrow$ `09:02:00Z` (`4625` failed logon from `203.0.113.45`) $\rightarrow$ `09:03:00Z` (`4624` successful logon from `203.0.113.45`) $\rightarrow$ `09:04:00Z` (`Sysmon 1`: `sample.exe` spawned by `explorer.exe`) $\rightarrow$ `09:05:00Z` (`Sysmon 3`: `sample.exe` network connection to `198.51.100.70`) $\rightarrow$ **5-minute gap** $\rightarrow$ `09:10:00Z` (`Security 1102`: audit log cleared). |
| **4. Correlate Evidence** | Correlated only what the data actually supports: all six records share host `WS-FIN-04` and username `user_a`; `source_ip` `203.0.113.45` links the `4625` and `4624` records; `process_name` `sample.exe` appears in both `Sysmon 1` and `Sysmon 3`. Explicitly avoided guessing links where `ProcessGuid`, `LogonId`, ports, or file hashes are absent. |
| **5. Evaluate Alternative Explanations** | Weighed **benign/operational possibilities** (user credential typos/retries by `user_a`, a legitimate user-launched utility or test binary run via `explorer.exe`, and routine log maintenance/reconfiguration) alongside **suspicious/malicious hypotheses** (unauthorized login attempts followed by unauthorized tooling, outbound communication, and log clearing). |
| **6. Decide and Document** | Separated **Known** (the exact 6 observed events, timestamps, documentation IPs, process/parent names, and `user_a`), **Suspected** (unverified benign or malicious explanations for the auth sequence, `sample.exe` activity, and `1102` log clear), **Unknown** (logon type, failure status/substatus codes, full `Image` path, `CommandLine`, file hashes, `ProcessGuid`/`LogonId`, destination port/protocol/DNS/proxy/firewall context, user/host role, and change tickets), and **Next Steps** (concrete follow-up pivots before any compromise call). |
| **7. Escalate Appropriately** | Recommended proportionate escalation to Tier 2 / Incident Response with the structured triage record for scoped verification, while strictly avoiding disruptive containment actions (host isolation, account lockouts, or process termination) without explicit authorization under incident handling policy. |

## 3. Defensible Reporting Language vs. Unsupported Accusations

How an analyst writes a ticket note determines whether Tier 2, Incident Response, and engineering leadership can trust the handoff:

* **Weak report (to avoid):**
  > *"The workstation was hacked."*
  *(Overstates what the logs prove, hides unknowns, and offers no verifiable basis for action.)*

* **Strong, defensible report (model standard):**
  > *"The supplied telemetry records two failed authentication events followed by a successful logon for the same account and source address. Subsequent records show process creation, a process-associated network connection, and a Security audit log clearing event. These observations justify further investigation. The supplied records do not establish whether the activity was authorised, whether the process was malicious, or whether the log clearing was intentional concealment. Additional context is required before reaching a compromise determination."*

## 4. Concrete Follow-Up Evidence I Would Check Next

To move from initial triage to a high-confidence determination on a real host, I would pivot to:

1. **Authentication & Identity Context:** `LogonType` (`2`, `3`, `10`, etc.), failure `Status`/`SubStatus` codes, `SubjectLogonId`/`TargetLogonId`, and whether `203.0.113.45` belongs to an authorized VPN, jump host, or internal subnet.
2. **Process & Binary Integrity:** Full executable path (`Image` / `NewProcessName`), full `CommandLine`, cryptographic hashes (`SHA256` via Sysmon `Hashes`), `ProcessGuid` and `ParentProcessGuid` (to avoid PID reuse traps), and binary signature/reputation.
3. **Network & DNS Telemetry:** Destination port, protocol, traffic direction/bytes, DNS query logs (`Sysmon Event ID 22`), and proxy or firewall logs for `198.51.100.70`.
4. **Operational & Change Context:** `WS-FIN-04` asset ownership/criticality, `user_a`'s normal role and baseline behavior, and any approved IT maintenance or change tickets explaining `Event ID 1102` around `09:10:00Z`.

## 5. Git Repository Hygiene Check

After completing `docs/ws-fin-04-hands-on-triage.md` and verifying the timeline output, I staged, committed, and pushed both `day-24/docs/ws-fin-04-hands-on-triage.md` (`[main fe6faf8]`) and the updated `day-24/reports/ws_fin_04_summary.json` (`[main 2fc5d98]`) to `origin/main`, leaving the repository with `nothing to commit, working tree clean` and keeping personal Windows host details out of public commits.

## 6. How This Applies in the Job Market (Big Tech & Global Roles)

In Big Tech and global SOC/IR interviews and live operations, analysts are judged on **intellectual honesty, structured reasoning, and policy discipline**:

* **Avoiding false certainty:** Explaining clearly what the evidence proves, what remains unknown, and why premature containment or premature dismissal are both risky shows real operational maturity.
* **Precision with telemetry fields:** Understanding why `ProcessGuid`, `LogonId`, UTC normalization, and `CommandLine` matter—and refusing to fabricate missing fields—sets strong security engineers apart.

## 7. What I Must Document and Remember

### What to Document in My Notes / Repository

* My 7-step triage checklist applied to an endpoint alert scenario (alert validation, data quality check, chronological timeline + gaps, evidence correlation, alternative explanations, known/suspected/unknown + next steps, and policy-aligned escalation).
* A clear comparison or example of defensible triage language showing how I separate observed facts from hypotheses and unknowns.
* Any concrete follow-up queries or evidence items I would check next (command lines, hashes, `ProcessGuid`s, logon types, network/DNS context, change tickets).

### What I Must Remember

* **Never jump straight to "compromised"** from a rule trigger or suspicious-looking event combination alone.
* **Check data quality and gaps first**—timestamps, timezones, collection continuity, and missing telemetry shape every conclusion.
* **Correlate only what the data supports**, test **alternative explanations**, **document known/suspected/unknown**, and **follow policy without taking unauthorized disruptive actions**.

## Reference Resources

* [NIST SP 800-61 — Computer Security Incident Handling Guide](https://csrc.nist.gov/publications/detail/sp/800-61/final)
* [SANS — SOC Triage & Incident Investigation Best Practices](https://www.sans.org/cyber-security-skills/incident-handling/)
* [Microsoft Security — Windows Security Monitoring & Investigation Guidance](https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/plan/appendix-l--events-to-monitor)