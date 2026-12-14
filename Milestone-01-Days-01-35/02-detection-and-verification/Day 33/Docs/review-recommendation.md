# Detection Review Recommendation

## Candidate
NS-D33-001 ? Privileged Change Followed by Endpoint Activity

## Review status
Educational review only ? no deployment authority.

## Hypothesis assessment
The behavior is specifically described as a `Privileged-Operators` group addition followed by `process.started` and `network.connection` within 10 minutes on matching identifiers, framed for analyst review (`NOT_DETERMINED`) rather than a confirmed malicious verdict. Plausible benign explanations (approved maintenance, administrative work, scheduled tasks, or management tooling) are identified, though target environment risk criticality and change-ticket context are not yet tied to a live organization.

## Telemetry assessment
Required sources and fields are defined across identity, endpoint process, and endpoint network events (`event_id`, `event_type`, `event_time`, `host.asset_id`, `user.id`, `group.name`, `process.entity_id`, `network.destination.ip`, `network.destination.port`). However, this review is based on synthetic lab fixtures?live host coverage, sensor health, clock synchronization, ingestion latency, retention, and real-world `process.entity_id` population on network telemetry have not yet been verified in a production environment.

## Correlation assessment
Joins correlate on `host.asset_id`, `user.id`, and `process.entity_id` (avoiding weak reliance on reusable PID or process name alone) with chronological ordering (`identity <= process <= network`) and quarantine/deduplication guards. Cross-source identifier drift or missing `process.entity_id` on network records prevents a verified join and must not be guessed.

## Time-window assessment
The 10-minute (`600s`) window using UTC-normalized `event_time` is explicit and tested at exact boundary conditions (`+10m0s` vs. `+10m1s`), keeping `event_time` separate from delayed `ingestion_time`.

## Test assessment
Unit tests in `tests/day33/test_detection_engine.py` were executed via `python -m unittest discover -s tests\day33 -v` and passed on synthetic cases (positive match, missing network, wrong user/asset/group, lookalike `process.entity_id`, 10m vs. 10m+1s boundary, ordering, late ingestion, and quarantine of malformed/duplicate/naive-timestamp records). Integration testing on real SIEM/EDR telemetry and broader negative/benign lookalike volume remain untested.

## False-positive considerations
Approved maintenance, administrative tasks, scheduled jobs, or management tools can match the 10-minute sequence structurally and produce benign true positives or review noise if context (such as change approval or asset role) is absent.

## False-negative considerations
Activity taking longer than 10 minutes, spanning multiple hosts, missing required fields/events, or suffering from schema/identifier drift across sources can be missed without indicating a bug in the correlation math itself.

## Operational limitations
This is a local synthetic Python evaluator?not a deployed SIEM rule. Before production consideration, it needs target SIEM/EDR query translation, owner assignment, alert enrichment context, escalation criteria, change-control/rollback procedures, telemetry-gap monitoring, and validation against real data.

## Recommendation
PROCEED_TO_REVIEW

## Required next steps
- **Detection Engineering (Owner: Rule Author / Reviewer):** Walk through `NS-D33-001` logic, `T01`?`T10` test results, and limitations in peer/SOC review while keeping status at **Tested candidate** (not **Deployed rule** or **Operationally validated detection**).
- **Telemetry / Platform Engineering (Owner: Log Pipeline / Sensor Owner):** Verify availability, schema consistency, ingestion delay, and `process.entity_id` completeness on real identity, endpoint, and network sources.
- **SOC / Detection Operations (Owner: SOC Lead & Detection Engineer):** Define alert context fields, triage/escalation criteria, named rule ownership, scoped exclusion governance, and rollback/retirement procedures prior to any pilot deployment.
