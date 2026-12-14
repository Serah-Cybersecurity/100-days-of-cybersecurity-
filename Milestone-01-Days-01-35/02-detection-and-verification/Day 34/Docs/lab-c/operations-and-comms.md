# Cross-Role Lenses, Ownership, SLA Policy, Evidence & Feedback - Day 34 Lab C

## 13.3 How Different Roles View `NS-CASE-034-001` (`MR-CASE-034-B`)
- **Tier 1 SOC Analyst (Current):** Validate sequence, normalize UTC, deduplicate `MR-D34-EV-005`, reject false PID `6140` join, document facts vs. gaps, and escalate to Tier 2.
- **Tier 2 SOC Analyst:** Investigate historical baselines for `admin-ops-04`, `it-support-17`, and `svc-device-update`, validate `CHG-MR-2026-017` and `bundle-017.pkg` integrity, and assess whether relationships hold up.
- **Incident Responder:** Evaluate whether incident thresholds are met and coordinate authorised containment/response if evidence warrants.
- **Detection Engineer:** Review correlation/join logic, duplicate event handling, enrichment gaps, and visibility impact without changing production rules during triage.
- **SOC Manager:** Oversee queue priority, workload balance, and clear case ownership.

## 13.4 Case Ownership Record (8 Elements)
1. **Unique Reference:** `NS-CASE-034-001` (linked to `MR-CASE-034-B` / `MR-ALERT-034-B`)
2. **Current Owner:** Tier 1 SOC Analyst (preparing handoff to Tier 2 SOC Analyst)
3. **Clear Status:** Escalated / Open - Inconclusive (`KEEP_OPEN_INCONCLUSIVE`)
4. **Investigation Scope:** `MR-WKS-017` (`MR-ASSET-017`, `192.0.2.17`), identities `admin-ops-04`, `it-support-17`, `svc-device-update`, sessions `MR-SES-101` and `MR-SES-202`, processes `MR-PROC-501`, `MR-PROC-502`, `MR-PROC-503`, and window `13:00:00Z`-`14:30:00Z` on `2026-12-13` (external/live fleet outside synthetic set is unverified/out of scope).
5. **Documented Priority:** Prioritized for prompt review based on privileged group/service context, unverified change status, and `degraded_visibility`, applied under local SOC priority rules rather than a raw severity label alone.
6. **Record of Actions and Decisions:** Normalized `+02:00` timestamp on `MR-D34-EV-002` to `13:10:00Z`, noted late ingestion on `MR-D34-EV-003` (`13:12:00Z` -> `13:26:30Z`), deduplicated `MR-D34-EV-005` (`13:16:00Z`), and separated `MR-PROC-502` (`pkg-fetcher.exe`, `MR-SES-202`) from `MR-PROC-503` (`support-diag.exe`, `MR-SES-101`) despite shared numeric PID `6140`.
7. **Next Step:** Request authorised validation of `CHG-MR-2026-017`, service account context for `svc-device-update` / `it-support-17`, and file/hash verification for `bundle-017.pkg`.
8. **Escalation Path:** Escalate to Tier 2 SOC Analyst (with Incident Response / Detection Engineering input only if triggered by Tier 2 findings or rule review).

## 13.5 SLAs and Operational Expectations
- Handling, acknowledgement, triage, and escalation follow the fictional organization's SOC and incident response policy, staffing model, risk profile, and governance rules—no arbitrary response-time SLA numbers are invented.
- Key UTC timestamps recorded: earliest sensor health `13:02:00Z` (`MR-D34-EV-010`), group change `13:05:00Z` (`MR-D34-EV-001`), normalized logon `13:10:00Z` (`MR-D34-EV-002`), late change record ingested `13:26:30Z` (`MR-D34-EV-003`), degraded visibility `13:21:00Z` (`MR-D34-EV-011`), and `MR-D34-EV-006` at `13:24:00Z`.

## 13.6 Evidence Preservation and Communication Rules Applied
- Preserved original event IDs (`MR-D34-EV-001`..`MR-D34-EV-011`), raw timestamps, and stream provenance without altering raw records.
- Explicitly separated observed facts, missing/unverified items (`CHG-MR-2026-017` `unverified_verbal_note`, `degraded_visibility`, missing `session_id` on `MR-D34-EV-007`, unverified hash on `bundle-017.pkg`), and recommendations.
- Avoided unsupported attacker attribution or overclaiming malicious intent.

## 13.7 Post-Case Feedback to Detection Engineering (Non-Production Observation Only)
- **Context Enrichment:** Surface change-ticket verification status, service-account context, and `session_id` availability to speed Tier 1 triage.
- **Deduplication & Join Precision:** Ensure repeated event IDs (`MR-D34-EV-005`) do not cause duplicate alert noise and joins do not conflate reused numeric PIDs (`6140`) across distinct processes/sessions.
- **Telemetry Health Visibility:** Surface `degraded_visibility` (`MR-D34-EV-011`) and ingestion lag (`MR-D34-EV-003`) clearly so analysts know when coverage is partial. (Observation for Detection Engineering review only; no production rule modified.)
