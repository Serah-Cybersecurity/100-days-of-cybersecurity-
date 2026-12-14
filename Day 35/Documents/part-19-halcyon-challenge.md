# Part 19 — Independent Challenge: Halcyon Services Group (`HS-WKS-035`)

## Task A — Data Quality & Provenance
- **Timestamp/lag/malformed flags:** `H03` (`10:06Z` event time, `10:13Z` ingestion time = 7-minute ingestion delay); `H09` (invalid `event_time`, `10:14Z` ingestion time).
- **Duplicate vs. second instance:** `H07` is another process record with PID `5100` at `10:11Z`—treat as a potential PID-reuse/second-instance record rather than an identical duplicate without matching unique/durable IDs.
- **Missing details & visibility warning:** `H08` (`10:12Z`) warns of partial telemetry; no verified change approval, no network payload/volume proof, no execution proof for `H06` file observation, and no durable instance proof linking `H02`–`H07`.

## Task B — UTC Timeline (`HS-WKS-035`)
- `10:00Z` (`H01`) -> `10:04Z` (`H02`) -> `10:06Z` (`H03`, ingested `10:13Z`, 7m lag) -> `10:07Z` (`H04`) -> `10:08Z` (`H05`) -> `10:09Z` (`H06`) -> `10:11Z` (`H07`) -> `10:12Z` (`H08` partial telemetry warning); `H09` (`10:14Z` ingestion) has an invalid event timestamp and is separated/quarantined rather than guessed.
- **Effect of 7-minute delay (`H03`):** Delays real-time detection/triage and can cause out-of-order arrival if timelines sort by `ingestion_time` instead of `event_time`.

## Task C — Entity Resolution
- `H01` (`support-user` login) establishes an authentication event, not automatic proof that every subsequent host/process/network/file event came from that exact session without session/lineage correlation.
- `H02` vs. `H07` (both PID `5100` on `HS-WKS-035`, 7 minutes apart): Insufficient to prove the same process instance on PID alone due to potential exit and PID reuse; requires durable process GUID/ID, creation time, and parent lineage.
- `H03` process attribution and `H06` file observation require explicit correlation rather than assuming causation from close timestamps.

## Task D — Hypotheses ($\ge 3$)
1. **Authorized support workflow with pending/unverified ticket:** `support-user` performs legitimate support/maintenance tasks with delayed ticket/telemetry visibility.
2. **Anomalous/unverified activity requiring investigation:** Unclear process/file/network linkage and `H08` partial telemetry leave intent and causation unverified.
3. **Potentially concerning/unauthorized activity:** Unauthorized activity leverages `support-user` context or tooling while telemetry is degraded/delayed.
*(Each includes supporting evidence, contradicting evidence, missing evidence, confidence, and distinguishing checks.)*

## Task E — Detection Engineering Proposal
- **Hypothesis:** Anomalous process/network/file activity occurs on a workstation under a support account without a correlated approved change record or complete process lineage.
- **Telemetry & Logic:** Require `host`, `user`, `event_time_utc`, `process_id`/`process_guid`, `event_type`, and change-approval status; flag unapproved/unlinked high-risk sequences for review without assuming confirmed malice.
- **Tests & Limitations:** Include positive, negative, and boundary tests; note limitations around partial telemetry (`H08`), delayed ingestion (`H03`), malformed timestamps (`H09`), and synthetic lab scope.

## Task F — SOC Case Report (`HS-WKS-035`)
- **Summary & Findings:** Multi-event activity on `HS-WKS-035` (`10:00Z`–`10:14Z`) with `H03` 7m lag, `H08` partial telemetry, and `H09` invalid timestamp; causation and authorization remain unproven.
- **Impact & Confidence:** Moderate/High potential impact (depending on affected resource/privilege) vs. Low/Moderate confidence (incomplete telemetry, unverified change context, and `H09` invalid timestamp).
- **Disposition & Questions:** `Inconclusive - Escalated for Authorised Review`; verify `support-user` ticket/change approval, inspect full process lineage/audit logs, and check `H08` telemetry gap cause.

## Task G — Technical Reflection
- **Hardest part:** Separating correlation clues and close timestamps from proven causation amid partial telemetry (`H08`) and invalid timestamps (`H09`).
- **Assumptions to resist:** Assuming `H02` and `H07` share PID `5100` as one process, or treating every event as one continuous attack.
- **Weakest standalone records:** Single point-in-time/unlinked observations (`H06` file observation, `H07` PID `5100` record, `H09` invalid timestamp) cannot prove intent or causation alone.
- **Biggest confidence limit:** Missing change verification, missing durable process lineage, and partial telemetry (`H08`).
- **Next investigation step:** Correlate durable process/session IDs and audit logs around `10:00Z`–`10:14Z` and confirm change-management records for `support-user`.
