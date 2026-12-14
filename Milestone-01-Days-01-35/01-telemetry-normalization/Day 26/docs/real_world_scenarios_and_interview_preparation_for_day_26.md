# Real-World Scenarios and Interview Preparation (Day 26, Section 12)

## Why Practicing Scenarios Before Reading Explanations Matters

Throughout Day 26, I built and validated structured JSON case records (`data/training/day26/case_NS-2026-026.json` and `data/training/day26/case_NS-2026-027.json`), wrote `src/day26/validate_case.py` and `tests/test_day26_case.py` (all 7 tests passing in `0.002s`–`0.003s`), and drafted operational notes including `reports/day26/handover.md`, `reports/day26/case-summary.md`, `reports/day26/handover_NS-2026-027.md`, and `reports/day26/escalation_NS-2026-027.md`.

Section 12 tests how I actually apply that foundation when an interviewer or senior responder throws an ambiguous problem at me—focusing on structured reasoning, honest limits, and engineering habits rather than reciting memorized definitions.

> **Synthetic Training Note:** All case references in this document (`NS-2026-026`, `NS-2026-027`, `NS-WKS-014`, `NS-WKS-022`, `analyst01`, `svc_test02`, and RFC 5737 documentation IP `198.51.100.27`) are synthetic training identifiers used for my 100-day cybersecurity portfolio. Nothing here represents a real organization, real endpoint, real user, live security incident, or forensic chain of custody, and no containment or Windows configuration changes were performed.

## 1. Diagnostic Scenarios (`A`–`D`)

### Scenario A — Repeated Failed Authentication Events

A workstation shows several failed authentication attempts in the initial alert, with no confirmed successful logon yet and incomplete context.

#### How I Investigate
1. **Validate the event source and timestamps:** Check the source feed/log channel, compare raw and UTC timestamps, and verify whether timestamps make chronological sense.
2. **Determine whether the records refer to the same account and device:** Confirm matching host, account, logon IDs/identifiers, and source/destination context rather than assuming similarity.
3. **Check whether related successful authentication events are available:** Look across the surrounding window for successful logons or follow-on session/process activity under the same account or device.
4. **Establish whether the time range and telemetry are complete:** Verify whether full logs are present or whether records are partial/missing.

#### My Answers
1. **Initial priority and why:** I start at a standard/moderate triage priority (`P3` in our `P1`–`P4` scale, matching my approach on `NS-2026-026`) when scope is a single workstation and account, no successful unauthorized logon is confirmed yet, and context is incomplete. If a high-value account, critical system, or subsequent successful logon appears, priority can be raised according to policy.
2. **What evidence would make me escalate:** A confirmed successful authentication following the failed attempts (especially from an unusual source or off-hours window), involvement of a privileged/critical asset or service account, signs of lateral movement or suspicious process execution, or needing Tier 2/IR log visibility and containment actions beyond Tier 1 authority.
3. **Can I conclude that the account was compromised?** No. Failed authentication attempts alone do not prove that an account was compromised or that an attacker succeeded.
4. **What I write if evidence remains inconclusive:** I record the exact observed failed logon counts/timestamps, affected workstation and account, synthetic/source IDs, competing hypotheses (benign retry/typo/config issue vs. unauthorized attempts), state clearly that compromise and full telemetry are unconfirmed, keep status/priority aligned with policy (such as `Open` / `P3`), and list concrete next actions to check subsequent logons, expected user/service activity, and surrounding logs.

---

### Scenario B — Privileged Account Activity

An alert flags unusual activity involving a privileged account on a business-critical server, marked high severity by the rule, with unknown business purpose.

#### How I Investigate
1. **Verify the asset and account:** Confirm the server identity, business criticality, and the exact privileged account involved.
2. **Check whether the activity has an approved explanation:** Look for matching change tickets, scheduled maintenance, deployment windows, or on-call notes.
3. **Review the available authentication and endpoint records:** Check logon context, process creation/parent lineage, and network activity around the timestamp.
4. **Follow the organisation's escalation path:** Escalate promptly per SOC SOPs for high-criticality privileged alerts while keeping notes factual and bounded.

#### My Answers
1. **Does privileged access automatically prove malicious activity?** No. Privileged accounts are routinely used for legitimate administration, patching, and maintenance—having privilege increases potential blast radius, not automatic maliciousness.
2. **Why could the same activity have a higher priority on a critical server?** Because impact and urgency depend on asset criticality and blast radius. Disruption or compromise on a business-critical server—especially using a privileged account—can cause severe service outage, data exposure, or operational harm compared to a low-impact test machine.
3. **What decision is outside the authority of a junior analyst?** Independently disabling a privileged or employee account, isolating a production/critical server, shutting down a critical server, modifying firewall rules, resetting credentials, deleting files/logs, or notifying external parties without explicit authorization.
4. **What I include in the handover:** Server name, privileged account, alert ID, and UTC timestamps; confirmed observations vs. unknown business purpose; change-window and log checks completed so far; specific unanswered questions; current priority/escalation status; and explicit confirmation that no unauthorized containment or system changes were performed.

---

### Scenario C — Duplicate Alerts

A SIEM generates multiple alerts for what looks like the same host and time window, and it is unclear whether they represent separate events or duplicates.

#### How I Investigate
1. **Compare source event identifiers:** Inspect underlying event IDs, record IDs, correlation identifiers (`Logon ID`, `ProcessGuid`), rule names, and source fields.
2. **Check timestamps and asset identifiers:** Compare `source_timestamp`, `normalised_timestamp_utc`, hostnames, and accounts across the alerts.
3. **Determine whether the alerts are duplicates or separate signals:** Decide whether they reflect the same underlying activity/session or distinct events occurring close together.
4. **Preserve the relationships between the alerts and the case:** Link all related alert IDs to the case record and document how they relate.

#### My Answers
1. **Why it is dangerous to assume several alerts mean several incidents:** Multiple alerts can fire from one underlying activity or overlapping/noisy rules, creating false urgency, fragmenting evidence across separate cases, and wasting response time.
2. **How I document linked alerts:** Group them under a single case where appropriate, record every related alert ID, timestamp, and source rule in the case notes, and explain whether they share underlying events/identifiers or represent distinct activity in the same window.
3. **What happens if you close duplicates without recording their relationship:** Future reviewers lose visibility into which alerts were already reviewed, correlation links across alert IDs are broken, and if a related alert later proves significant, prior context can be missed.

---

### Scenario D — Incomplete Evidence

A security tool reports suspicious activity, but expected logs for part of the timeframe or source are missing, and the reason is unknown.

#### How I Investigate
1. **Establish the collection scope:** Identify which hosts, accounts, log sources, and UTC time ranges were expected versus present.
2. **Identify the missing source and time period:** Pinpoint exact gaps in log channels or time windows.
3. **Check whether another approved source contains relevant records:** Check adjacent authorized logs/telemetry for corroborating context.
4. **Record the limitation and escalate if the risk warrants it:** Document the visibility gap explicitly in `limitations` and escalate if alert risk or missing telemetry warrants higher-tier review.

#### My Answers
1. **Does missing telemetry mean that nothing happened?** No. Missing logs or incomplete telemetry are not proof that no activity occurred.
2. **How I explain the evidence gap:** I state the exact source, asset/account, and UTC window that lack records, note that the reason for the gap is currently unverified, and explain that available evidence cannot prove either benign authorization or malicious compromise.
3. **What the next analyst should do:** Check log collection/forwarding health for the affected host and time range, inspect other approved telemetry sources for corroborating events, re-evaluate priority/escalation based on risk, and avoid closing as benign/no activity without supporting evidence.

---

## 2. Interview Preparation Questions

### Technical
1. **Difference between an event, an alert, a case, and an incident:** An *event* is a discrete observable record of system/network activity; an *alert* is a rule/analytic notification that something potentially interesting or suspicious occurred; a *case* is a structured investigation record tracking triage, evidence, hypotheses, decisions, and handover; and an *incident* is a confirmed or declared security event with actual or verified potential adverse impact requiring coordinated response.
2. **Why use structured fields in a case record:** Structured fields enforce consistent schema and types, enable automated validation (`validate_case.py`) and unit testing (`test_day26_case.py`), prevent omitted required data (`case_id`, `status`, `priority`, UTC timestamps, `limitations`), and make records machine-readable and reproducible.
3. **Why UTC is useful for case management:** UTC avoids local timezone and daylight-saving ambiguity, allowing consistent timeline ordering across endpoints, servers, cloud logs, and global teams—while still preserving `source_timestamp` when raw fidelity is needed.
4. **Difference between evidence and a finding:** *Evidence* is a record or item (such as a log file, alert payload, or case file) that can be examined and referenced; a *finding* is a conclusion or determination backed by reviewed evidence, kept separate from raw *observations* and untested *hypotheses*.
5. **Why a SHA-256 hash is useful, and what it does not prove:** A SHA-256 digest verifies file **integrity** (whether bytes changed since hashing). It **does not prove** whether a file or log is benign or malicious, who created it, or full forensic chain of custody on its own.

### Operational
1. **What a Tier 1 analyst should do on a high-severity alert:** Follow the approved workflow—intake and check duplicates, scope affected assets/accounts, validate underlying telemetry, review surrounding context, apply the priority matrix, document observations and evidence clearly, decide within Tier 1 authority, escalate concisely with a clear request when needed, and avoid unauthorized containment actions.
2. **Factors that influence case priority:** Impact, urgency, scope, and evidence confidence (evaluated together rather than copying a raw alert label blindly).
3. **When to escalate a case:** When evidence points to unauthorized access, privilege abuse, lateral movement, or sensitive/critical asset impact; when ambiguous high-risk activity requires deeper Tier 2/IR investigation; or when actions requiring higher authority/containment are needed.
4. **What makes a good handover:** Clear, neutral, self-contained notes that let another analyst continue without asking you to reconstruct the case—covering status/priority, summary, confirmed observations, work completed (including validation/tests), current assessment, unanswered questions, evidence references, testable next actions, actions *not* performed, and limitations.
5. **Why document actions that were not performed:** It prevents duplicate effort, clarifies the actual state of the host/account (such as confirming no isolation, account disablement, or configuration change occurred), and demonstrates adherence to evidence-preservation and authorization guardrails.

### Engineering
1. **Why valid JSON is not necessarily a valid case record:** Valid JSON only means syntactically parseable JSON (`json.loads` succeeds); a JSON object can still be missing required case fields, have invalid `status`/`priority` values, contain naive non-UTC timestamps, or use wrong types (like a string where a boolean is required).
2. **Difference between syntax, structural, and semantic validation:** *Syntax* validation checks formatting/grammar (valid JSON); *structural* validation checks required keys, types, nesting, and allowed formats/values (including strict boolean checks and ISO-8601 UTC format); *semantic* validation checks logical meaning and rule/field consistency.
3. **Why a validator should return meaningful exit codes:** Exit codes (`0` for valid, `1` for validation failure, `2` for file/parse/usage errors, matching my `validate_case.py` workflow) allow PowerShell, shell scripts, and automation pipelines to distinguish validation failures from file or syntax errors cleanly.
4. **Why unit tests are important for case-processing automation:** Unit tests (`tests/test_day26_case.py`) automatically verify edge cases (invalid statuses/priorities, missing fields, non-UTC timestamps, wrong types, and `copy.deepcopy()` fixture isolation) and prevent regressions when code changes.
5. **How to prevent one malformed case from stopping batch processing:** Catch and log errors per record inside `try / except` with the file path/case ID and error reason, track failures/non-zero batch status cleanly, and continue processing remaining items (or quarantine invalid files) rather than aborting the entire batch on one bad record.

## 3. The Hardest Question: Closing a Case Under Uncertainty

> **Question:** *You are unable to establish whether an account was compromised. Your manager asks whether the case can be closed. What do you say, and what information do you need before making a recommendation?*

### How I Answer This
I don't pretend uncertainty is gone or label an unverified case a *"false positive"* just to clear the queue. Instead, I lay out five things clearly:

1. **What the evidence shows and does not prove:** State the exact observations reviewed so far and be explicit that current evidence neither proves unauthorized account compromise nor confirms benign/authorized activity.
2. **Remaining risk and visibility gaps:** Explain the account/asset context, potential impact if compromise occurred, and any missing logs or time windows—noting that missing telemetry is not proof of no compromise.
3. **What information I need before recommending closure:** Specify the exact missing evidence needed—such as relevant authentication, endpoint, and network records across the time window, verification with the account/service owner on expected behavior, cross-host scope checks, and confirmation that log collection was functioning.
4. **Applicable closure policy:** Check what organizational policy allows for inconclusive or unverified cases (for example, whether closing as benign requires documented corroborating evidence of authorized activity, or whether a specific `Inconclusive`/monitoring disposition with documented rationale applies).
5. **Decision authority:** Clarify who holds authority to approve closing or keeping the case open under policy (such as whether a lead, manager, or Tier 2 reviewer must sign off when compromise remains unverified).

## 4. How Section 12 Applies in the Job Market (Big Tech & Global Roles)

In SOC Analyst, Detection & Response, and Security Engineering interviews globally, scenario questions are used to test **structured reasoning under uncertainty**:

* Hiring managers look for analysts who separate observations from hypotheses, name exact evidence needed to test a claim, avoid overclaiming from failed logons/privileged access/duplicate alerts, and never treat missing logs as proof of absence.

* Pairing those habits with concrete engineering artifacts—like `validate_case.py`, `test_day26_case.py`, `case_NS-2026-026.json`, and `case_NS-2026-027.json`—shows both investigative judgment and practical technical rigor.

## What I Must Remember

* **Never treat failed logons, privileged access, duplicate alerts, or missing logs as automatic proof**—verify evidence, check context, and state what is unproven.

* **Never close an inconclusive case as benign without supporting evidence**, and **always clarify needed information, closure policy, and decision authority**.

* **Keep validation layered (syntax, structural, semantic), return meaningful exit codes, isolate test fixtures (`copy.deepcopy()`), and handle malformed records safely in batch workflows.**

## Reference Resources

* [NIST SP 800-61 Rev. 3 — Incident Response Recommendations and Considerations for Cybersecurity Risk Management](https://csrc.nist.gov/pubs/sp/800/61/r3/final)

* [NIST Cybersecurity Framework (CSF) 2.0](https://www.nist.gov/cyberframework)

* [Microsoft Learn — Investigate Microsoft Sentinel Incidents in Depth](https://learn.microsoft.com/en-us/azure/sentinel/investigate-incidents)

* [Python Documentation — `unittest` Framework](https://docs.python.org/3/library/unittest.html)