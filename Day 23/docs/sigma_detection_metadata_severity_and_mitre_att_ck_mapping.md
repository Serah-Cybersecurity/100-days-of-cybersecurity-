# Sigma Detection Metadata, Severity, and MITRE ATT&CK Mapping

## Why Metadata Matters Just as Much as the Search Logic

When I first started looking at Sigma rules, it was easy to treat the `detection` block as the whole rule and view everything above or below it as extra paperwork. Working through detection engineering has changed how I look at that. A rule is not only a filter for matching log fields—it is also how I communicate with analysts, reviewers, and downstream systems about what a match actually means.

When a rule triggers in a SOC or gets reviewed in a pull request, good metadata answers practical questions right away: *How urgent is this? What benign activity could look like this? What taxonomy or framework context applies? And what does a single match NOT prove?*

## Severity Levels (`level`)

In Sigma, the `level` field reflects how significant or urgent a matching event is so teams can prioritize investigation effort sensibly. Standard Sigma severity levels include:

| Level | How I Interpret It |
| :--- | :--- |
| **`informational`** | Useful context, baseline visibility, or enrichment that does not require urgent triage on its own. |
| **`low`** | Notable event or behavior with limited standalone significance; helpful as supporting context. |
| **`medium`** | Suspicious or notable activity that warrants analyst investigation. |
| **`high`** | Potentially significant activity that calls for prompt review. |
| **`critical`** | Potentially severe activity where confidence and impact justify immediate attention. |

### Keeping Severity Grounded

One habit I want to build early is **not inflating `level` just because an event sounds alarming**. Words like "failed," "denied," or "error" can sound dramatic in isolation, yet happen routinely during normal operations. For instance, a single Windows failed logon (`EventID: 4625`) happens all the time when someone mistypes a password—treating every single failed logon as `critical` would flood high-priority queues and dull real urgency.

## False Positives (`falsepositives`)

A **false positive** happens when a rule matches activity that is actually benign rather than the suspicious or malicious behavior I set out to detect. Even clean YAML logic loses operational value if it fires constantly on normal activity and burns out the people monitoring it.

In real environments, false positives commonly come from:

* Routine administrative actions, maintenance scripts, or system configuration checks.
* Misconfigured services, applications, or outdated cached credentials.
* Expected automation, scheduled tasks, backups, or deployment jobs.
* Everyday user mistakes, such as mistyped passwords or mistyped commands.
* Shared endpoints, jump servers, or proxy/NAT layers where multiple users or processes overlap.

Sigma provides the `falsepositives` field so I can record expected benign scenarios directly alongside the rule:

```yaml
falsepositives:
  - Legitimate users entering incorrect credentials.
  - Automated services or scheduled jobs using expired credentials.
```

Writing out `falsepositives` while designing a rule forces me to pause and ask *who else in a normal environment produces this exact log pattern?*—which usually leads to cleaner logic and better triage notes.

## Tags (`tags`)

The `tags` field connects a rule to recognized taxonomies using lowercase, dot-separated identifiers, such as MITRE ATT&CK tags:

```yaml
tags:
  - attack.credential_access
```

### Earning Every Tag Through Logic

I want to be careful not to slap ATT&CK tags onto a rule just because it touches a security-related topic like authentication or accounts. A tag only belongs on a rule when the behavior the detection actually matches supports it. Seeing one failed logon event tells me an authentication failure occurred—it does not by itself prove password guessing or a coordinated attack.

## Mapping to MITRE ATT&CK

**MITRE ATT&CK** organizes real-world adversary behaviors into a shared reference framework that helps security teams describe activity consistently, compare coverage, and spot gaps. Three core levels are especially useful when reasoning about detections:

* **Tactic:** The adversary's operational goal or objective (for example, *Credential Access* or *Execution*).
* **Technique:** The general method used to achieve that goal (for example, *Brute Force*, tracked as `T1110`).
* **Sub-technique:** A more specific variation of a technique (such as specific sub-techniques under `T1110`, like password guessing or password spraying).

### Why Evidence and Restraint Matter

Take **Brute Force (`T1110`)** as an example. Repeated password-guessing attempts can align with **Credential Access** (`attack.credential_access`) and **Brute Force** (`attack.t1110`). However, **a single failed logon event is not proof of brute force**. One failure could easily be a normal user typo, whereas brute force involves patterned or repeated attempts or supporting behavioral evidence.

In security engineering and interviews, being honest about what a rule *can* and *cannot* conclude builds far more trust than claiming big technique IDs on thin evidence. If a mapping is not justified by the detection logic, leaving it out is the right call.

### My Per-Rule Mapping Checklist

For every rule I build in my detection engineering work, I plan to answer these six questions clearly in my documentation:

| Question | What I Document |
| :--- | :--- |
| **What behaviour does it detect?** | The exact event pattern or condition matched by the rule. |
| **What telemetry does it require?** | The `logsource` (`product`, `service`, `category`), relevant event IDs/actions, and required fields. |
| **What ATT&CK tactic is relevant?** | The tactic only when genuinely supported by the rule's behavior (or noted as unmapped). |
| **What technique is relevant, if justified?** | A technique or sub-technique ID only when the matched behavior supports it. |
| **What evidence supports the mapping?** | Why the fields and conditions in the rule align with that behavior. |
| **What cannot be concluded?** | What the rule cannot prove on its own (such as malicious intent or multi-attempt brute force from a single event). |

## How I Apply This in Practice and in Interviews

In SOC analyst, detection engineer, and security engineering interviews—including at larger or global tech organizations—reviewers look for sound judgment around signal quality and boundaries:

* Explaining *why* a rule is set to `low` or `medium` rather than `critical`.
* Listing realistic `falsepositives` and explaining how an analyst should review them alongside context.
* Justifying MITRE ATT&CK tags based on actual detection logic—and explaining what cannot be concluded from a single event.

## What I Must Remember and Document

* **Document:** Severity choices, realistic false-positive scenarios, justified tags (if any), and the six-question mapping answers for each rule.
* **Remember:** Do not assign `critical` severity or a brute-force tag just because an event sounds serious or involves authentication; every tag and exclusion should be backed by clear evidence and reasoning.

## Reference Resources

* [SigmaHQ Rules Documentation](https://sigmahq.io/docs/basics/rules.html)
* [Sigma Rules Specification](https://sigmahq.io/sigma-specification/specification/sigma-rules-specification.html)
* [Sigma Tags Appendix](https://github.com/SigmaHQ/sigma-specification/blob/main/specification/sigma-appendix-tags.md)
* [MITRE ATT&CK — Brute Force (`T1110`)](https://attack.mitre.org/techniques/T1110/)