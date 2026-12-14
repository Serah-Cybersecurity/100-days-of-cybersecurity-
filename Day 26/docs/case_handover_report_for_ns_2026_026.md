# Case Handover — NS-2026-026

## Case details

* **Case ID:** `NS-2026-026`

* **Status:** `Open`

* **Priority:** `P3`

* **Current owner:** `analyst01`

* **Handover date/time (UTC):** `2026-11-27T12:45:00Z`

## Summary

This handover covers synthetic case `NS-2026-026`, opened from alert `ALT-NS-2026-026` (`Synthetic Endpoint Telemetry Feed`, received `2026-11-27T09:00:30Z`) regarding repeated authentication failure activity and triage workflow practice involving fictional Windows workstation `NS-WKS-014` and account `analyst01`. All details in this scenario are synthetic training data and do not represent a real organization, user, endpoint, or incident.

## Confirmed observations

* Case `NS-2026-026` was created with `status: "Open"`, `priority: "P3"`, `owner: "analyst01"`, `created_at_utc: "2026-11-27T09:00:00Z"`, and `updated_at_utc: "2026-11-27T09:05:00Z"`.

* The record identifies affected asset `NS-WKS-014`, account `analyst01`, synthetic logon IDs `0x4A1` and `0x4A2`, and synthetic process GUID `{TRAINING-PROC-001}`, with `ip_addresses` empty (`[]`).

* The record lists a single evidence item (`EV-026-001`) pointing to `data/training/day26/case_NS-2026-026.json` (`type: "synthetic_case_record"`, `is_original: false`, `collected_at_utc: "2026-11-27T08:00:00Z"`).

* `findings` is currently empty (`[]`), `escalation.required` is `false`, and the record explicitly states that the data is synthetic training data and that no conclusion about unauthorized access can be drawn from the initial record alone.

## Work completed

* Created the Day 26 project folders (`data\training\day26`, `src\day26`, `tests`, `docs\day26`, `reports\day26`, `screenshots\day26`) inside `C:\Users\Admin\OneDrive\Documentos\PORTFOLIO\100-days-of-cybersecurity` and verified them with `Get-ChildItem`.

* Authored `data\training\day26\case_NS-2026-026.json` as UTF-8 without BOM and confirmed file presence with `Test-Path` (`True`).

* Built `src\day26\validate_case.py` (UTF-8 without BOM), ran it against `data\training\day26\case_NS-2026-026.json` (passed with `$LASTEXITCODE` = `0`), verified how a UTF-8 BOM triggers a syntax error (`$LASTEXITCODE` = `2`), and verified that an invalid priority (`"URGENT-ISH"`) triggers semantic validation failure (`$LASTEXITCODE` = `1`) before cleaning up the temporary test file.

* Wrote `tests\test_day26_case.py` using `copy.deepcopy()` for fixture isolation and ran `python -m unittest discover -s tests -p "test_day26_case.py" -v` from the repository root (`Ran 7 tests in 0.003s` — `OK`, `$LASTEXITCODE` = `0`).

## Current assessment

Current concern is **moderate/standard (`P3`)** and **investigative (`Open`)**. The case record is well-structured and passes schema/semantic checks, and scope appears limited to one synthetic workstation (`NS-WKS-014`) and one account (`analyst01`) with no confirmed compromise or escalation trigger. At the same time, the initial record alone does not prove whether the activity was routine testing/administrative behavior or unauthorized access, so continuing structured triage is more appropriate than either closing prematurely or declaring a confirmed incident.

## Unanswered questions

* Are there raw Windows Security (`4625`, `4624`, `4688`, `4634`, `4672`) or Sysmon (`1`, `3`, `5`) events in the lab dataset that correspond to `NS-WKS-014`, `analyst01`, `0x4A1`, `0x4A2`, or `{TRAINING-PROC-001}`?

* Did any successful logon or follow-on process/network activity occur before or after the failed authentication events?

* Was the recorded activity part of expected administrative, testing, or user behavior, or is there any indicator of unauthorized access?

* Are there any duplicate or related alerts in the feed covering the same host, account, or time window?

## Evidence references

* **`EV-026-001`:** `data/training/day26/case_NS-2026-026.json` (Synthetic case record; `is_original: false`; collected `2026-11-27T08:00:00Z`).

## Recommended next actions

 1. Review any related Windows authentication and process/Sysmon records for `NS-WKS-014` and `analyst01` around the relevant UTC window, checking whether identifiers (`0x4A1`, `0x4A2`, `{TRAINING-PROC-001}`) appear and why events are or are not correlated.

 2. Check for successful logons or anomalous follow-on commands/connections and verify whether the activity aligns with expected testing or user context.

 3. Update `case_NS-2026-026.json` (and re-run `validate_case.py` and `test_day26_case.py`) with documented observations, hypotheses, findings, priority/status changes, and a justified disposition (close with justification, continue investigating, or escalate).

## Actions not performed

No host isolation, account lock or disable, credential reset, endpoint quarantine, or firewall/configuration change was performed in this synthetic training exercise.

## Limitations

* All data in this exercise is **synthetic** and does not come from a real organization, real user, real endpoint, or live security incident, nor does it establish a forensic chain of custody.

* No raw endpoint logs or independent identity/authorization checks are included in `EV-026-001`, so the available evidence cannot establish attacker attribution, credential compromise, workstation compromise, or the absence of other activity.

* The initial `validate_case.py` implementation checks syntax, core required fields, allowed statuses/priorities, and UTC timestamps, but does not yet validate every nested field deeply, enforce full state transitions, check timestamp ordering (`updated_at_utc` vs. `created_at_utc`), or verify file hashes.