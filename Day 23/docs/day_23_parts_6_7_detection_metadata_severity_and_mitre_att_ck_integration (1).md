# Day 23 — Parts 6 & 7: Detection Metadata, Severity, and MITRE ATT&CK Integration

## Moving Beyond Raw Matching Logic

Once I know how to write `logsource` and `detection` conditions, it is easy to think the hardest part of a Sigma rule is finished. In reality, a detection rule is also an **operational communication tool**. When an alert fires in a SOC or shows up in a review queue, the surrounding metadata—`level`, `falsepositives`, `tags`, and ATT&CK mapping context—tells analysts how urgent the signal is, what innocent activity could trigger it, and what behavior it actually represents.

---

# Part 6 — Detection Metadata and Severity

## 6.1 Severity Levels (`level`)

### What Severity Means and Why Calibration Matters

The `level` field communicates the potential significance and urgency of a matching event so security teams know how to prioritize it. Sigma commonly uses five standard levels:

| Level | General Meaning |
| :--- | :--- |
| **`informational`** | Provides useful visibility or context, without expecting urgent investigation on its own. |
| **`low`** | Notable event with limited standalone security significance; often useful as supporting context. |
| **`medium`** | Notable or potentially suspicious activity that warrants analyst investigation. |
| **`high`** | Potentially significant activity that should trigger prompt review. |
| **`critical`** | Potentially severe activity where confidence and impact warrant immediate attention. |

### Avoiding Severity Inflation

A key discipline I need to keep in mind is **not assigning `high` or `critical` severity just because an event sounds alarming**. For example, a single Windows failed logon (`EventID: 4625`) is not automatically a `critical` security incident—users mistype passwords every day. Assigning realistic severity keeps high-priority queues meaningful instead of burying analysts in routine noise.

---

## 6.2 False Positives (`falsepositives`)

### Understanding Why Benign Activity Triggers Rules

A **false positive** happens when a detection matches activity that is actually legitimate or benign rather than the suspicious behavior the rule is meant to catch. Even technically accurate YAML logic becomes operationally useless if it fires nonstop on expected daily operations and causes alert fatigue.

Common real-world causes include:

* Normal administrative activity or maintenance scripts.
* Misconfigured services, applications, or stale cached credentials.
* Expected automated processes, scheduled tasks, or backups.
* Legitimate users making ordinary mistakes (such as typing a password wrong).
* Shared systems or jump hosts generating repeated overlapping events.

### Documenting False Positives in YAML

Sigma includes a `falsepositives:` field so I can write down expected benign scenarios right inside the rule:

```yaml
falsepositives:
  - Legitimate users entering incorrect credentials.
  - Automated services or scheduled jobs using expired credentials.
```

Thinking through false positives while writing a rule forces me to ask *who else in a normal network produces this exact log pattern* before the rule ever goes near a live queue.

---

## 6.3 Tags (`tags`)

### Organizing Rules with Standardized Taxonomies

The `tags` field associates a rule with recognized taxonomies—most commonly **MITRE ATT&CK** tags written in lowercase dot-separated notation:

```yaml
tags:
  - attack.credential_access
```

### Restraint Rule: Tags Must Be Earned by the Logic

I should **never** attach MITRE ATT&CK tags simply because a rule touches an authentication event or a security-adjacent keyword. Every tag has to be justified by what the detection logic actually observes. A single failed logon event (`EventID: 4625`) is an observation of an authentication failure—not proof of password guessing or a confirmed attack.

---

# Part 7 — MITRE ATT&CK Integration

## 7.1 How MITRE ATT&CK Fits into Detection Engineering

**MITRE ATT&CK** is a structured knowledge base of adversary tactics and techniques observed in real-world intrusions. Using it carefully in detection engineering helps defenders organize coverage, spot blind spots, and communicate clearly using a shared vocabulary:

* **Tactic:** The adversary's overall objective or goal (for example, *Credential Access* or *Execution*).
* **Technique:** The general method used to achieve that objective (for example, *Brute Force*, tracked as `T1110`).
* **Sub-technique:** A more specific variant of a technique (for example, specific sub-techniques under `T1110` such as password guessing or password spraying).

For example, repeated password-guessing behavior may relate to:

* **Tactic:** Credential Access (`attack.credential_access`)
* **Technique:** Brute Force (`attack.t1110`)

## 7.2 Why Evidence and Discipline Matter (`T1110` Example)

Looking at **Brute Force (`T1110`)** highlights an important analytical boundary: **a rule that detects a single failed authentication event should not automatically be labeled as a confirmed brute-force detection**. Brute force involves patterned or repeated credential attempts (or supporting behavioral evidence), whereas a single failure could easily be an everyday user typo.

Being disciplined about what a rule *actually* detects—and leaving out ATT&CK mappings when the underlying logic cannot justify them—keeps my detection catalogue credible and honest.

## 7.3 My Per-Rule ATT&CK Mapping Exercise

For every rule I write in today's lab, I will document clear answers to these six questions:

| Question | What I Need to Answer |
| :--- | :--- |
| **What behaviour does it detect?** | State the exact event pattern or condition the rule matches. |
| **What telemetry does it require?** | List the `logsource`, event IDs/actions, and required fields. |
| **What ATT&CK tactic is relevant?** | Identify the tactic only if supported by the rule's behavior (or state if unmapped). |
| **What technique is relevant, if justified?** | Include a technique/sub-technique ID only when genuinely justified by the detection logic. |
| **What evidence supports the mapping?** | Explain *why* the matched fields/conditions align with that technique. |
| **What cannot be concluded?** | State clearly what the rule *cannot* prove on its own (such as malicious intent or multi-attempt brute force from one event). |

If a mapping cannot be justified cleanly, I will leave it out rather than forcing an inaccurate tag.

---

## How I Will Practice Parts 6 & 7, Career Relevance, and Key Takeaways

### Step-by-Step Hands-On Practice

1. Review each rule I create today and verify its `level` matches the realistic significance of a single event match (`low` or `medium` for early lab rules rather than inflated `high`/`critical` ratings).
2. Write specific, realistic `falsepositives` entries for every rule instead of generic placeholders.
3. Complete the six-question ATT&CK mapping table for each rule before adding `attack.*` tags to the YAML file.
4. Double-check that every tag in `tags:` has a clear justification in my documentation.

### How This Applies in the Job Market (SOC & Detection Engineering)

In interviews for SOC analyst, detection engineer, and security engineering roles—including at larger or global tech companies—reviewers pay close attention to **analytical discipline**:

* Can you explain *why* a rule is rated `low` or `medium` instead of `critical`?
* Can you articulate realistic false-positive scenarios and how an analyst should triage them?
* Do you map to MITRE ATT&CK accurately, or do you over-tag weak single-event rules as confirmed attacks?

Demonstrating restraint and clarity around what a detection *can* and *cannot* prove shows strong engineering maturity.

### What to Document & What I Must Remember

* **What to document in my Day 23 notes:**
  * The five Sigma severity levels and why severity should match behavioral context rather than dramatic wording.
  * Common false-positive causes and realistic `falsepositives` entries for my rules.
  * The six-question ATT&CK mapping exercise for every rule created in the lab.
* **What I must remember:**
  * Never label a single failed logon as `critical` or as a confirmed `T1110` brute-force detection on its own.
  * Every `falsepositives` note and ATT&CK tag should help an analyst understand the rule accurately—if a tag is not justified by the logic, leave it out.

## Reference Resources

* [SigmaHQ Rules Documentation](https://sigmahq.io/docs/basics/rules.html)
* [Sigma Rules Specification](https://sigmahq.io/sigma-specification/specification/sigma-rules-specification.html)
* [Sigma Tags Appendix](https://github.com/SigmaHQ/sigma-specification/blob/main/specification/sigma-appendix-tags.md)
* [MITRE ATT&CK — Brute Force (`T1110`)](https://attack.mitre.org/techniques/T1110/)