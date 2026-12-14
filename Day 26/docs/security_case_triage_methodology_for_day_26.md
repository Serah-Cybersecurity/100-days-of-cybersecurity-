# Day 26 — Security Case Triage Methodology

## Purpose

This document lays out the repeatable process I follow to register a security alert as a structured case, validate its basic structure and fields, assign a defensible priority, separate direct observations from interpretations and hypotheses, document honest limitations, and hand off or decide on the case cleanly.

A Python validator (`src\day26\validate_case.py`) and unit tests (`tests\test_day26_case.py`) can verify JSON syntax, required fields, allowed statuses and priorities, and UTC timestamps, but code cannot decide whether activity is benign or malicious. That judgment remains my responsibility as the analyst. Having a clear triage methodology keeps me from relying on gut reactions, copying a raw alert label without checking context, or leaving notes that another analyst cannot follow.

## Scope

This learning exercise uses **synthetic Windows security case information only**. It does not describe a real organization, real user, real endpoint, real security incident, or forensic chain of custody, and no containment or Windows security configuration changes are performed in this exercise.

## Intake

For my primary Day 26 case record (`NS-2026-026`), the intake details are:

* **Alert ID:** `ALT-NS-2026-026`

* **Alert source:** `Synthetic Endpoint Telemetry Feed`

* **Alert received time:** `2026-11-27T09:00:30Z`

* **Case ID:** `NS-2026-026`

* **Initial owner:** `analyst01`

*(For my independent Lab B case `NS-2026-027`, intake tracks `ALT-NS-2026-027` from `Synthetic SOC Alert Queue` received at `2026-11-27T02:18:00Z`, owned by `analyst01`.)*

## Validation

Before treating a case record as ready for structured triage or handover, I check five practical items:

* **Is the alert source identified?** Yes—recorded as `Synthetic Endpoint Telemetry Feed` with alert ID `ALT-NS-2026-026` and case timestamps (`created_at_utc: "2026-11-27T09:00:00Z"`, `updated_at_utc: "2026-11-27T09:05:00Z"`).

* **Are the timestamps understandable?** Yes—timestamps use explicit UTC (`Z`) format, and I keep event/alert timing separate from collection, creation, update, and handover times rather than blurring them together.

* **Are the affected assets identified?** Yes—fictional workstation `NS-WKS-014` and account `analyst01` are recorded in scope, along with synthetic identifiers (`logon_ids`: `["0x4A1", "0x4A2"]`, `process_guids`: `["{TRAINING-PROC-001}"]`).

* **Are duplicate alerts possible?** Yes—in live operations and multi-alert feeds, duplicate or overlapping alerts can occur; for `NS-2026-026`, I track the single synthetic alert (`ALT-NS-2026-026`) and verify whether any related records exist before expanding scope.

* **Are required fields present?** Yes—`data\training\day26\case_NS-2026-026.json` was written as UTF-8 without BOM and passed `python src\day26\validate_case.py` (`$LASTEXITCODE` = `0`), while deliberate failure tests confirmed UTF-8 BOM syntax rejection (`$LASTEXITCODE` = `2`), invalid priority rejection (`"URGENT-ISH"`, `$LASTEXITCODE` = `1`), and all 7 unit tests passing (`Ran 7 tests in 0.003s` — `OK`).

## Initial risk assessment

Rather than guessing a priority from an alert title or event ID, I evaluate four dimensions separately—keeping **priority** (how urgently attention and resources should be allocated) distinct from **severity** (how serious the underlying security condition could be):

### Impact

Single synthetic workstation (`NS-WKS-014`) and single account (`analyst01`) are in scope. There is no confirmed compromise of a critical production service, sensitive data store, or broader infrastructure in this record.

### Urgency

Moderate/standard for this training scenario. There is no confirmed active attack or immediate containment trigger shown in the record, though authentication/endpoint activity merits timely structured triage rather than being ignored.

### Scope

Narrow and bounded to one fictional workstation (`NS-WKS-014`) and one account (`analyst01`), with synthetic logon IDs (`0x4A1`, `0x4A2`) and process GUID (`{TRAINING-PROC-001}`), and no multi-host spread shown in the record.

### Confidence

Low-to-moderate regarding maliciousness. Schema and semantic validation pass and unit tests succeed, but raw Windows event logs and independent identity/authorization verification are not included in this initial synthetic case file.

## Evidence review

* **`EV-026-001` (`data/training/day26/case_NS-2026-026.json`, `type: "synthetic_case_record"`, `is_original: false`, `collected_at_utc: "2026-11-27T08:00:00Z"`):** Supports the structured case metadata, listed synthetic entities (`analyst01`, `0x4A1`, `0x4A2`, `{TRAINING-PROC-001}`), initial observations, hypotheses, and documented limitations. Because it is a synthetic training record (`is_original: false`), it is not an original raw Windows event log or forensic image.

## Findings

To keep my analysis disciplined, I separate **direct observations** (what the data directly shows or states) from **interpretations** (what those observations may mean in context):

* **Direct observations:**

  * Case `NS-2026-026` is recorded with `status: "Open"`, `priority: "P3"`, `owner: "analyst01"`, alert `ALT-NS-2026-026` (`Synthetic Endpoint Telemetry Feed`), workstation `NS-WKS-014`, account `analyst01`, and empty `findings` (`[]`) and `ip_addresses` (`[]`).

  * The record includes `EV-026-001` (`is_original: false`), sets `escalation.required` to `false`, and explicitly notes synthetic training limitations.

* **Interpretations:**

  * A structurally valid case record provides a clean starting point for triage, but it does not by itself prove unauthorized access, credential compromise, workstation compromise, attacker attribution, or password guessing.

  * Recording that current evidence is insufficient to prove compromise is an accurate, defensible finding when telemetry is incomplete.

## Hypotheses

These are possible explanations that still need evidence to test; none of them is proven by the initial record alone:

* The recorded activity may reflect routine administrative, testing, or expected user/workstation behavior (such as authentication errors or normal test sessions) that lacks baseline context in this initial file.

* The recorded activity may reflect unverified or unauthorized authentication or endpoint activity that requires supporting logs to confirm or rule out.

## Decision

* **Action:** Continue investigation (`Open` / active triage—neither closing prematurely nor escalating as a confirmed incident without supporting evidence).

* **Priority:** `P3`

* **Reason:** Scope is limited to one synthetic workstation (`NS-WKS-014`) and one account (`analyst01`), compromise is unconfirmed, no escalation trigger is present, and available evidence does not establish whether the activity is expected/benign or unauthorized/malicious.

* **Decision owner:** `analyst01`

## Next actions

* Review any related authentication and endpoint records for `NS-WKS-014` and `analyst01` across the relevant UTC window.

* Check whether successful logons or follow-on process/network events occurred and whether shared identifiers (`0x4A1`, `0x4A2`, `{TRAINING-PROC-001}`) justify correlation.

* Verify whether the account and workstation activity aligns with expected administrative, testing, or user behavior.

* Update the case record (and re-run `validate_case.py` and `test_day26_case.py`) with findings, status/priority updates, and a justified disposition (close with justification, continue investigating, or escalate) once supporting evidence is reviewed.

## Limitations

* No real endpoint telemetry (such as raw Windows Security or Sysmon logs) is present in this initial synthetic case file.

* No user identity or business authorization has been independently verified.

* No conclusion about unauthorized access, compromise, attacker attribution, or absence of other activity can be drawn from this initial record alone, and this synthetic exercise does not establish forensic chain of custody.