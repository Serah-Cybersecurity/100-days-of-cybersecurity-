# Lab B — Independent Challenge (`NS-2026-027`) — Day 26

## Why Lab B Matters for Independent Triage Judgment

In **Lab B**, I moved beyond following the guided `NS-2026-026` walkthrough to tackle a new, independent scenario (`NS-2026-027` / `ALT-NS-2026-027`) with incomplete initial context. Rather than copying Lab A's case record or just swapping its ID, I designed a distinct synthetic alert involving off-hours service utility activity on fictional workstation `NS-WKS-022` and account `svc_test02`, validated the new JSON record with `src\day26\validate_case.py`, wrote a separate shift handover document (`reports\day26\handover_NS-2026-027.md`) with my answers to all seven assessment questions, and re-verified my test suite.

Everything in Lab B is **synthetic training data**—it does not represent a real organization, real user, real workstation, real security incident, or forensic chain of custody, and no containment or Windows security configuration changes were performed.

## 1. Designing and Validating the Independent Case Record (`case_NS-2026-027.json`)

For Lab B, I created a fresh synthetic scenario where alert `ALT-NS-2026-027` (`Synthetic SOC Alert Queue`, received `2026-11-27T02:18:00Z`) reported off-hours utility activity around `2026-11-27T02:15:00Z` involving workstation `NS-WKS-022` and account `svc_test02`, with incomplete telemetry attached initially.

In `data\training\day26\case_NS-2026-027.json` (saved as UTF-8 without BOM using `[System.IO.File]::WriteAllLines(..., [System.Text.UTF8Encoding]::new($false))` and verified with `Test-Path` returning `True`), I documented:

* **Case identity, status, priority, and timing:** `case_id: "NS-2026-027"`, `title: "Off-Hours Service Utility Alert ALT-NS-2026-027 on NS-WKS-022"`, `status: "Open"`, `priority: "P3"`, `owner: "analyst01"`, `created_at_utc: "2026-11-27T02:20:00Z"`, and `updated_at_utc: "2026-11-27T02:25:00Z"`.

* **Scope and synthetic entities:** Affected asset `NS-WKS-022`, account `svc_test02`, synthetic logon ID `0x8B2`, synthetic process GUID `{TRAINING-PROC-027}`, and RFC 5737 documentation IP `198.51.100.27` (explicitly labelled as a documentation address rather than a real external target).

* **Evidence discipline, reasoning separation, decision, and next actions:** Clearly labelled synthetic evidence entries (`is_original: false`), observations kept separate from competing hypotheses, `findings` kept empty (`[]`) because no compromise or cause is proven yet, a documented triage decision with timestamp (`2026-11-27T02:25:00Z`), reason, and analyst (`analyst01`), three specific and testable `next_actions`, `escalation.required: false`, and explicit `limitations`.

Running `python src\day26\validate_case.py data\training\day26\case_NS-2026-027.json` from my repository root (`C:\Users\Admin\OneDrive\Documentos\PORTFOLIO\100-days-of-cybersecurity`) succeeded (`INFO | Validation passed for case 'NS-2026-027'`) with `$LASTEXITCODE` returning `0`.

## 2. Writing the Separate Shift Handover (`reports\day26\handover_NS-2026-027.md`)

I created a dedicated handover file at `reports\day26\handover_NS-2026-027.md` (UTF-8 without BOM, `Test-Path` returning `True`) so another analyst can pick up `NS-2026-027` cleanly without asking me to reconstruct the case. In it, I covered:

* Case metadata (`NS-2026-027`, `Open`, `P3`, `NS-WKS-022` / `svc_test02`, handover timestamp `2026-11-27T02:25:00Z`, analyst `analyst01`).

* Case summary, confirmed observations (strictly what is recorded, noting missing full command lines, parent process details, and full endpoint/network logs), work completed, and current investigative assessment.

* Decision rationale, unanswered questions, evidence references, testable next actions, explicit actions not performed (no host isolation, account lock/disable, credential reset, or configuration change), and synthetic/evidence limitations.

## 3. My Answers to the Seven Independent Assessment Questions

1. **Why did I choose `P3` instead of the next higher priority?** Compromise is unconfirmed, only one workstation (`NS-WKS-022`) is named in the initial alert, and confidence is limited by missing telemetry—making `P3` more appropriate than a higher urgent tier until evidence shows active harm or broader scope.

2. **What evidence would cause me to change the priority?** Confirmed unauthorized access, privileged account abuse, active ongoing malicious execution, or activity spreading across multiple hosts would justify raising priority.

3. **What is the strongest observation in my case?** Alert `ALT-NS-2026-027` was received at `2026-11-27T02:18:00Z` for `NS-WKS-022` and `svc_test02` around `2026-11-27T02:15:00Z` while raw command-line and process/network logs were absent from the initial alert—anchoring triage around off-hours timing and missing details.

4. **Which hypothesis is most plausible, and what evidence would test it?** In a routine/test-oriented environment, an unlogged maintenance or test run under `svc_test02` is plausible to check first, tested via scheduled task/job history, owner confirmation, and process/parent-process logs around `02:15Z`.

5. **What would make me escalate the case?** Confirmed unauthorized access, sensitive system/data exposure, multi-host spread, or needing specialized incident response/containment authority.

6. **What would justify closing it?** Verified benign/expected administrative or test activity backed by matching endpoint/authentication logs and zero indicators of unauthorized access or compromise.

7. **What does my case record not prove?** It does not prove attacker intent, confirmed compromise, full network scope, or the absence of other unlogged activity.

## 4. Final Verification Check

After saving `reports\day26\handover_NS-2026-027.md`, I re-ran `python src\day26\validate_case.py data\training\day26\case_NS-2026-027.json` (`$LASTEXITCODE` = `0`) and ran `python -m unittest discover -s tests -p "test_day26_case.py" -v` from the repository root (`Ran 7 tests in 0.003s` — `OK`).

## 5. How Lab B Applies in the Job Market (Big Tech & Global Roles)

In SOC, detection/response, and security engineering interviews globally, hiring teams look for analysts who can take an incomplete, ambiguous alert and produce a structured, honest, handover-ready record—weighing impact, urgency, scope, and confidence without fabricating evidence, jumping to unverified conclusions, or taking unauthorized actions.

## 6. What I Document and What I Must Remember

### What I Document

* My independent synthetic case record (`data\training\day26\case_NS-2026-027.json`), `validate_case.py` output (`exit code 0`), separate handover report (`reports\day26\handover_NS-2026-027.md`), all seven assessment answers, and `unittest` verification (`Ran 7 tests in 0.003s` — `OK`).

### What I Must Remember

* **Never reuse `NS-2026-026` or copy Lab A's record with a different ID.**

* **Never present synthetic or unverified items as collected real evidence, use real PII, change Windows security settings/containment, or claim a confirmed incident without supporting evidence.**

* **Keep observations separate from hypotheses and state clearly what the evidence does not prove.**

## Reference Resources

* [NIST SP 800-61 Rev. 3 — Incident Response Recommendations and Considerations](https://csrc.nist.gov/pubs/sp/800/61/r3/final)

* [RFC 5737 — IPv4 Address Blocks Reserved for Documentation](https://www.rfc-editor.org/rfc/rfc5737.html)

* [Microsoft Learn — Investigate Microsoft Sentinel Incidents in Depth](https://learn.microsoft.com/en-us/azure/sentinel/investigate-incidents)

* [Python Documentation — `unittest` Framework](https://docs.python.org/3/library/unittest.html)