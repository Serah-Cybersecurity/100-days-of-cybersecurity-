# Security Case Triage Methodology — Lab B (`NS-2026-027`)

## Purpose

This document describes the repeatable method I follow to register a new security alert as a structured case, validate its fields and structure, assess initial risk without relying on guesswork, separate direct observations from interpretations and hypotheses, document honest limitations, and hand off or decide on the case cleanly for **Lab B (`NS-2026-027`)**.

Running `src\day26\validate_case.py` and `tests\test_day26_case.py` verifies JSON syntax, required fields, allowed status/priority values, and UTC timestamp formatting—not whether activity is benign or malicious. Having a clear triage methodology keeps me from jumping to conclusions, copying a raw alert label without checking context, or leaving handovers that another analyst cannot act on.

## Scope

This learning exercise uses **synthetic Windows security case information only**. It does not describe a real organization, real user, real endpoint, real security incident, or forensic chain of custody, and no containment or Windows security configuration changes are performed in this exercise.

## Intake

* **Alert ID:** `ALT-NS-2026-027`

* **Alert source:** `Synthetic SOC Alert Queue`

* **Alert received time:** `2026-11-27T02:18:00Z`

* **Case ID:** `NS-2026-027`

* **Initial owner:** `analyst01`

## Validation

* **Is the alert source identified?** Yes—`Synthetic SOC Alert Queue` with alert ID `ALT-NS-2026-027` and timestamps (`received_at_utc: "2026-11-27T02:18:00Z"`, `created_at_utc: "2026-11-27T02:20:00Z"`, `updated_at_utc: "2026-11-27T02:25:00Z"`).

* **Are the timestamps understandable?** Yes—all recorded timestamps use explicit ISO-8601 UTC (`Z`), and I keep event/alert timing separate from collection, creation, update, and handover times.

* **Are the affected assets identified?** Yes—fictional workstation `NS-WKS-022` and account `svc_test02` are identified, alongside synthetic `logon_id` `0x8B2`, `process_guid` `{TRAINING-PROC-027}`, and RFC 5737 documentation IP `198.51.100.27`.

* **Are duplicate alerts possible?** Yes—in live alert queues, duplicate or related alerts can occur; for `NS-2026-027`, I track `ALT-NS-2026-027` and check whether additional records exist for `NS-WKS-022` or `svc_test02` around `2026-11-27T02:15:00Z`.

* **Are required fields present?** Yes—`data\training\day26\case_NS-2026-027.json` was written as UTF-8 without BOM (`Test-Path` = `True`) and passed `python src\day26\validate_case.py data\training\day26\case_NS-2026-027.json` with `$LASTEXITCODE` = `0`, while `python -m unittest discover -s tests -p "test_day26_case.py" -v` passed all 7 tests (`Ran 7 tests in 0.003s` — `OK`).

## Initial risk assessment

### Impact

Single synthetic workstation (`NS-WKS-022`) and account (`svc_test02`) are in scope initially, with no confirmed compromise of a critical service, sensitive data, or broader infrastructure in the alert record.

### Urgency

Moderate/standard (`P3`)—the alert flags off-hours utility activity around `2026-11-27T02:15:00Z` with incomplete initial context, so prompt structured review makes sense without treating it as a confirmed active incident yet.

### Scope

Bounded initially to one workstation (`NS-WKS-022`) and one account (`svc_test02`), referencing synthetic `0x8B2`, `{TRAINING-PROC-027}`, and documentation IP `198.51.100.27`, with no multi-host spread established in the initial record.

### Confidence

Low-to-moderate for maliciousness—schema validation passes and unit tests succeed, but raw command lines, parent process details, full endpoint/network logs, and historical baseline context for `svc_test02` or `NS-WKS-022` are absent initially.

## Evidence review

* **Synthetic alert & case record (`data/training/day26/case_NS-2026-027.json`):** Supports the case metadata (`NS-2026-027`), alert metadata (`ALT-NS-2026-027`, `2026-11-27T02:18:00Z`), off-hours activity timestamp (`2026-11-27T02:15:00Z`), synthetic entities (`NS-WKS-022`, `svc_test02`, `0x8B2`, `{TRAINING-PROC-027}`, documentation IP `198.51.100.27`), initial observations/hypotheses, `P3` decision rationale, next actions, and explicit synthetic/evidence limitations.

* **Validation & unit test / handover records (`validate_case.py`, `test_day26_case.py`, `reports/day26/handover_NS-2026-027.md`):** Support verification that `case_NS-2026-027.json` is structurally and semantically valid (`$LASTEXITCODE` = `0`), unit tests pass (`Ran 7 tests in 0.003s` — `OK`), and a separate shift handover with assessment answers exists (`Test-Path` = `True`). Neither item provides original raw endpoint telemetry or proves malicious or benign activity.

## Findings

### Direct observations

* Alert `ALT-NS-2026-027` (`Synthetic SOC Alert Queue`) was received at `2026-11-27T02:18:00Z` regarding off-hours utility activity around `2026-11-27T02:15:00Z` involving `NS-WKS-022` and `svc_test02`, with incomplete telemetry initially attached.

* The case record lists synthetic identifiers `0x8B2`, `{TRAINING-PROC-027}`, and RFC 5737 documentation IP `198.51.100.27`, keeps `findings` empty (`[]`), sets `escalation.required` to `false`, and passes `validate_case.py` (`$LASTEXITCODE` = `0`).

### Interpretations

* Because raw command lines, parent process details, full endpoint/network logs, and historical baseline context are absent from the initial record, the available evidence does not prove attacker intent, confirmed compromise, full network scope, or the absence of other unlogged activity.

* Treating insufficient proof as an unconfirmed finding rather than claiming compromise keeps triage honest and proportional.

## Hypotheses

* **Expected maintenance or test run:** An unlogged scheduled maintenance job or automated/administrative test ran under `svc_test02` around `2026-11-27T02:15:00Z` without matching change/baseline context in the initial alert.

* **Unauthorized activity:** Unauthorized or anomalous activity occurred under `svc_test02` on `NS-WKS-022` around `2026-11-27T02:15:00Z` and requires log correlation to confirm or rule out.

## Decision

* **Action:** Continue investigation (`Open`, `escalation.required: false`, no containment or configuration changes performed).

* **Priority:** `P3`

* **Reason:** Single-host synthetic alert with no confirmed unauthorized access or multi-host spread, but off-hours timing (`02:15Z`) and incomplete initial telemetry warrant structured verification.

* **Decision owner:** `analyst01`

## Next actions

* Query Windows Security and Sysmon logs around `2026-11-27T02:15:00Z` on `NS-WKS-022` for logon `0x8B2`, account `svc_test02`, and process `{TRAINING-PROC-027}`.

* Check with the system/service owner whether scheduled maintenance or automated testing ran under `svc_test02` near `02:15Z`.

* Search authentication and endpoint logs across other hosts for `svc_test02` and documentation address `198.51.100.27` to assess scope, then update `case_NS-2026-027.json` and re-run `validate_case.py` and `test_day26_case.py`.

## Limitations

* All scenario elements, hosts, accounts, identifiers, and documentation IP `198.51.100.27` are **synthetic training data**—not a real organization, user, endpoint, incident, or forensic chain of custody.

* Incomplete initial telemetry and missing historical baseline data mean the record cannot prove benign authorization, malicious compromise, attacker intent, full scope, or the absence of other unlogged activity.