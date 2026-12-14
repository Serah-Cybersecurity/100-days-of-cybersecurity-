# Detection Engineering Beyond Individual Events: Patterns, Correlation, and Sequence

## Why Single Events Only Tell Part of the Story

Writing rules that match a single event—like `EventID: 4625` or `EventID: 4740`—is a great starting point, but real investigations rarely hinge on just one isolated log line. When I look at how logs behave over time, an individual event tells me *what* was recorded at a point in time, while the surrounding sequence helps me understand *how* different records fit together.

Consider this hypothetical timeline of authentication events:

| Time | Event |
| :--- | :--- |
| `09:00` | Failed authentication |
| `09:01` | Failed authentication |
| `09:02` | Failed authentication |
| `09:03` | Account lockout |
| `09:05` | Successful authentication |

If I only look at each record by itself, I see three failed attempts, a lockout at `09:03`, and a successful login two minutes later at `09:05`. Looking at the sequence together raises much richer questions for an investigation: Why did failures happen at `09:00`, `09:01`, and `09:02`? What triggered the lockout at `09:03`? And how did a successful authentication occur at `09:05` so soon after a lockout?

## Event Detection vs. Behavioural Detection vs. Correlation

As I move further into detection engineering, I find it helpful to separate three distinct ways of thinking about detections:

### Event Detection
**Event detection** targets a specific, individual event record that matches defined fields or values—for example, matching `EventID: 4625` whenever a failed logon is logged. It is clean, concrete, and easy to test, but by itself it only flags that single record.

### Behavioural Detection
**Behavioural detection** focuses on a **pattern or trend over time** rather than a single isolated event. Examples include:

* Repeated failed authentication attempts rather than a one-off typo.

* An unusual number or burst of account lockouts.

* Unexpected shifts in authentication patterns across time, accounts, or systems.

### Correlation
**Correlation** brings **related pieces of evidence** together so an analyst or detection engine can evaluate how events connect across a sequence:

```
Failed authentication events
          |
          v
Account lockout event
          |
          v
Subsequent successful login
          |
          v
Investigation of event sequence
```

In the `09:00`–`09:05` example, correlation is the mindset of connecting the earlier failed authentications, the account lockout at `09:03`, and the later successful authentication at `09:05` to evaluate the full story rather than treating each timestamp in isolation.

## Why Proximity Alone Is Not Proof

One rule I want to keep front and center is **never assuming two events are connected just because their timestamps are close together**. Two logs occurring a minute or two apart in a busy environment might be completely unrelated—for example, one user locking their account on a workstation while an automated service or a different account authenticates elsewhere.

To link events reliably during correlation or investigation, I need:

* **Shared identifiers:** Such as the same username, target account, source IP address, workstation/host name, or session/correlation ID where available.

* **Accurate timestamps:** Proper time normalization, time-zone awareness, and awareness of logging delays or clock skew across sources.

* **Contextual fields:** Details like logon type, authentication package, caller process/machine, or administrative/operational activity that explain whether the events actually belong together.

## Sigma Correlation Rules: Understanding the Concept First

Sigma also has a formal **correlation specification** that goes beyond matching single events by defining correlation logic (such as counting events or distinct values within a `timespan`, or checking multi-event/ordered relationships across referenced rules). At a high level, common correlation concepts include:

* **`event_count`:** Counting how many matching events occur within a defined time window (`timespan`), often grouped by relevant fields.

* **`value_count`:** Counting how many distinct values of a field appear within a time window.

* **`temporal`:** Checking whether multiple referenced detection conditions occur within the same time window.

* **`temporal_ordered`:** Checking whether referenced conditions occur within a time window in a specific order—while keeping in mind practical caveats around timestamp ordering, clock differences across systems, and backend support.

For Day 23, my goal is to **understand these concepts clearly** rather than rushing to write complex correlation rules right away. Building strong habits around individual rules, field mappings, false positives, and testing first will give me a much steadier foundation before I take on multi-event correlation logic.

## How This Applies in Real Work and Interviews

In SOC analyst, detection engineer, and security engineering interviews—including at larger or global tech organizations—interviewers pay close attention to how you reason across timelines without jumping to conclusions. Being able to explain the difference between single-event matching, behavioral patterns, and correlation—and why shared identifiers, timestamps, and context matter more than timestamp proximity alone—reflects disciplined, real-world analytical thinking.

## What I Must Document and Remember

### What to Document in My Day 23 Notes / `docs/`

* The difference between **event detection**, **behavioural detection**, and **correlation**.

* My walkthrough of the `09:00`–`09:05` sample sequence (failed authentications, account lockout at `09:03`, and subsequent successful authentication at `09:05`).

* Why timestamp proximity alone is not proof without matching **identifiers**, **timestamps**, and **contextual fields**.

* A high-level note on Sigma correlation concepts (`event_count`, `value_count`, `temporal`, `temporal_ordered`) and why mastering individual rules and testing comes first.

### What I Must Remember

* Single events show *what* occurred in a record; correlation helps evaluate *how* related events connect.

* Always check matching identifiers, timestamps, and context—never assume events are linked just because they're near each other in time.

* Nail single-event rules, field mapping, and testing before tackling complex correlation logic.

## Reference Resources

* [SigmaHQ Correlations Documentation](https://sigmahq.io/docs/meta/correlations.html)

* [Sigma Correlation Rules Specification (GitHub)](https://github.com/SigmaHQ/sigma-specification/blob/main/specification/sigma-correlation-rules-specification.md)

* [SigmaHQ Blog — Introducing Sigma Correlations](https://blog.sigmahq.io/introducing-sigma-correlations-52fe377f2527)