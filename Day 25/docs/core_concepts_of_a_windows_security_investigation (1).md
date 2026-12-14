# Core Concepts: What an Actual Windows Investigation Involves

## Why I Am Starting With Investigation Principles Before Touching the Lab

Moving from Day 24 into **Day 25** feels like a real shift in mindset. In Day 24, I focused on collecting, parsing, and inspecting Windows endpoint telemetry—working with Windows Event Logs, Sysmon, PowerShell, and my Python event analyser. Today, the focus is on **using endpoint evidence to investigate security questions and defend my conclusions**.

Before diving into today's practical lab, I want these core investigation habits locked in because they matter way more in real SOC and incident response work than simply memorising event IDs. Knowing what an event ID stands for is only helpful if I also know what the record actually proves, how events connect, what could be missing from my visibility, and where I need to stop and verify instead of guessing.

## 1. Security Event, Indicator, Alert, Investigation, and Incident (`3.1`)

One habit I am making sure not to pick up is calling every unusual log entry or alert an "incident." In day-to-day security operations, those words mean very different things:

| Term | Meaning | Example |
| :--- | :--- | :--- |
| **Event** | A recorded occurrence | A user successfully logs on |
| **Indicator** | A piece of information that may be relevant to security | An unfamiliar source IP |
| **Alert** | A notification that a condition of interest was detected | Several failed logons trigger a monitoring rule |
| **Investigation** | A structured examination of evidence | Reviewing the failed logons and subsequent activity |
| **Incident** | An event or series of events assessed as requiring a security response | Confirmed unauthorised access to an account |

A single event is not automatically an incident. For instance, if I see a single failed logon (`4625`), that record only tells me that a logon attempt failed—it does not tell me why it happened or who was behind it. It could come from:

- A user entering an incorrect password.
- An older application attempting to authenticate.
- A background service using outdated credentials.
- An unauthorised person attempting access.

**My core rule here:** Separate what the log records from what I think it means.

## 2. The Endpoint Security Investigation Lifecycle (`3.2`)

Having a clear step-by-step workflow keeps me from jumping straight to conclusions or missing basic checks when examining endpoint data. For today's lab, I am following this six-stage flow:

1. **Alert or investigation question:** Define what actually needs to be understood.
2. **Scope and evidence collection:** Identify which device(s), account(s), time window, and data sources are relevant.
3. **Validation and timeline:** Check that the records are reliable, properly parsed, and ordered cleanly in time.
4. **Correlation and analysis:** See which records relate to one another and test plausible explanations (including benign or operational ones).
5. **Findings and assessment:** State clearly what the evidence supports, what remains uncertain, and what the current risk/confidence looks like.
6. **Report and recommended action:** Communicate findings, limitations, and proportionate next steps or escalation.

This is a practical workflow for my lab exercises rather than a claim that every organisation uses the exact same sequence. At the broader framework level, NIST's incident response guidance—**SP 800-61 Revision 3** (published in April 2025, superseding Revision 2)—ties incident response directly into broader cybersecurity risk management.

## 3. The Four Levels of Analytical Statements (`3.3`)

In Day 24, I practised separating observations, interpretations, and hypotheses. Day 25 sharpens that into **four levels** so my notes and reports stay disciplined and honest:

| Level | What It Means | Example |
| :--- | :--- | :--- |
| **Observation** | Directly recorded evidence | Event `4625` was recorded at `09:02 UTC`. |
| **Inference** | Meaning supported by the event | The logon attempt was unsuccessful. |
| **Hypothesis** | Possible explanation requiring testing | The failed attempt may be related to the later successful logon. |
| **Finding** | Defensible conclusion based on the evidence | The available records do not establish that the two attempts were performed by the same person. |

I must **not** turn a hypothesis into a finding without supporting evidence. If a connection or motive isn't proven by the logs, I keep it as a hypothesis or state what the evidence actually establishes.

## 4. Event Correlation Identifiers and Their Limitations (`3.4`)

When an investigation has dozens, hundreds, or thousands of records, correlation helps me figure out which events might belong to the same activity. Just as important as knowing what each field helps connect is knowing **where that field falls short**:

| Field | What It Helps You Connect | Limitation |
| :--- | :--- | :--- |
| **Computer / hostname** | Activity on the same endpoint | A hostname alone does not prove the same device identity across every environment |
| **Timestamp** | Events occurring near each other | Clock differences and time zones can distort ordering |
| **Account SID** | Activity associated with an account identity | Does not prove who physically operated the device |
| **Logon ID** | Events associated with a logon session on a computer | Scope and lifetime matter; do not treat it as a universal identifier |
| **PID** | Process references | PIDs can be reused |
| **`ProcessGuid`** | Sysmon process correlation | Available only in relevant Sysmon telemetry |
| **`ParentProcessGuid`** | Relationship to the parent process | Shows a recorded process relationship, not malicious intent |
| **Source IP** | A network origin recorded by the event | NAT, proxies, VPNs and other network arrangements complicate attribution |

A few specific Windows and Sysmon events I keep in mind as I correlate activity:

- **Security Event ID `4624`:** Generated when a logon session is created on the destination computer; includes fields like logon type and account information.
- **Security Event ID `4688`:** Records process creation when process creation auditing is enabled; fields can include process name, PID, account information, and logon ID.
- **Sysmon Event ID `1`:** Provides richer process-creation details—including `ProcessGuid` and parent-process information—when configured and collected.
- **Sysmon Event ID `3`:** Records network connections when that event type is enabled in the Sysmon configuration.

## 5. Evidence Versus Visibility (`3.5`)

An investigation can only be as strong as the telemetry available to examine. If I search logs for a process creation event and find nothing, I shouldn't immediately assume the process never ran. Missing records can happen for several reasons:

- Process creation auditing was not enabled.
- The relevant log was cleared or overwritten.
- The event was not collected by the monitoring system.
- The event was filtered out.
- I searched the wrong computer or time range.
- The event source was unavailable.
- The activity did not generate that specific event.

**No event found does not automatically mean no activity occurred.** Whenever telemetry is missing or incomplete, I need to call that out explicitly as a limitation in my investigation report.

## 6. How These Principles Apply in the Job Market (Big Tech and Global Roles)

When interviewers at Big Tech and global security teams test candidates on SOC or incident response scenarios, they pay close attention to **analytical restraint and precision**:

- Calling an unconfirmed alert an "incident" or treating a hypothesis as a "finding" signals rushed judgment.
- Explaining *why* a PID can be reused, *why* a `ProcessGuid` or `LogonId` has scope boundaries, *why* NAT/proxies/VPNs affect IP attribution, and *why* missing logs aren't proof of innocence shows how I think in messy, real-world environments.

## 7. What I Need to Document and Remember

### What to Document in My Notes and Repository
- Clear definitions and examples of **Event**, **Indicator**, **Alert**, **Investigation**, and **Incident**.
- The **six-stage investigation lifecycle** and the **four analytical levels** (*Observation*, *Inference*, *Hypothesis*, *Finding*).
- A summary of **event correlation identifiers** and their limitations, plus **evidence vs. visibility** gaps for every investigation.

### What I Must Remember
- **Separate what the log records from what I think it means.**
- **Never turn a hypothesis into a finding without supporting evidence.**
- **No event found does not automatically mean no activity occurred**—document missing telemetry as a limitation.

## Reference Resources
- [NIST SP 800-61 Rev. 3 — Incident Response Recommendations and Considerations for Cybersecurity Risk Management](https://csrc.nist.gov/pubs/sp/800/61/r3/final)
- [Microsoft Learn — Windows Security Auditing Documentation (`4624`, `4688`)](https://learn.microsoft.com/en-us/windows/security/threat-protection/auditing/audit-process-creation)
- [Microsoft Sysinternals — Sysmon Documentation](https://learn.microsoft.com/en-us/sysinternals/downloads/sysmon)