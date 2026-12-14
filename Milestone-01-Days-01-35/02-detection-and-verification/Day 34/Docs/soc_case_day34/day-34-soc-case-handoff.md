# Day 34 — Integrated SOC Case Handoff (Northstar Services)

## 1. Case Metadata & Scope
- **Alert ID:** `ALT-NS-3401`
- **Scenario:** Northstar Services — Privileged Group Membership Change With Unverified Change Reference
- **Investigation Window (UTC):** `2026-12-14T11:30:00Z` to `2026-12-14T12:30:00Z`
- **Affected Entities:** Target privileged group (`Local-Support-Admins`), target account/member, initiating subject/session, and target host (`WS-NS-01` / lab equivalent)

## 2. Verified Facts vs. Analyst Inferences
- **Verified Facts (from observed telemetry):**
  - A privileged group membership addition event was observed within the UTC investigation window without a verified approved change ticket reference in the event payload.
  - Supporting process/session/network records were checked within the scoped window with timestamps normalized to UTC.
- **Analyst Inferences / Hypotheses (not proven by logs alone):**
  - Activity may represent an unauthorized privilege change, or it may represent an authorized administrative/emergency change whose ticket approval has not yet been enriched into the log stream.

## 3. Data Quality, Visibility & Correlation Notes
- **Timestamps & Ordering:** All timeline entries ordered by normalized UTC `event_time`; `ingestion_time` checked for buffering/delivery lag and clock drift.
- **Correlation Discipline:** Process/session links checked against durable identifiers/lineage rather than recycled PIDs alone.
- **Gaps & Unknowns:** Out-of-band change approval status is unverified in the telemetry record, and any unlogged or partial audit channels limit full visibility.

## 4. Alternative Explanations Considered
1. Legitimate administrative or emergency maintenance change lacking ticket enrichment at alert time.
2. Automated/scripted operational task or onboarding action.
3. Unauthorized privilege escalation or credential misuse.

## 5. Impact vs. Confidence Assessment & Disposition
- **Impact:** **High** (privileged group access carries significant potential impact if unauthorized).
- **Confidence:** **Low / Moderate** (activity is observed, but authorization/intent is unverified and supporting context is incomplete).
- **Disposition:** **Inconclusive — Escalated for Authorised Review** (avoids premature benign closure while not overstating unconfirmed compromise as a confirmed incident).

## 6. Recommended Handoff & Next Actions
- Verify change-management ticket approval and maintenance schedule with the system/change owner for the target group and timestamp.
- Review associated authentication (`4624`/`4625`), process (`4688`/Sysmon), and host/network activity around `event_time` for any follow-on actions.

## 7. Knowledge Checkpoint Answers
1. **Event vs. alert:** An event is a logged system observation (something that happened), whereas an alert is a rule/analytic notification flagging a condition that may warrant review.
2. **Why an alert does not automatically confirm a security incident:** A rule firing is a trigger, not proof of compromise—the activity could be benign, a false positive, or inconclusive until evidence meets organizational incident criteria.
3. **Windows Event IDs (`4624`, `4625`, `4634`, `4688`, `4728`, `4732`) & caveats:**
   - `4624` (successful logon) and `4625` (failed logon) show authentication outcomes/attempts, not human intent or guaranteed attack success; `4625` can stem from typos, expired credentials, or misconfigurations.
   - `4634` (logoff) records a session ending, not necessarily that all child processes or sockets stopped.
   - `4688` (process creation) depends on audit configuration and command-line logging (`Include command line in process creation events`) for full visibility.
   - `4728` (global security group add) and `4732` (local security group add) show membership changes, not whether out-of-band change approval existed.
4. **Identity attribution care:** Shared accounts, service accounts, delegated tokens, remote sessions, and incomplete logs mean an account identifier alone does not prove who physically performed an action.
5. **Timestamps & data quality before correlation:** Strict UTC normalization, checking `event_time` vs. `ingestion_time` lag and clock drift, and spotting missing/corrupted fields prevent misordered timelines and false joins across sources.
6. **Impact vs. confidence separately:** High impact (such as privileged group access) reflects potential/observed consequence, while confidence reflects evidence strength; high impact must not inflate confidence when proof or approval context is missing.
7. **When `Inconclusive` + escalation is right (Northstar Services):** When activity is observed (especially high-impact privilege changes) but authorization or intent remains unverified, escalating an inconclusive case prevents both risky early closure and overstating unconfirmed compromise.
8. **Clean investigation handoff contents:** Alert ID and rule/source, UTC time window, affected assets/accounts/groups, facts vs. inferences, data-quality/visibility gaps, alternative explanations, separate impact/confidence ratings, disposition, and specific next actions.
