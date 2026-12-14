# Lab B Rule Card ? NS-D33-B01

- **Rule ID:** `NS-D33-B01`
- **Sequence:** `identity.sensitive_group_added` (`Tier1-Admins`) -> `process.started` -> `network.connection`
- **Grouping & Correlation Keys:** `host.asset_id`, `user.id`, and `process.entity_id` (process -> network)
- **Time Window & Bounds:** `0 <= (proc.event_time - ident.event_time) <= 600s`, `(net.event_time - proc.event_time) >= 0s`, and `0 <= (net.event_time - ident.event_time) <= 600s` (inclusive bounds on normalized UTC `event_time`).
- **Output:** Structured candidate record with `conclusion: "NOT_DETERMINED"` and explicit match rationale.
- **Exclusions:** None hardcoded; any future suppression requires scope, owner, change context, regression tests, and an expiration date.
- **Explicit Non-Detections:** Sequences over 10 minutes, missing/mismatched `process.entity_id` or `user.id` or `host.asset_id`, non-target groups, and multi-host chains.
