# Building My Third Sigma Rule: Windows Authentication Events of Interest

## Practicing Multi-Value Matching with a YAML List

After writing two single-value Windows authentication rules—one for failed logons (`EventID: 4625`) and one for account lockouts (`EventID: 4740`)—I moved on to building a third rule at `rules/windows/windows_authentication_events_of_interest.yml`. This time, my goal was practicing how to match **multiple values on a single field** using a YAML list and paying close attention to what kind of rule I was actually creating.

## The Rule I Created

I saved this rule at `rules/windows/windows_authentication_events_of_interest.yml`:

```
title: Windows Authentication Events of Interest
id: c528c8d9-782b-46cb-9800-ba5042d55ce0
status: experimental
description: Identifies selected Windows authentication events for further analysis.
author: Serah-Cybersecurity
date: 2026-11-08
logsource:
  product: windows
  service: security
detection:
  selection:
    EventID:
      - 4624
      - 4625
  condition: selection
falsepositives:
  - Normal authentication activity.
level: informational


```

## What It Detects and How the List Logic Works

This rule targets Windows Security logs (`product: windows`, `service: security`) and looks for two specific event IDs:

* **Event ID 4624:** Successful account logon on a Windows system.

* **Event ID 4625:** Failed account logon on a Windows system.

In Sigma, putting a list of values under one field (`EventID:`) means **logical `OR`**. So `selection` matches an event if `EventID` is `4624` **or** `4625`. That is a really helpful distinction to keep straight: when a single field has a list of values, it acts like `OR` (unless a modifier like `|all` is used), whereas adding multiple different fields inside the same selection block joins them with `AND`.

## Why This Rule Is `informational` and Educational

Because both successful logons (`4624`) and failed logons (`4625`) happen constantly during normal everyday work, this rule is **not** a high-confidence threat detection. Setting `level: informational` and `status: experimental` matches what it actually is: a learning and visibility example for seeing how multi-value selection lists work and how authentication events appear in logs.

In a real production environment, a detection rule needs a **clear, focused security objective** rather than acting as a broad catch-all for routine logins. Once I understand how `4624` and `4625` behave, I can narrow detections later using specific logon types, unusual source/target relationships, sequences of events, or other high-signal indicators.

## How I Built and Validated It Step by Step

1. **Generated a fresh UUIDv4:** Inside `~/cybersecurity-journey/day-23` with `.venv` active, I ran Python to generate a new UUID (`c528c8d9-782b-46cb-9800-ba5042d55ce0`) for this rule.

2. **Wrote the rule and checked YAML syntax:** I created `rules/windows/windows_authentication_events_of_interest.yml`, set `author` to `Serah-Cybersecurity`, checked the list indentation under `EventID:`, and ran `yaml.safe_load` to confirm the file parsed cleanly with `EventIDs: [4624, 4625]`.

## How This Applies in Real Work and Interviews

In SOC analyst, detection engineer, and security engineering interviews—including at larger or global tech companies—knowing *when not to alert* is a big deal. Being able to explain why a broad `4624`/`4625` visibility rule belongs at `informational` rather than generating alert noise, and why production rules need a specific security objective, shows practical engineering judgment.

## What I Must Document and Remember

### What to Document in My Day 23 Notes / `docs/`

* Rule file path (`rules/windows/windows_authentication_events_of_interest.yml`), my unique UUIDv4 (`c528c8d9-782b-46cb-9800-ba5042d55ce0`) and GitHub author tag (`Serah-Cybersecurity`), how a YAML list on one field evaluates as logical `OR`, why `level: informational` fits an exploratory/educational rule, and why production rules need a concrete security objective.

### What I Must Remember

* A list of values on a single field in Sigma = `OR`.

* Always generate a new UUIDv4 and replace placeholder author text for every rule you create.

* Broad visibility rules (`informational`) are for learning, context, or correlation—not standalone incident alerts.

## Reference Resources

* [SigmaHQ Rules Documentation](https://sigmahq.io/docs/basics/rules.html)

* [Sigma Rules Specification](https://github.com/SigmaHQ/sigma-specification/blob/main/specification/sigma-rules-specification.md)

* [Microsoft Learn — Event 4624 (An account was successfully logged on)](https://learn.microsoft.com/en-us/previous-versions/windows/it-pro/windows-10/security/threat-protection/auditing/event-4624)

* [Microsoft Learn — Event 4625 (An account failed to log on)](https://learn.microsoft.com/en-us/previous-versions/windows/it-pro/windows-10/security/threat-protection/auditing/event-4625)