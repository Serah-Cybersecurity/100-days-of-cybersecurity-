# Day 32 & 33 — Step 6 Knowledge Checkpoints

## My Checkpoint Answers
1. **Identity, process, network, and file telemetry limits:**
   - Identity telemetry shows which account/session/token was involved, but not who physically sat at the keyboard or initiated a shared/service account action on its own.
   - Process telemetry shows executable launch and parent-child lineage, but does not by itself prove network intent or data transfer.
   - Network telemetry proves a socket/connection observation occurred, but does not establish application payload, intent, or exfiltration.
   - Endpoint and file telemetry shows disk/configuration/state observations, but does not prove a file executed or caused a later network connection without execution linkage.

2. **Why `WS-001` + `PID 4210` at `09:10 UTC` and `09:45 UTC` need stronger join keys:**
   - Operating systems reuse PIDs after processes terminate, so a matching host and PID across separate times can belong to two completely different process instances.
   - Correlating with a durable `ProcessGuid` (or matching `host_name`, `process_pid`, exact creation timestamp, `process_parent_pid`, and executable path) avoids false joins.

3. **Why `parse_utc()` rejects `"2026-12-13 09:10:00"` with `ValueError`:**
   - That timestamp is timezone-naive (`tzinfo is None`), so its offset is ambiguous.
   - Raising `ValueError` prevents silently guessing UTC or local time, which could misplace events across time zones or during clock drift.

## Step 6 Comparison & Detection Lifecycle Mapping

### Comparison Against Section 3.2 Notes
- **Checkpoint 1 (Telemetry boundaries):** Aligns with treating identity, process, network, and file logs as partial observations rather than full proof on their own—each source captures a specific slice and leaves blind spots without correlation.
- **Checkpoint 2 (PID reuse on WS-001):** Aligns with avoiding naive `host` + `PID` joins across time (`09:10Z` vs `09:45Z`) and checking `ProcessGuid` or creation context first so recycled PIDs do not merge separate process runs.
- **Checkpoint 3 (Strict UTC parsing):** Aligns with rejecting naive timestamps (`tzinfo` missing) via `ValueError` instead of guessing an offset and distorting event ordering.

### Detection Lifecycle Steps Practiced (Python & Sigma Exercises)
- [x] **Confirming telemetry & log fields:** Checked process/socket/event sources and required fields before evaluating behavior.
- [x] **Mapping threat & ATT&CK context:** Mapped privileged group changes (`4732`, `4728`, `4756`) to `attack.persistence` and `attack.t1098`.
- [x] **Authoring detection logic & Sigma YAML:** Built `detections\privileged-group-change-unverified-change.yml` and wrote `evaluate_group_change` for privileged group additions lacking approved change context.
- [x] **Testing positive, negative, boundary & edge cases:** Validated against positive, negative, boundary, missing-field, malformed, duplicate, and degraded-telemetry inputs.
- [ ] **Production deployment, backtesting & continuous tuning:** Next to practice in broader deployment, historical backtesting, and ongoing tuning workflows.
