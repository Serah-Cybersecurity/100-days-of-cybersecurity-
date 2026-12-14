# Case Summary — NS-2026-027

> **Training Notice:** This scenario, dataset, host (`NS-WKS-022`), account (`svc_test02`), identifiers, and documentation IP (`198.51.100.27`) are completely synthetic training records created for cybersecurity triage practice—not a real organization, user, endpoint, or security incident.

---

## 1. Case ID and Title
* **Case ID:** `NS-2026-027`
* **Title:** Off-Hours Service Utility Alert ALT-NS-2026-027 on NS-WKS-022
* **Alert ID & Source:** `ALT-NS-2026-027` from `Synthetic SOC Alert Queue` (event around `2026-11-27T02:15:00Z`, alert received `2026-11-27T02:18:00Z`, case created `2026-11-27T02:20:00Z`, case updated `2026-11-27T02:25:00Z`, owner `analyst01`).

## 2. Initial Priority and Selection Rationale
* **Initial Priority:** `P3`
* **Why I Selected `P3`:** I chose `P3` rather than a higher severity tier because compromise is unconfirmed, the initial alert points to a single workstation (`NS-WKS-022`) and account (`svc_test02`), and my confidence is constrained by missing command-line, parent-process, and raw log details. At the same time, because the activity occurred off-hours (`2026-11-27T02:15:00Z`) with incomplete context, `P3` keeps it queued for timely verification without overstating risk ahead of evidence.

## 3. Current Status
* **Current Status:** `Open` (in initial triage / awaiting log and owner verification; `findings` remains empty `[]` and `escalation.required` is `false`).
* **Validation & Test State:** `data/training/day26/case_NS-2026-027.json` passed `python src\day26\validate_case.py data\training\day26\case_NS-2026-027.json` with `$LASTEXITCODE` equal to `0`, and `python -m unittest discover -s tests -p "test_day26_case.py" -v` passed all 7 tests (`OK` in `0.003s`).

## 4. Asset and Account Scope
* **Affected Assets:** `["NS-WKS-022"]`
* **Accounts:** `["svc_test02"]` (case owner/analyst recorded as `analyst01`)
* **Associated Identifiers & IP:**
  * **Logon IDs:** `["0x8B2"]`
  * **Process GUIDs:** `["{TRAINING-PROC-027}"]`
  * **IP Addresses:** `["198.51.100.27"]` (RFC 5737 documentation IP address)

## 5. Observations
Strictly reflecting what is recorded in `data/training/day26/case_NS-2026-027.json` and shown in the initial alert context:
* Alert `ALT-NS-2026-027` was received at `2026-11-27T02:18:00Z` referencing off-hours activity around `2026-11-27T02:15:00Z` on workstation `NS-WKS-022` under account `svc_test02`.
* The synthetic record lists `logon_id` `0x8B2`, `process_guid` `{TRAINING-PROC-027}`, and IP address `198.51.100.27`.
* Full command lines, parent process chains, and raw endpoint authentication, process creation, or network logs are not attached in the initial alert record.
* No confirmed findings (`findings: []`) or active host containment actions are recorded.

## 6. Hypotheses
Plausible explanations that still need testing, kept separate from observations:
* **Hypothesis 1 (Authorized Maintenance or Automated Test):** An authorized scheduled maintenance job or automated testing script executed under `svc_test02` on `NS-WKS-022` around `2026-11-27T02:15:00Z` without an updated maintenance calendar entry.
* **Hypothesis 2 (Unauthorized Execution):** An unauthorized user or script executed activity using `svc_test02` on `NS-WKS-022` around `2026-11-27T02:15:00Z` without prior approval.

## 7. Evidence Reviewed
* **`EV-027-001`** (`data/training/day26/case_NS-2026-027.json` | `type: synthetic_alert_record` | `is_original: true` | `collected_at_utc: 2026-11-27T02:20:00Z`): Synthetic alert summary payload for `ALT-NS-2026-027` referencing `NS-WKS-022` and `svc_test02` around `2026-11-27T02:15:00Z`.
  * *Limitation:* Synthetic training alert record only; lacks full command line, parent process chain, and network connection logs.
* **`EV-027-002`** (`reports/day26/handover_NS-2026-027.md` | `type: triage_handover_note` | `is_original: false` | `collected_at_utc: 2026-11-27T02:25:00Z`): Derived shift handover note capturing initial alert metadata, observations, hypotheses, decision reasoning, and telemetry gaps.
  * *Limitation:* Derived analyst summary of synthetic training data; does not add independent raw endpoint or identity logs.

## 8. Decisions and Reasoning
* **Decision (`2026-11-27T02:25:00Z`, `analyst01`):** Keep `status` as `Open` and `priority` at `P3`, do not escalate yet (`escalation.required: false`), and leave `findings` empty (`[]`) while continuing structured triage.
* **Why Not Close or Escalate Prematurely:** Closing the case now would ignore an off-hours alert (`02:15Z`) with missing command-line, parent-process, and log context before checking owner/schedule details or host telemetry. Conversely, escalating as a confirmed incident or taking containment actions right now would go beyond the evidence, since there is no confirmed unauthorized access, privilege abuse, or multi-host spread in the record.

## 9. Outstanding Questions
* Did an authorized maintenance task or automated test run under `svc_test02` on `NS-WKS-022` near `2026-11-27T02:15:00Z`?
* What exact process image, command line, parent process, logon details, and network connections (if any) are recorded around `2026-11-27T02:15:00Z` on `NS-WKS-022` for `svc_test02`, `0x8B2`, and `{TRAINING-PROC-027}`?
* Does `svc_test02` or `198.51.100.27` appear on any other workstations, identity logs, or network logs around that timeframe?
* What is the normal off-hours baseline for `svc_test02` and `NS-WKS-022`?

## 10. Recommended Next Actions
1. **Query host security and endpoint telemetry around `2026-11-27T02:15:00Z`** on `NS-WKS-022` for account `svc_test02`, logon ID `0x8B2`, and process GUID `{TRAINING-PROC-027}` to inspect process creation, parent process, and authentication details.
2. **Verify schedule and ownership** with the system or service owner for `svc_test02` and `NS-WKS-022` to confirm whether an unlogged maintenance job or test script ran around `02:15Z`.
3. **Check cross-host and network scope** across other endpoints, authentication logs, and network telemetry for `svc_test02` and `198.51.100.27`, then update `case_NS-2026-027.json` (`observations`, `hypotheses`, `findings`, `decisions`, `updated_at_utc`) and re-run `validate_case.py` and `test_day26_case.py` if new evidence is added.

---

### Record Boundaries & Limitations
* This summary does not establish attacker intent, confirmed compromise, full network scope, or the absence of other unlogged activity.
* No Windows security settings were altered and no containment actions were taken in this synthetic training exercise.
* `validate_case.py` checks JSON syntax, required structure, and allowed status/priority/UTC timestamp rules rather than deep nested validation, timestamp ordering, file hashes, or access controls.