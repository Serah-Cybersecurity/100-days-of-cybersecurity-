# Day 26 Triage Methodology Note

* **Document Path:** `docs/day26/triage-methodology.md`

* **Owner:** `analyst01`

* **Last Updated (UTC):** `2026-11-27T14:30:00Z`

## Purpose

This note sets out the repeatable process I use to intake, validate, prioritize, investigate, decide on, and hand over a security case. In real SOC and incident response operations—aligned with frameworks such as NIST SP 800-61 Rev. 3 and structured platform triage workflows like Microsoft Sentinel—consistent triage stops analysts from relying on gut instinct or copying a raw alert severity without checking context. A clear workflow keeps my case records, evidence references, and shift handovers structured enough that another analyst can pick up right where I left off without guessing my reasoning.

## Scope

This methodology is applied here strictly to synthetic Windows security training cases (`NS-2026-026` and `NS-2026-027`) using fictional host/account identifiers (`NS-WKS-014`, `NS-WKS-022`, `analyst01`, `svc_test02`) and RFC 5737 documentation IP addresses (`192.0.2.44`, `203.0.113.20`, `198.51.100.27`). It does not represent a real organization, real users, real systems, or a live security incident, and it does not involve modifying live Windows security settings or running containment actions.

## Intake

When an alert arrives, I register it into a structured JSON case record with explicit tracking fields so work stays traceable across triage and shift handovers:

* **Alert ID:** Record the alert identifier from the source queue or detection rule (for example, `ALT-NS-2026-027`).

* **Alert Source:** Record the reporting queue, telemetry feed, or detection system that generated the alert.

* **Alert Received Time:** Record when the alert was received using an explicit UTC ISO 8601 timestamp (`Z` or `+00:00`).

* **Case ID:** Assign a distinct case identifier (such as `NS-2026-027`) rather than reusing an earlier case ID or cloning another case record's content.

* **Initial Owner:** Assign the analyst identifier (`analyst01`) responsible for starting triage and recording updates.

## Validation

Before treating a case record as ready for triage or handover, I verify both the incoming context and the JSON record itself using `src/day26/validate_case.py` and `tests/test_day26_case.py` (expecting exit code `0` for valid records):

* **Alert source identified:** Confirm where the alert originated and what kind of record it is.

* **Timestamps understandable:** Verify that timestamps parse cleanly as ISO 8601 strings with explicit UTC timezone offsets rather than ambiguous local or naive times.

* **Affected assets identified:** Confirm which workstation(s) (such as `NS-WKS-022`) and account(s) (such as `svc_test02`) are associated with the alert.

* **Duplicates possible:** Check whether the alert overlaps with an existing open case or duplicates an already tracked record before creating redundant work.

* **Required fields present:** Confirm the file is valid UTF-8 JSON (without BOM issues in strict parsers) and includes all required top-level and nested fields with valid data types and allowed status/priority values.

## Initial Risk Assessment

Rather than relying on a single label right away, I evaluate four risk dimensions separately:

* **Impact:** What systems, accounts, or data could be affected if the activity represents unauthorized or malicious behavior?

* **Urgency:** How time-sensitive is checking the alert given off-hours timing, potential ongoing execution, or operational sensitivity?

* **Scope:** Is the activity limited to a single workstation and account (`NS-WKS-022` and `svc_test02`), or is there evidence of multiple hosts or accounts?

* **Confidence:** How strong and complete is the supporting evidence right now—recognizing lower confidence when only a summary alert is available without full command lines, parent process chains, or raw logs.

## Evidence Review

For every item cited in a case, I record its `evidence_id`, description, path, type, UTC collection time, original vs. derived flag (`is_original`), and limitations. Separating original synthetic records (`is_original: true`) from derived notes (`is_original: false`) keeps clear what each item actually supports and highlights missing telemetry.

## Findings

I keep **Findings** strictly separate from raw observations and interpretations. A finding belongs in `findings` only when backed by verified evidence in the case—when proof is missing or inconclusive, `findings` stays empty (`[]`) instead of claiming a compromise or benign result that hasn't been proven.

## Hypotheses

I record **Hypotheses** as plausible explanations that still need testing—such as an unlogged scheduled maintenance job or automated test versus unauthorized activity—and keep them clearly separate from observed facts and confirmed findings.

## Decision

Every triage pass states a clear disposition—whether to **continue investigation**, **monitor**, **escalate**, or **close**—together with:

* **Priority:** The assigned priority (`P1`–`P4`) grounded in Impact, Urgency, Scope, and Confidence.

* **Reason:** A concise explanation connecting observed facts, unconfirmed gaps, and why the chosen status and priority fit right now.

* **Decision Owner:** The analyst identifier (`analyst01`) and UTC timestamp when the decision was recorded.

## Next Actions

I document specific, testable next actions—such as checking authentication and process creation logs around a specific UTC timestamp on the affected workstation, verifying with the service/asset owner whether scheduled maintenance or testing occurred, or searching across other hosts for the account or IP—so follow-up work is concrete and verifiable.

## Limitations

I explicitly state what the available evidence cannot establish, including the synthetic training scope, missing telemetry (such as full command lines, parent processes, or historical baselines), and the scope of the first-version validator (`validate_case.py` checks JSON syntax, required structure, and allowed status/priority/UTC timestamp rules rather than deep nested checks, timestamp ordering, file hashes, or access controls).