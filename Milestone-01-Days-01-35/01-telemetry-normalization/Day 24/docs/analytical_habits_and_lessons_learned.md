# Analytical Habits and Lessons Learned

## Why I Built These Habits During Day 24

Working through **Section 10** of Day 24 in my Parrot OS environment (`~/cybersecurity-journey/day-24` inside `100-DAYS-OF-CYBERSECURITY-From-Scratch-`) and on my Windows test machine taught me that knowing event IDs and writing Python scripts is only half of endpoint security work. Just as important is how I reason from imperfect evidence, talk about uncertainty, check telemetry coverage, and prove that my results can be reproduced.

## 1. Evidence Versus Interpretation (`10.1`)

In `docs/10-evidence-vs-interpretation.md`, I practiced separating **Observation**, **Interpretation**, and **Hypothesis** on the synthetic `WS-FIN-04` dataset (`data/raw/ws_fin_04_events.jsonl`) so I never slip a guess into a statement of fact:

* **Authentication sequence (`4625` $\rightarrow$ `4625` $\rightarrow$ `4624`):**
  * *Observation:* `ws_fin_04_events.jsonl` contains two `Security` Event `4625` records (`2026-11-25T09:01:00Z` and `09:02:00Z`) and one `Security` Event `4624` record (`09:03:00Z`) on `WS-FIN-04` for `user_a` with `source_ip` `203.0.113.45`.
  * *Interpretation:* Those records represent two failed logon entries followed by a successful logon entry in the supplied telemetry, without logon type, failure status/substatus codes, or authentication package fields included in the snippet.
  * *Hypothesis:* `user_a` may have mistyped credentials or hit a transient issue before logging in legitimately, or an unauthorized actor may have attempted access prior to a valid or unauthorized session.
* **Process, network, and audit log clearing (`Sysmon 1`, `Sysmon 3`, `Security 1102`):**
  * *Observation:* The dataset records Sysmon Event `1` (`sample.exe`, parent `explorer.exe`, `user_a`, `09:04:00Z`), Sysmon Event `3` (`sample.exe`, `destination_ip` `198.51.100.70`, `user_a`, `09:05:00Z`), and `Security` Event `1102` (`user_a`, `09:10:00Z`).
  * *Interpretation:* The records show a process creation event, a network connection event associated with that process name, and a Security audit log clearing event five minutes later, without command lines, hashes, ports, or `ProcessGuid` fields in this snippet.
  * *Hypothesis:* The activity could reflect authorized user/administrative testing and routine log maintenance, or unauthorized tooling, outbound communication, and log clearing.

## 2. False Positives and False Negatives (`10.2`)

When I tested a simple rule check against `reports/ws_fin_04_summary.json`—flagging a host whenever at least one `4625` failed logon and at least one `4624` successful logon appear in the timeline—it returned `Failed logons: 2 | Successful logons: 1` and `Naive rule triggered: True`.

That small check makes the trade-off concrete:
* **False positives** happen when benign activity—such as a user mistyping a password a couple of times before signing in normally—triggers an alert.
* **False negatives** happen when suspicious or unauthorized activity goes unflagged because a check is too narrow or missing visibility.

My goal isn't simply making alerts disappear; it is improving the quality of the decision made on each alert.

## 3. Time Is a Security Data-Quality Problem (`10.3`)

In PowerShell on my Windows machine, querying a `Security` Event `4688` record showed the difference between local time (`2026-11-26T14:07:35.7826015+03:00`) and UTC (`2026-11-26T11:07:35.7826015Z`). And in Parrot OS, testing `parse_iso_timestamp` from `src/analyse_events.py` across inputs showed how different timestamp strings behave:

```text
'2026-11-25T09:01:00Z'             -> 2026-11-25T09:01:00+00:00
'2026-11-25T12:01:00+03:00'        -> 2026-11-25T09:01:00+00:00
'2026-11-25T09:01:00'              -> 2026-11-25T09:01:00+00:00
'not-a-timestamp'                  -> None
```

Timelines only work when timezones, offsets, clock synchronization, timestamp precision, and event creation vs. collection vs. ingestion delays are understood rather than assumed. For future schema improvements, I plan to distinguish:
* `@timestamp`: When the source indicates the event occurred.
* `event.created`: When the event was created/recorded by the source/agent.
* `event.ingested`: When the monitoring system/collector received it.

## 4. Correlation Is Not Causation (`10.4`)

Even when `4625` $\rightarrow$ `4624` $\rightarrow$ `Sysmon 1` (`sample.exe` from `explorer.exe`) $\rightarrow$ `Sysmon 3` (`sample.exe` $\rightarrow$ `198.51.100.70`) $\rightarrow$ `1102` appear in sequence on `WS-FIN-04`, timing alone does not prove one event caused the next.

Inspecting the keys in `data/raw/ws_fin_04_events.jsonl` showed:
* **Present keys:** `['channel', 'destination_ip', 'event_id', 'host', 'message', 'parent_process', 'process_name', 'source_ip', 'timestamp', 'username']`
* **Absent correlation/detail keys in this snippet:** `['logon_id', 'TargetLogonId', 'SubjectLogonId', 'process_guid', 'ProcessGuid', 'parent_process_guid', 'pid', 'ProcessId', 'source_port', 'destination_port', 'file_hash']`

Strong correlation depends on identifiers and context actually present for the provider and configuration—such as account SID or logon ID, `ProcessGuid`, PID and process creation time (since PIDs can be reused), parent process identity, host identity, source/destination details, and timestamps.

## 5. Collection Coverage Matters (`10.5`)

On my Windows test machine, running `auditpol /get /category:"Logon/Logoff","Detailed Tracking","Policy Change"` and checking `Get-WinEvent -ListLog Security, Microsoft-Windows-Sysmon/Operational` (`IsEnabled: True`, `LogMode: Circular`) showed why collection visibility has to be checked before treating missing records as proof that something didn't happen (for instance, `Process Creation` showed `Success` under `Detailed Tracking`, while `Process Termination` and several other subcategories showed `No Auditing`, and both logs were set to `Circular` retention).

Whenever an expected event is absent, I check these six questions:
1. Was the event type enabled?
2. Was the relevant audit policy configured?
3. Was the log source available?
4. Did the collector receive the event?
5. Was the event dropped, filtered, or overwritten?
6. Was the time window correct?

## 6. Operational Discipline and Reproducibility (`10.6`)

Across my Section 10 checks, I ran `python -m unittest discover -s tests -v` (`Ran 7 tests in 0.005s` — `OK`), committed `day-24/docs/10-evidence-vs-interpretation.md` (`[main d2eae2a] Add hands-on Section 10 evidence vs interpretation notes`), pushed to `origin/main`, and confirmed `nothing to commit, working tree clean`.

Good operational discipline means recording the time window and source, preserving original data where policy allows, stating assumptions and uncertainty clearly, staying strictly within authorized read-only boundaries, rechecking findings before closing work, and never producing impressive technical language without being able to reproduce the result.

## 7. What I Must Remember

* **Never silently turn a hypothesis into a fact.**
* **Correlation is not causation, and absence of evidence is not automatically evidence of absence.**
* **Never produce impressive technical language without being able to reproduce the result.**

## Reference Resources

* [NIST SP 800-61 Rev. 3 — Incident Response Recommendations and Considerations for Cybersecurity Risk Management](https://csrc.nist.gov/pubs/sp/800/61/r3/final)
* [Elastic Common Schema (ECS) — Event Fields & Timestamps (`@timestamp`, `event.created`, `event.ingested`)](https://www.elastic.co/docs/reference/ecs/ecs-event)
* [SANS — Incident Handling & SOC Triage Guidance](https://www.sans.org/cyber-security-skills/incident-handling/)