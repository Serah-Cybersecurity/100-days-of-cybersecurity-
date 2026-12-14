# Building My Second Sigma Rule: Windows Account Lockout Event Observed

## Expanding Beyond a Single Failed Logon

After writing my first Sigma rule for Windows Security Event ID 4625 (failed logons), my next step was creating a second rule focused on **Windows Security Event ID 4740**—which Windows logs when an account gets locked out after crossing the configured failed-authentication threshold.

Pairing an account lockout rule with a failed logon rule starts building a much clearer picture of how authentication events relate to one another. When an account is locked out, something crossed a threshold on a system—and looking at the sequence of events around that moment helps me understand what actually happened rather than guessing from a single event.

## The Rule I Created

I saved my second rule at `rules/windows/windows_account_lockout_event.yml`:

```
title: Windows Account Lockout Event Observed
id: 8a365057-89cc-457c-b1d6-fb08df7dc6be
status: experimental
description: Identifies Windows Security account lockout events. Analysts should review the affected account, surrounding authentication activity and legitimate operational explanations.
references:
  - https://learn.microsoft.com/en-us/windows/security/threat-protection/auditing/event-4740
author: Serah-Cybersecurity
date: 2026-11-08
logsource:
  product: windows
  service: security
detection:
  selection:
    EventID: 4740
  condition: selection
falsepositives:
  - Users repeatedly entering incorrect credentials.
  - Applications using outdated stored credentials.
  - Legitimate account management activity.
level: medium

```

## Why This Rule Uses `medium` Severity and Clear False Positives

* **`level: medium`:** Compared to a single isolated failed logon (`level: low`), an account lockout has reached a threshold that blocks account access and often disrupts work or points to repeated authentication attempts. Setting `level: medium` reflects that it warrants investigation while still recognizing that context is needed before calling it a confirmed incident.

* **`status: experimental`:** This rule is still part of my lab build and testing workflow, so marking it `experimental` sets accurate expectations.

* **`falsepositives`:** Accounts get locked out legitimately all the time—when users repeatedly type the wrong password, when an application or device still has an old/cached password stored after a password change, or during routine account administration. Documenting these right inside the rule keeps triage grounded.

## How I Created and Validated It Step by Step

1. **Generated a unique UUIDv4:** Inside my project directory with `.venv` active, I generated a brand-new UUID (`8a365057-89cc-457c-b1d6-fb08df7dc6be`) specifically for this rule.

2. **Created `rules/windows/windows_account_lockout_event.yml`:** I wrote out the YAML fields cleanly using consistent spaces, added my GitHub handle (`Serah-Cybersecurity`) under `author`, set `logsource` to `product: windows` and `service: security`, and set `EventID: 4740` under `detection.selection`.

3. **Validated YAML parsing:** I ran `yaml.safe_load` in Python to verify the file loads cleanly with no syntax or indentation issues.

## Sequencing Events During an Investigation

One of the biggest habits I want to build is looking at **the sequence of events** around an account lockout instead of treating Event ID 4740 by itself. During review, an analyst can examine:

1. **Failed logon events** leading up to the lockout (to see patterns, timing, or affected accounts).

2. **Account lockout events** (`4740`) to see when the lockout occurred and which account/source was recorded.

3. **Successful authentication events** before or after the lockout to see if valid access occurred or resumed.

4. **Account activity after the lockout** once unlocked or recovered, to check for unusual actions.

5. **Relevant identity and endpoint records** (such as workstation/caller details, password updates, or service/application behavior) to separate routine credential friction from suspicious activity.

## How This Applies in Real Work and Interviews

In SOC analyst, detection engineer, and security engineering interviews—including at larger or global tech teams—interviewers like seeing that you think in **timelines and context**. Explaining why a lockout is `medium` severity, why stale saved credentials or repeated typos are realistic false positives, and how you sequence failed logons, lockouts, successful logons, and post-lockout activity shows practical investigative discipline.

## What I Must Document and Remember

### What to Document in My Day 23 Notes / `docs/`

* Rule path (`rules/windows/windows_account_lockout_event.yml`), unique UUID (`8a365057-89cc-457c-b1d6-fb08df7dc6be`), why `level` is `medium` and `status` is `experimental`, documented false positives, and how an analyst sequences related authentication and endpoint events during review.

### What I Must Remember

* Generate a unique UUIDv4 per rule, replace placeholder author names, and connect lockouts to surrounding context instead of treating them in isolation.

## Reference Resources

* [Microsoft Learn — Event 4740](https://learn.microsoft.com/en-us/previous-versions/windows/it-pro/windows-10/security/threat-protection/auditing/event-4740)

* [SigmaHQ Rules Documentation](https://sigmahq.io/docs/basics/rules.html)