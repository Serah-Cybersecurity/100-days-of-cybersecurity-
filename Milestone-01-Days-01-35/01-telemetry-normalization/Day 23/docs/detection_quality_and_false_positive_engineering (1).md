# Detection Quality and False-Positive Engineering

## Why Catching Something Unusual Isn't Enough

When I first started learning detection engineering, it was easy to assume that a rule was "good" simply because it matched a log event or spotted something out of the ordinary. In Part 17, I worked on moving past that beginner habit and looking closely at **detection quality and false-positive engineering**.

In a real Security Operations Center (SOC), matching an event is only step one. Raw authentication failures (`EventID 4625`), account lockouts (`EventID 4740`), and successful logons (`EventID 4624`) happen every day in normal environments—users mistype passwords, cached sessions retry with old credentials, service accounts hit expired passwords, and helpdesk teams assist users with resets. If a rule generates endless low-value alerts, analysts get burned out and real threats can get buried in the queue. On the flip side, if a rule is too restrictive or missing telemetry, real suspicious activity slips right past.

To be genuinely useful in practice, a detection needs to balance five core qualities:

* **Coverage:** Does the detection monitor the intended behavior, event types, and log sources without obvious gaps?
* **Accuracy:** Does it reliably surface relevant activity (true positives) while keeping false alarms (false positives) and missed activity (false negatives) under control?
* **Performance:** Can the underlying search or rule run efficiently without creating heavy query costs, slow execution, or unnecessary load?
* **Explainability:** Is the logic clear and readable enough that another analyst or engineer can tell *why* it matched and what to look at next?
* **Operational value:** Does the detection give defenders actionable context and signal rather than just raw volume?

## The Seven Detection Quality Dimensions

To evaluate my rules more deliberately, I broke detection quality down across seven dimensions:

| Dimension | Question | How I Think About It in Practice |
| :--- | :--- | :--- |
| **Coverage** | Does the rule identify the intended behaviour? | Checks whether the rule targets the right `EventID` values, selection logic, and `logsource` (`product: windows`, `service: security`). |
| **Precision** | How many matches are genuinely relevant? | Looks at whether the events or alerts returned are actually worth investigating rather than everyday routine noise. |
| **Recall** | How much of the relevant activity is detected? | Checks whether relevant events are being caught rather than missed due to narrow filters, missing fields, or pipeline/schema mismatches. |
| **Noise** | How many irrelevant alerts are generated? | Evaluates how much routine or benign volume a rule would produce if left unrefined in a busy environment. |
| **Performance** | Can the query run efficiently? | Considers how fast and lightweight the converted search or detection is—avoiding unnecessary scan overhead or sluggish patterns. |
| **Context** | Does the alert provide enough information? | Checks whether fields like `EventID`, `AccountName`, `Computer`, and `Outcome` (or equivalent fields in Splunk) help an analyst triage quickly. |
| **Maintainability** | Can another analyst understand the rule? | Looks at whether the YAML rule, naming, comments, test matrix, and false-positive notes are organized and easy for teammates to maintain. |

### Precision, Recall, and Real-World Trade-Offs

Conceptually, **precision** measures the proportion of detected events that are genuinely relevant:

$$\text{Precision} = \frac{\text{True\ Positives}}{\text{True\ Positives} + \text{False\ Positives}}$$

And **recall** measures the proportion of relevant events that were successfully detected:

$$\text{Recall} = \frac{\text{True\ Positives}}{\text{True\ Positives} + \text{False\ Negatives}}$$

I am **not** calculating precision or recall numbers on my five-line synthetic fixture (`tests/fixtures/windows_events.jsonl`) as if it were live production data. A tiny five-record training file does not reflect real-world event rates, user behavior, or noise volume. What matters right now is understanding the practical tension between them:

* **Low precision / high noise** leads to **alert fatigue**, wasted investigation time, and the risk of missing real attacks hidden inside high alert volume.
* **Low recall / missed events** (from overly aggressive filters, bad exclusions, or missing log sources) creates **blind spots** where genuine threats go unnoticed.

## False-Positive Register Across All Three Sigma Rules (`docs/false_positive_analysis.md`)

To document how each rule behaves beyond a simple match/no-match check, I built a false-positive analysis in `docs/false_positive_analysis.md` using the seven required sections for every rule: **Rule Name**, **Intended Behaviour**, **Possible Legitimate Explanations**, **Expected Noise Sources**, **Required Investigation Context**, **Tuning Considerations**, and **Risks of Over-Tuning**.

### Rule 1: Windows Failed Logon Event Observed (`rules/windows/windows_failed_logon_event.yml`)

#### Rule Name
Windows Failed Logon Event Observed (`windows_failed_logon_event.yml`)

#### Intended Behaviour
Identifies Windows failed logon events (`EventID: 4625` in Sigma; `source="WinEventLog:Security" EventCode=4625` when converted with the `splunk_windows` pipeline).

#### Possible Legitimate Explanations
* A user mistyped their password when logging into a workstation, remote session, or portal.
* A user recently changed their password, and an open session, cached credential, or background app attempted authentication with the old password.
* A scheduled task, script, or service used stale or recently rotated credentials.

#### Expected Noise Sources
* Everyday password typos during busy work hours (especially at the start of the day or after password rotation reminders).
* Service accounts or automated scripts with misconfigured or expired credentials retrying authentication.
* Routine failed logons on shared or multi-user workstations.

#### Required Investigation Context
* The target account (`AccountName` / `TargetUserName`) and whether it is a standard user, privileged/admin account, or service account.
* The workstation or host (`Computer`), source host/IP if available, and logon context.
* Whether the failure is a one-off event or part of a burst, password spray, or sequence followed by a successful logon (`4624`) or lockout (`4740`).

#### Tuning Considerations
* Look at frequency, time windows, or patterns (such as repeated failures from one source or across multiple accounts) rather than treating every single isolated failure as high priority.
* Verify any service account or automation exclusions carefully with owners before adding exceptions.
* Prioritize high-value accounts or sensitive systems when deciding severity.

#### Risks of Over-Tuning
* Adding broad allow-lists for entire subnets, workstations, or shared service accounts can let attackers hide brute-force attempts or password spraying behind those same exceptions.

---

### Rule 2: Windows Account Lockout Event Observed (`rules/windows/windows_account_lockout_event.yml`)

#### Rule Name
Windows Account Lockout Event Observed (`windows_account_lockout_event.yml`)

#### Intended Behaviour
Identifies Windows account lockout events (`EventID: 4740` in Sigma; `source="WinEventLog:Security" EventCode=4740` when converted with the `splunk_windows` pipeline).

#### Possible Legitimate Explanations
* A legitimate user made repeated password typos and hit the account lockout threshold.
* A workstation, mobile client, or background process repeatedly sent outdated credentials after a password change.
* A local configuration or credential cache issue on a user's device caused repeated failed attempts.

#### Expected Noise Sources
* Password expiration or reset waves when multiple users have stale credentials across devices.
* Helpdesk/IT support periods where users repeatedly try locked accounts before contacting support.

#### Required Investigation Context
* The locked account (`AccountName` / `TargetUserName`) and the host/domain controller (`Computer`) where the lockout was recorded.
* Earlier `EventID 4625` failed logon events and their source machines/IPs to trace where the attempts originated.
* Whether the account is an administrative/privileged account or experiencing repeated lockouts over time.

#### Tuning Considerations
* Correlate or pivot to preceding `4625` events and source hosts so analysts don't have to hunt blind for where the bad attempts came from.
* Separate single user lockouts from repeated lockouts on critical or privileged accounts.

#### Risks of Over-Tuning
* Suppressing lockouts for specific accounts or hosts can mask ongoing credential guessing or intentional account lockouts targeting key users.

---

### Rule 3: Windows Authentication Events of Interest (`rules/windows/windows_authentication_events_of_interest.yml`)

#### Rule Name
Windows Authentication Events of Interest (`windows_authentication_events_of_interest.yml`)

#### Intended Behaviour
Identifies Windows authentication events matching either `EventID: 4624` (successful logon) or `EventID: 4625` (failed logon) (`source="WinEventLog:Security" (EventCode IN (4624, 4625))` when converted with the `splunk_windows` pipeline).

#### Possible Legitimate Explanations
* Normal user logons (`4624`) when employees sign in to workstations, VDI/remote sessions, or servers.
* Routine service, system, or scheduled-task logons (`4624`) and occasional failed logons (`4625`).
* Legitimate IT/admin logons during routine operations or maintenance.

#### Expected Noise Sources
* High-volume baseline `4624` and `4625` authentication traffic across normal Windows activity—successful logons happen constantly during everyday work.
* Background services, agents, and automated jobs authenticating on schedule.

#### Required Investigation Context
* Whether the event is `4624` (success) or `4625` (failure), along with `AccountName`, `Computer`, and `Outcome`/logon context.
* Whether the user-to-host relationship, account privilege level, and time of day fit normal patterns.
* Adjacent events—such as failed logons (`4625`) followed shortly by a successful logon (`4624`) on the same account or host.

#### Tuning Considerations
* Use broad `4624` / `4625` matching as a baseline/hunting or correlation building block rather than a high-severity standalone alert, or narrow it with specific conditions, account roles, or behavioral context.

#### Risks of Over-Tuning
* Excluding wide swaths of `4624` or `4625` traffic (like entire host groups or broad account sets) can remove visibility needed to investigate lateral movement, unusual logons, or post-authentication activity.

## How This Applies in Real Work and Interviews

In SOC, detection engineering, and security engineering roles—including at Big Tech and global teams—engineers are routinely asked how they keep detections accurate without creating blind spots. Being able to explain the seven quality dimensions, why precision and recall trade off, what analyst context is needed for `4625` / `4740` / `4624`, and why over-tuning is risky shows practical engineering judgment that goes well beyond writing a query.

## What I Must Document and Remember

### What to Document in My Day 23 Notes / `docs/`
* My `docs/false_positive_analysis.md` file covering **all three** Sigma rules (`windows_failed_logon_event.yml`, `windows_account_lockout_event.yml`, and `windows_authentication_events_of_interest.yml`) using the seven required sections (`Rule Name`, `Intended Behaviour`, `Possible Legitimate Explanations`, `Expected Noise Sources`, `Required Investigation Context`, `Tuning Considerations`, and `Risks of Over-Tuning`).
* My understanding of the seven detection quality dimensions (`Coverage`, `Precision`, `Recall`, `Noise`, `Performance`, `Context`, `Maintainability`) and how precision and recall trade off in practice.

### What You Must Remember
* **Catching something unusual is not enough:** A detection must balance coverage, accuracy, performance, explainability, and operational value.
* **Precision vs. recall is a real trade-off:** Too many false positives cause alert fatigue and missed real threats; over-tuning or careless exclusions create blind spots.
* **Always document over-tuning risks:** Every tuning idea or allow-list carries the risk of hiding real attacker behavior.

## Reference Resources
* [Splunk Blog — Preventing Alert Fatigue in Cybersecurity](https://www.splunk.com/en_us/blog/learn/alert-fatigue.html)
* [Detection Engineering Guide — Precision vs Recall in Security Detection](https://nhimg.org/precision-vs-recall-in-security-detection-guide)
* [ClearPath Security — Building a Detection-as-Code Pipeline with Sigma and CI/CD](https://clearpathsecurity.co.uk/building-a-detection-as-code-pipeline-with-sigma-and-ci-cd/)
* [HACKFORLAB — How to Measure Detection Quality: Metrics Every Detection Engineer Must Track](https://hackforlab.com/measure-detection-quality-metrics-every-detection-engineer-must-track/)