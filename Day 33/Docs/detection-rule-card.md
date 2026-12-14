# Detection Rule Card - NS-D33-001

- **Rule ID:** `NS-D33-001`
- **Name:** Privileged Change Followed by Endpoint Activity
- **Status:** Tested Local Candidate (`NOT_DETERMINED` review output; local synthetic exercise only - not deployed to production)
- **Severity Label:** `MEDIUM_REVIEW_TRAINING` (training label only, not a production severity standard)

## Purpose
Identify a synthetic sequence where a user is added to `Privileged-Operators`, a process starts under that same user and endpoint asset ID, and a network connection occurs from that same process instance within 10 minutes (inclusive) of the identity change.

## Detection Logic & Join Rationale
1. **Identity anchor:** `event_type == "identity.privileged_group_added"` with `group.name == "Privileged-Operators"`.
2. **Process step:** `event_type == "process.started"` sharing `host.asset_id` and `user.id`, with `process.event_time >= identity.event_time` and within `10 minutes` of the identity event.
3. **Network step:** `event_type == "network.connection"` sharing `host.asset_id`, `user.id`, and `process.entity_id`, with `network.event_time >= process.event_time` and `(network.event_time - identity.event_time) <= 10 minutes`.
- **Why `process.entity_id` over `pid`:** Numeric PIDs can be reused by the OS after a process exits. Joining on `process.entity_id` prevents false links when separate processes reuse the same PID (as demonstrated by `PID 5200` on `ASSET-002` in `data/training/day33/detection_events.jsonl`).
- **Output stance:** Sets `conclusion: "NOT_DETERMINED"` because a sequence match is a review lead, not proof of malicious intent or compromise.

## Data Dependencies & Coverage Notes
- **Required fields:** `event_id`, `source`, `event_type`, `event_time` (timezone-aware), `host.asset_id`, `user.id`, plus event-specific fields (`group.name`, `process.entity_id`, `process.name`, `network.destination.ip`, `network.destination.port`).
- **Format note:** `src/day33/detection_engine.py` is a small deterministic Python evaluator for local synthetic fixtures-not a SIEM/EDR engine and not a Sigma backend.

## Benign Alternatives & Exclusions
- Plausible benign explanations include approved administrative maintenance, scheduled support/automation jobs, normal management client connections, or authorized change-window activity.
- No hard exclusions are baked into the evaluator yet; any future exclusion requires documented rationale and regression testing so relevant activity is not silently hidden.

## Limitations & Tuning Notes
- Does **not** verify change tickets, user authorization, binary hashes/code signatures, sensor health, or destination reputation.
- Expects `user.id` on `network.connection` events; if a real network source lacks `user.id`, another reliable join key must be evaluated rather than guessing identity.
- Synthetic fixture counts do not measure real-world precision, recall, or production alert volume.
