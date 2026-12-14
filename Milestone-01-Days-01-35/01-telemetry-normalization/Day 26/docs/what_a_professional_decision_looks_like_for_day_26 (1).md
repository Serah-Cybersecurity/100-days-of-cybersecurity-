# What a Professional Decision Looks Like — Day 26 (Section 6.4)

## Why Knowing the Limits of Evidence Separates a Real Analyst from Someone Reciting Event IDs

Anyone can read an event ID or alert title off a screen and repeat a dramatic label. What separates a real security analyst—especially in SOC, detection engineering, and incident response roles at Big Tech and global teams—is knowing **what the available evidence actually supports, what remains unproven, and what action makes sense next**.

When I overclaim—for instance, treating a small set of failed authentication records as a confirmed brute-force attack or declaring a workstation compromised before checking supporting context—I create false urgency, waste response capacity, or make decisions I cannot defend under review. A disciplined decision starts by sticking strictly to the facts in front of me, keeping hypotheses labeled as hypotheses, and treating insufficient proof as an honest finding rather than a failure.

## What I Can State and Do vs. What I Cannot Conclude from Two Failed Logons

Suppose the available evidence shows only **two failed authentication/logon events** (for example, in a scenario like `NS-2026-026` involving synthetic workstation `NS-WKS-014` and account `analyst01`). Here is how I draw the line:

### What I CAN State and Do

* **State what the supplied records actually show:** I can accurately state that the available records show two failed authentication events—without adding motives, outcomes, or extra events that aren't there.

* **Investigate whether related authentication events follow:** I can check whether additional failed or successful logons (such as Windows `4625` or `4624`), logoffs (`4634`), or privilege/process events (`4672`, `4688`, Sysmon `1`/`3`/`5`) appear in the relevant time window.

* **Check whether the account and device are in scope:** I can verify whether the affected workstation (`NS-WKS-014`) and account (`analyst01`) belong in scope and whether any business, testing, or administrative context applies.

* **Investigate whether records share identifiers that justify correlation:** I can inspect whether records share correlation keys—such as `Logon ID` (`0x4A1`, `0x4A2`), `ProcessGuid` (`{TRAINING-PROC-001}`), host name, source/IP context, or UTC sequence—before claiming two events belong to the same chain.

### What I CANNOT Conclude from Those Two Records Alone

* **That an attacker was responsible:** Two failed logons do not prove who initiated the attempts or that an external or malicious actor was behind them.

* **That the account was compromised:** Failed authentication attempts do not by themselves prove that `analyst01` or any account was successfully accessed or taken over.

* **That the activity was password guessing:** Calling two failed logons "password guessing" or "brute force" leaps from an observation to an unproven explanation (a user typing a wrong password, a cached/expired credential, or a routine test could behave similarly).

* **That the workstation was compromised:** Two failed logons do not prove that `NS-WKS-014` was breached or executes unauthorized code.

* **That no other activity occurred:** Absence of further records in a limited or synthetic slice does not prove nothing else happened—telemetry might be incomplete, delayed, outside the window, or absent in a synthetic training record.

## How This Applies in Real Security Operations and Interviews

In interviews and live SOC shifts, reviewers look closely at how you reason under uncertainty:

* **Defensible triage (`P3` vs. `P1`/`P2`):** Explaining why an unconfirmed, narrow-scope signal stays in investigative triage rather than triggering a panic escalation shows calm, sound judgment.

* **Clear handovers and reports:** Writing handovers and summaries that state confirmed observations, unknowns, actions not performed, and synthetic/evidence limitations lets the next analyst pick up the case without guessing.

## What I Must Remember

* **Never treat a hypothesis or an event ID label as a proven finding.**

* **Always separate what is observed, what is inferred/hypothesized, and what remains unknown.**

* **Keep synthetic training data clearly bounded**—this exercise uses synthetic case data only and does not represent real telemetry, a real incident, or forensic chain of custody.

## Reference Resources

* [NIST SP 800-61 Rev. 3 — Incident Response Recommendations and Considerations](https://csrc.nist.gov/pubs/sp/800/61/r3/final)

* [Microsoft Learn — Basic Incident Tasks & Triage in Microsoft Sentinel](https://learn.microsoft.com/en-us/azure/sentinel/incident-navigate-triage)

* [SANS — Security Operations Center & Incident Handling Resources](https://www.sans.org/cyber-security-skills/incident-handling/)