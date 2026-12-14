# Day 26 Triage Methodology Note

- **Document Path:** `docs/day26/triage-methodology.md`
- **Owner:** `analyst01`
- **Last Updated (UTC):** `2026-11-27T13:30:00Z`

## Purpose

This note sets out the repeatable process I use to intake, validate, prioritize, investigate, decide on, and hand over a security case. In real SOC and incident response work—aligned with guidance like NIST SP 800-61 Rev. 3 and structured triage queues such as Microsoft Sentinel—relying on gut instinct or copying a raw alert label without checking context creates avoidable blind spots. Following a consistent triage workflow keeps my case records, evidence notes, and shift handovers clear enough that another analyst can pick up where I left off without guessing what I was thinking.

## Scope

This methodology is applied here strictly to synthetic Windows security training cases and fictional records (such as `NS-2026-026` and `NS-2026-027`) using synthetic host/account identifiers and documentation IP addresses (`192.0.2.44`, `203.0.113.20`, `198.51.100.27`). It does not represent a real organization, real users, real systems, or a live security incident, and it does not cover making live system changes or executing containment actions.

## Intake

When an alert arrives, I register it into a structured JSON case record with clear tracking identifiers so nothing gets lost during triage or shift changes:

- **Alert ID:** Record the alert identifier from the source feed (for example, `ALT-NS-2026-027`).
- **Alert Source:** Record the reporting queue, telemetry feed, or detection rule that produced the alert.
- **Alert Received Time:** Record when the alert was received using an explicit UTC ISO 8601 timestamp (`Z` or `+00:00`).
- **Case ID:** Assign a distinct case identifier (such as `NS-2026-027`) rather than reusing an earlier case or simply cloning another record's content with a new ID.
- **Initial Owner:** Assign the analyst account (`analyst01`) responsible for starting the review and recording updates.

## Validation

Before relying on a case record for triage or handover, I check both the incoming context and the structured JSON file itself using `src/day26/validate_case.py` and `tests/test_day26_case.py` (expecting exit code `0` for a valid case):

- **Alert source identified:** Confirm where the alert came from and what type of record it is.
- **Timestamps understandable:** Verify that timestamps parse cleanly as ISO 8601 values with explicit UTC offsets rather than ambiguous local or naive times.
- **Affected assets identified:** Confirm which workstation(s) (such as `NS-WKS-022`) and account(s) (such as `svc_test02`) are tied to the alert.
- **Duplicates possible:** Check whether the alert overlaps with an existing open case or repeats an already tracked record before creating duplicate work.
- **Required fields present:** Confirm the file is readable UTF-8 JSON (without unexpected BOM issues in strict parsers) and contains all required top-level and nested fields with valid types and allowed status/priority values.

## Initial Risk Assessment

Instead of collapsing everything into a single label right away, I look at four factors separately:

- **Impact:** What systems, accounts, or data could be harmed if the activity turns out to be unauthorized or malicious?
- **Urgency:** How time-sensitive is checking this given off-hours timing, potential ongoing execution, or operational sensitivity?
- **Scope:** Is the signal limited to a single workstation and account (`NS-WKS-022` and `svc_test02`), or is there evidence pointing to multiple hosts or identities?
- **Confidence:** How strong and complete is the supporting evidence right now—for instance, low confidence when only a summary alert is present without full command lines, parent process chains, or raw logs.

## Evidence Review

For every item referenced in a case, I track its `evidence_id`, description, path, type, collection time in UTC, original vs. derived flag (`is_original`), and limitations. Keeping original/raw synthetic items (`is_original: true`) separate from derived notes (`is_original: false`) makes it clear what each item actually supports and where telemetry is missing.

## Findings

I keep **Findings** strictly separate from raw observations and guesses. A finding only belongs in `findings` when it is backed by verified evidence in the case—when proof is missing or inconclusive, `findings` stays empty (`[]`) rather than claiming a compromise or benign outcome that hasn't been established.

## Hypotheses

I record **Hypotheses** as plausible explanations that still need testing—such as an unlogged scheduled maintenance or test run versus unauthorized activity—and keep them clearly separate from observed facts and confirmed findings.

## Decision

Every triage pass records a clear decision—whether to **continue investigation**, **monitor**, **escalate**, or **close**—along with:

- **Priority:** The assigned priority (`P1`–`P4`) based on Impact, Urgency, Scope, and Confidence.
- **Reason:** A clear explanation tied to what is observed, what is unconfirmed, and why that priority and status fit right now.
- **Decision Owner:** The analyst identifier (`analyst01`) and UTC timestamp for when the decision was recorded.

## Next Actions

I write specific, testable next actions—such as checking authentication and process logs around a specific UTC timestamp on the affected host, verifying with the asset/service owner whether scheduled maintenance or testing occurred, or searching across other hosts for the account or IP—so the next analyst has concrete steps to verify.

## Limitations

I state clearly what the available evidence cannot prove, including the synthetic nature of the training scenario, missing log details (such as full command lines, parent processes, or historical baselines), and the scope boundaries of the initial validator (`validate_case.py` checks syntax, required structure, and allowed status/priority/UTC timestamp rules, rather than deep nested checks, timestamp ordering, file hashes, or access controls).