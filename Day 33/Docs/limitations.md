# NS-D33-001 Limitations, Blind Spots & Telemetry Boundaries

## False-Positive & Benign True-Positive Paths
- Approved administrative maintenance, support workflows, scheduled tasks, or authorized automation using `Privileged-Operators` can match the 10-minute sequence structurally.
- Matches represent review candidates (`conclusion: "NOT_DETERMINED"`), not confirmed malicious activity.
- Prefer contextual enrichment and narrow, reviewed logic over broad suppression.

## False-Negative & Telemetry Gap Paths
- Missed matches can result from missing identity/process/network logs, network events lacking `process.entity_id`, inconsistent `user.id` or `host.asset_id` values across sources, activity exceeding 10 minutes, or multi-host sequences outside single-host scope.
- Missing required correlation fields should be documented as `INCONCLUSIVE` rather than forcing an unverified join.

## Exclusion Governance & Sensor Health
- Any future exclusion requires bounded scope, a named owner, change/authorization context, regression testing, and an expiration/review date.
- Silent agent/collector stops or field drops can cause rule drift without any syntax error in the evaluator.
