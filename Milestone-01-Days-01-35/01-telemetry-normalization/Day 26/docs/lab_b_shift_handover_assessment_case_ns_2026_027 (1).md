# Shift Handover — Case NS-2026-027

* **Case ID:** `NS-2026-027` (Synthetic training scenario — not a real incident, real organization, or real user)

* **Status / Priority:** `Open` / `P3`

* **Primary Asset & Account:** `NS-WKS-022` / `svc_test02`

* **Alert ID & Times (UTC):** `ALT-NS-2026-027` | Event around `2026-11-27T02:15:00Z` | Alert received `2026-11-27T02:18:00Z` | Case created `2026-11-27T02:20:00Z` | Case updated `2026-11-27T02:25:00Z`

* **Handing Off Analyst:** `analyst01`

## 1. Summary
Alert `ALT-NS-2026-027` came into the synthetic queue at `2026-11-27T02:18:00Z` for off-hours utility activity around `2026-11-27T02:15:00Z` involving account `svc_test02` on workstation `NS-WKS-022`. When I started reviewing it, only a single synthetic alert record was available, with no full command line, no parent process chain, and no confirmed compromise. Rather than reusing Lab A (`NS-2026-026`) or copying its content with a new ID, I created a separate `NS-2026-027` case record, validated it with `validate_case.py` (`$LASTEXITCODE` = `0`), ran my 7 unit tests (`OK` in `0.003s`), and kept the case `Open` at `P3` with `findings` empty until real supporting evidence is checked.

## 2. Confirmed Observations
Stick strictly to what is directly shown in the synthetic alert context:

* Alert `ALT-NS-2026-027` was received at `2026-11-27T02:18:00Z` referencing off-hours activity around `2026-11-27T02:15:00Z` on workstation `NS-WKS-022` under account `svc_test02`.

* The synthetic record carries `logon_id` `0x8B2`, `process_guid` `{TRAINING-PROC-027}`, and documentation IP `198.51.100.27`.

* Full command lines, parent process chains, and raw authentication, process, or network logs are not attached in the initial alert record.

## 3. Work Completed & Current Assessment
* Created `data/training/day26/case_NS-2026-027.json` as an independent scenario (`NS-2026-027`, `NS-WKS-022`, `svc_test02`, `ALT-NS-2026-027`) saved as UTF-8 without BOM.

* Ran `python src\day26\validate_case.py data\training\day26\case_NS-2026-027.json` and verified `$LASTEXITCODE` equaled `0`.

* Ran `python -m unittest discover -s tests -p "test_day26_case.py" -v` and confirmed all 7 unit tests passed (`OK` in `0.003s`).

* Kept `findings` empty (`[]`) because the initial synthetic record does not prove unauthorized access or malicious intent.

## 4. Decision & Unanswered Questions
* **Decision:** Keep `status` as `Open` and `priority` at `P3` at `2026-11-27T02:25:00Z` (`analyst01`).

  * **Reason:** Only one workstation (`NS-WKS-022`) is named, compromise is unconfirmed, and confidence is limited by missing telemetry—so `P3` fits better than an urgent higher tier, while off-hours timing (`02:15Z`) and incomplete context mean I should verify rather than close it out.

* **Unanswered Questions:**

  1. Was an authorized scheduled maintenance job or automated test supposed to run under `svc_test02` around `2026-11-27T02:15:00Z`?

  2. What exact binary, command line, parent process, and network activity (if any) occurred near `02:15Z` on `NS-WKS-022`?

  3. Does `svc_test02` or `198.51.100.27` show up on any other hosts or identity/network logs?

## 5. Evidence References
* **`EV-027-001`** (`data/training/day26/case_NS-2026-027.json`, `type: synthetic_alert_record`, `is_original: true`, `collected_at_utc: 2026-11-27T02:20:00Z`): Synthetic alert summary payload for `ALT-NS-2026-027` referencing `NS-WKS-022` and `svc_test02`. **Limitation:** Synthetic training record only; lacks full command line, parent process tree, and raw endpoint/network logs.

* **`EV-027-002`** (`reports/day26/handover_NS-2026-027.md`, `type: triage_handover_note`, `is_original: false`, `collected_at_utc: 2026-11-27T02:25:00Z`): Derived shift handover note capturing initial observations, hypotheses, decision, and gaps. **Limitation:** Derived summary of synthetic training context; does not add independent raw logs.

## 6. Recommended Next Actions
1. **Check host logs around `2026-11-27T02:15:00Z`** on `NS-WKS-022` for `svc_test02`, `logon_id` `0x8B2`, and `{TRAINING-PROC-027}` (verifiable by log query results showing matching or absent events).

2. **Verify schedule and ownership** with the system or service owner for `svc_test02` and `NS-WKS-022` to see if an unlogged maintenance job or automated test ran near `02:15Z` (verifiable via owner confirmation or scheduled task/job history).

3. **Check cross-host scope** for `svc_test02` and `198.51.100.27` across other endpoints, identity logs, and network telemetry around `02:15Z` (verifiable by cross-system search output).

## 7. Actions Not Performed & Limitations
* **Actions Not Performed:** I did not alter Windows security settings, change services, disable accounts, isolate the host, or execute containment actions.

* **Limitations:** This exercise uses completely synthetic training data with placeholder identifiers and RFC 5737 documentation IP `198.51.100.27`, not a real incident. Initial telemetry is incomplete, there is no historical baseline for `svc_test02` or `NS-WKS-022`, and the first-version validator checks syntax, core structure, and allowed status/priority/UTC timestamp rules rather than deep nested checks, timestamp ordering, file hashes, or access controls.

## 8. Independent Assessment Questions
1. **Why did I choose `P3` instead of a higher priority?** Compromise is unconfirmed, only one workstation (`NS-WKS-022`) appears in the initial alert, and confidence is low because command-line, parent-process, and network details are missing. Treating an unconfirmed single-host alert with incomplete telemetry as a higher urgency tier would overstate risk ahead of evidence.

2. **What evidence would cause me to change the priority?** Confirmed unauthorized access, privileged account misuse, signs of lateral movement or activity across multiple hosts, or active ongoing malicious execution would justify raising priority.

3. **What is the strongest observation in my case?** Alert `ALT-NS-2026-027` was received at `2026-11-27T02:18:00Z` for off-hours activity (`2026-11-27T02:15:00Z`) involving `svc_test02` on `NS-WKS-022` while raw command-line, parent-process, and corroborating logs were missing from the initial record—giving me concrete anchors (`02:15Z`, `NS-WKS-022`, `svc_test02`) while showing why I cannot jump to a conclusion yet.

4. **Which hypothesis is most plausible, and what evidence would test it?** Given the `svc_test02` account name and off-hours window, an unlogged scheduled maintenance job or automated test is a practical first explanation to check—tested against scheduled task/job logs, service/asset owner confirmation, and process/parent-process records around `02:15Z`.

5. **What would make me escalate the case?** Confirmed unauthorized access, sensitive system or data exposure, spread across multiple hosts, or needing specialized incident response or host containment authority.

6. **What would justify closing it?** Corroborating endpoint and authentication logs plus owner/schedule verification showing expected, authorized maintenance or testing with no indicators of unauthorized access or compromise.

7. **What does my case record not prove?** It does not prove attacker intent, confirmed compromise, full network scope, or that no other activity occurred outside the limited synthetic record.