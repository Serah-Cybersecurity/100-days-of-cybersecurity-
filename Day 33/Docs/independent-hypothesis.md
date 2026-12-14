# Lab B Hypothesis ? Rule NS-D33-B01

## Testable Behavior Statement
When an identity audit record shows a user added to `Tier1-Admins`, followed by a `process.started` event and a `network.connection` event on the same `host.asset_id` and `user.id` sharing the same `process.entity_id` in chronological order within a 10-minute window (measured from normalized `event_time`), a review candidate is generated for analyst triage.

## Why It Matters
Privileged group changes followed quickly by outbound process network activity are worth reviewing when correlated reliably, without assuming malice before context is checked.

## Supporting Evidence vs. Limits of Inference
- **Supporting evidence:** Matching `event_type` sequence, `host.asset_id`, `user.id`, `group.name == "Tier1-Admins"`, `process.entity_id`, and `0 <= elapsed_seconds <= 600` using normalized UTC `event_time`.
- **Benign explanations:** Approved administrative maintenance, scheduled patching/automation, or normal operational tooling.
- **What cannot be inferred from the sequence alone:** Malicious intent, unauthorized privilege grant, binary trustworthiness, or change-ticket validity.
