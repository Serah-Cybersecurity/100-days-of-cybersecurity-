# Building My First Sigma Rule: Windows Failed Logon Event Observed

## Moving from Theory to a Real Rule File

After setting up my folder structure, virtual environment, and `sigma-cli` tools on Parrot OS, it was time to write my first actual Sigma detection rule. Rather than jumping straight into complex multi-selection rules or aggressive threat labels, I started with a clean, straightforward, and defensible detection: observing **Windows Security Event ID 4625** (a failed account logon).

Starting small helps me build real muscle memory—generating a unique ID, writing clean YAML, setting realistic metadata, and thinking honestly about what a single log event actually tells me.

## The Rule I Created

I saved my first rule at `rules/windows/windows_failed_logon_event.yml`:

```
title: Windows Failed Logon Event Observed
id: f5347a96-10c0-45f1-a984-b527db7ae9d9
status: experimental
description: Identifies Windows Security events associated with failed logon attempts. Repeated events should be reviewed alongside successful authentication records and relevant account context.
references:
  - https://learn.microsoft.com/en-us/windows/security/threat-protection/auditing/event-4625
author: Serah-Cybersecurity
date: 2026-11-08
logsource:
  product: windows
  service: security
detection:
  selection:
    EventID: 4625
  condition: selection
falsepositives:
  - Legitimate users entering incorrect credentials.
  - Automated services using expired credentials.
  - Misconfigured authentication applications.
level: low
```

## How I Built and Checked It Step by Step

1. **Activated my virtual environment:** Inside `~/cybersecurity-journey/day-23`, I activated `.venv` so my Python commands stayed isolated to this project.

2. **Generated a fresh UUIDv4:** I ran `python3 -c 'import uuid; print(uuid.uuid4())'` to create a unique `id` (`f5347a96-10c0-45f1-a984-b527db7ae9d9`) instead of copying an example UUID from documentation.

3. **Wrote the rule cleanly in `nano`:** I set `author` to my GitHub handle (`Serah-Cybersecurity`), kept `status: experimental` because this is an early lab rule under test, pointed `logsource` to `product: windows` and `service: security`, and kept `level: low`.

4. **Validated YAML syntax:** I ran a quick check with `yaml.safe_load` in Python to confirm there were no indentation or syntax errors before moving forward.

## Understanding Windows Event ID 4625 and Telemetry Prerequisites

According to Microsoft's documentation for **Event ID 4625** (*An account failed to log on*), Windows generates this security event on the target system whenever an authentication attempt fails—such as when a user enters a wrong password, targets a non-existent account, or hits a policy or logon restriction.

One essential detail I want to keep in mind is **telemetry availability**: if Windows logon auditing is not enabled and forwarded into log collection, Event ID 4625 events will not be captured in the first place. No matter how well-written a Sigma rule is, it cannot detect events that were never logged.

## What This Rule Can and Cannot Prove on Its Own

Matching `EventID: 4625` tells me that a failed logon event occurred in the Windows Security log. On its own, however, a single Event ID 4625 match **does not establish**:

* **Who caused the event** (a legitimate user, an automated service, or an external/internal threat actor).

* **Whether the activity was malicious** (mistyping a password is an everyday human error).

* **Whether an account was compromised** (a failed logon means that attempt failed; confirming compromise requires looking closely at surrounding events and account activity).

* **Whether an attacker gained access** (proving access requires separate evidence, such as a valid successful logon or follow-on activity).

Answering those questions requires **further investigation**—reviewing patterns over time, checking successful authentication events (`4624`), and examining fields like logon type, source network/host details, and account status.

## How This Applies in Real Work and Interviews

In SOC analyst, detection engineer, and security engineering interviews—including at larger or global tech teams—being clear about boundaries matters just as much as writing valid YAML. Explaining why a standalone `4625` rule starts at `level: low` and `status: experimental`, listing realistic `falsepositives` (typos, expired service credentials, misconfigured apps), and stating clearly what a single event cannot prove shows practical analytical judgment.

## What I Must Document and Remember

### What to Document in My Day 23 Notes / `docs/`

* Where my rule lives (`rules/windows/windows_failed_logon_event.yml`), its unique UUID (`f5347a96-10c0-45f1-a984-b527db7ae9d9`), and why `status` is `experimental` and `level` is `low`.

* How Windows Event ID 4625 works according to Microsoft documentation, including telemetry prerequisites (Windows auditing enabled for failed logons).

* My documented `falsepositives` and **explicitly** what a single Event ID 4625 match **cannot** prove without further investigation.

### What I Must Remember

* **Never copy an existing rule's `id`**—always generate a new UUIDv4 for a new rule.

* **Always replace placeholder `author` values** with my real GitHub username/identifier.

* **A failed logon event is not proof of compromise or intrusion**—treat it as a starting point for investigation.

## Reference Resources

* [Microsoft Learn — Event ID 4625 (An account failed to log on)](https://learn.microsoft.com/en-us/windows/security/threat-protection/auditing/event-4625)

* [SigmaHQ Rules Documentation](https://sigmahq.io/docs/basics/rules.html)

* [Sigma Rules Specification](https://sigmahq.io/sigma-specification/specification/sigma-rules-specification.html)