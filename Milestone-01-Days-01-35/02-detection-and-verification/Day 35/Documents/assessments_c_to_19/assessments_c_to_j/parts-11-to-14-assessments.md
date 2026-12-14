# Parts 11–14 — Assessments C, D, E, and F

## Part 11 — Assessment C: Timestamps and Entity Resolution (10 Marks)
1. **Same moment:** Record A (`2026-12-13T09:03:00Z`) and Record C (`2026-12-13T12:03:00+03:00`) represent the exact same UTC instant (`2026-12-13T09:03:00Z`). Record D has `09:03:00Z` on a different host (`MR-WS02`).
2. **UTC conversion:** `2026-12-13T12:03:00+03:00` minus `3` hours equals `2026-12-13T09:03:00Z`.
3. **Record A vs. Record B (`MR-WS01`, PID `4210`, `reporter.exe`, 37 minutes apart):** Even on the same host with the same PID and process name, 37 minutes allows the first `reporter.exe` instance to exit and a new process to reuse PID `4210`.
4. **Record A vs. Record D (`09:03:00Z`, PID `4210`, `reporter.exe`):** Different hosts (`MR-WS01` vs. `MR-WS02`) mean separate OS process instances unless proven otherwise by correlation context.
5. **Better correlation identifiers:** Durable runtime/process GUID (`ProcessGuid`), exact process creation timestamp (`process_start_utc`), parent GUID/PID/name (`ParentProcessGuid`, `PPID`), full binary path/hash, user/logon session ID (`LogonId`), and host/sensor ID.
6. **Clock drift impact:** Unsynchronized clocks (NTP skew) shift recorded `event_time` relative to other hosts or network logs, distorting cross-host ordering and duration calculations.
7. **Preserving `ingestion_time` separately:** Keep `event_time` for ordering when activity occurred, and retain `ingestion_time` separately to measure buffering, queue delays, and out-of-order delivery.
8. **Timestamp validation before use:** Check string/type, parse ISO-8601/expected format safely, verify timezone offset (`tzinfo` and `utcoffset` not `None`), convert to canonical UTC (`Z`), and quarantine/flag invalid records.
9. **Timezone-naive timestamps:** Reject, quarantine, or flag naive strings (such as `2026-12-13 09:03:00`) rather than silently guessing UTC or local time.
10. **Timeline limitations:** Reflects only retained/collected logs within visibility limits; cannot prove unlogged actions, disabled audit fields, exact clock skew, or full lineage without durable IDs.

## Part 12 — Assessment D: Investigation and Alternative Hypotheses (15 Marks)
- **A. Initial Assessment:** Trigger/alert context on `MR-WS01`, available evidence items, scoped UTC window (`09:00Z`–`09:12Z` ingestion/activity context), and explicit note on degraded/partial visibility.
- **B. Evidence Assessment (Record by Record):** For each item (`T01`–`T08`), record what it establishes, what it does not establish, limitations (partial telemetry warning, duplicate ID, malformed timestamp, missing payload/process linkage), and correlation with other records.
- **C. Timeline (UTC):** Order valid `event_time` records (`09:00Z`, `09:03Z`, `09:05Z` [ingested `09:12Z`], `09:07Z`, `09:08Z`, `09:09Z`), explicitly noting `T04`'s ingestion lag and separating duplicate `T02` and malformed-timestamp `T08` without silent deletion.
- **D. Hypotheses ($\ge 3$):**
  1. *Benign / authorized activity:* Authorized `analyst01` session running `reporter.exe` and expected reporting/network/file operations.
  2. *Requires additional investigation:* Operational or reporting activity with ambiguous correlation, partial telemetry, or missing context.
  3. *Potentially concerning activity:* Unauthorized or anomalous behavior involving `reporter.exe`, network/DNS/file events, and degraded telemetry.
  *(Each lists supporting evidence, contradicting evidence, missing information, and confidence.)*
- **E. Conclusion:** Choose *Continued investigation* (or *Escalation* where policy requires) and justify why certainty is not warranted while telemetry is partial, a timestamp is malformed, and causation/intent is unproven.

## Part 13 — Assessment E: Detection Engineering (15 Marks)
1. **Detection name:** Privileged Group Membership Change Without Verified Change Approval
2. **Behaviour hypothesis:** A privileged/administrative group membership addition occurs without a matching, approved change-management record in the expected window.
3. **Required telemetry:** Privileged group change events (group, added member, actor, event timestamp, optional change ID) and change-approval records (`change_id`, approval status, target group/account, valid window).
4. **Field mapping:** Normalize source fields (`TargetUserName`/`MemberName`, `TargetGroupName`, `SubjectUserName`, `EventTime`, `ChangeRef`) into canonical detection fields.
5. **Detection logic:** Flag for review when a privileged group addition lacks a verified approved change match (or references a non-approved/pending change), treating an unmatched/unapproved change as needing review rather than automatic confirmed malice.
6. **Positive tests ($\ge 2$):** Admin group addition with no change ID; admin group addition referencing a pending/rejected change ticket.
7. **Negative tests ($\ge 2$):** Admin group addition matching a verified approved change within window; non-privileged group addition outside scope.
8. **Boundary tests ($\ge 1$):** Change timestamp right on or just outside the approved time window boundary.
9. **Missing and malformed data:** Missing approval -> flag for review/missing context (not auto-benign or auto-malicious); missing account -> guard against null/blank collisions; invalid timestamp -> reject/quarantine rather than mis-ordering window; duplicate event ID -> deduplicate cleanly.
10. **Limitations ($\ge 3$):** Out-of-band/emergency approvals not yet synced; approval register latency; unmapped custom/nested privileged groups.
11. **Validation status:** State exact tests passed vs. remaining unverified items honestly.

## Part 14 — Assessment F: SOC Case Handling (15 Marks)
- **Identification:** Case ID, Alert ID, endpoint `CA-WS-04`, identity `ops-user`, UTC investigation window, and evidence items `C01`–`C05`.
- **Initial assessment:** Alert triggered on `CA-WS-04` involving `ops-user` login (`C01`), process creation (`C02`), network connection (`C03`), group membership change (`C04`), and pending/unverified change approval (`C05`) amid incomplete telemetry.
- **Evidence analysis (`C01`–`C05`):** Individual breakdown of what each item proves, cannot prove, and its completeness/reliability limits.
- **Correlation:** Note shared host/user/window context while calling out missing durable process/session/change links—never assume every event on `CA-WS-04` came from `ops-user` or the same execution chain.
- **Alternative hypotheses ($\ge 2$):** Authorized `ops-user` maintenance with pending/unverified ticket vs. unauthorized/anomalous privilege or host activity needing verification.
- **Impact & Confidence:** High impact (privileged group access risk) vs. Low/Moderate confidence (incomplete evidence and pending/unverified change approval)—never inflate confidence from impact.
- **Disposition:** `Inconclusive - Escalated for Authorised Review` (with clear justification).
- **Outstanding questions & Handoff:** Targeted follow-ups for change owners, identity/endpoint logs, and correlation checks, plus a concise 30-second analyst handoff.
