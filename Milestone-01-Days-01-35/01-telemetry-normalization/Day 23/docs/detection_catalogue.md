# Detection Catalogue

This catalogue tracks the detection rules in `sigma-detection-engineering-lab` so I (and anyone reviewing my repository) can see each rule's identifier, target log source, event scope, detection purpose, severity, justified MITRE ATT&CK alignment, maturity status, test coverage, known false positives, and last update date in one place.

All testing in this lab currently runs against controlled synthetic training fixtures (`tests/fixtures/windows_events.jsonl`), not real Windows Event Log exports or live incident telemetry.

---

## Rule 1: Windows Failed Logon Event Observed

* **Rule ID:** Unique Sigma UUIDv4 from `rules/windows/windows_failed_logon_event.yml` (`<rule-1-uuidv4>`)
* **Rule name:** Windows Failed Logon Event Observed (`windows_failed_logon_event.yml`)
* **Platform:** Windows
* **Log source:** Windows Security (`product: windows`, `service: security` in Sigma; maps to `source="WinEventLog:Security"` via `splunk_windows`)
* **Event ID:** `4625` (maps to `EventCode=4625` when converted to Splunk SPL)
* **Objective:** Identify failed Windows logon attempts as a foundational signal for credential errors, mistyped passwords, or potential brute-force and password-spraying activity when reviewed alongside account, host, and frequency context.
* **Severity:** Low (or the exact `level` configured inside `rules/windows/windows_failed_logon_event.yml`)
* **ATT&CK mapping:** `T1110` (Brute Force) — foundational signal only; repeated or distributed failures across accounts/hosts require volume and source context to evaluate `T1110.001` (Password Guessing) or `T1110.003` (Password Spraying), whereas single failures often reflect routine user typos or stale credentials.
* **Status:** Test / Experimental (lab training rule validated with `sigma check` and converted to SPL, not yet deployed to a production SIEM)
* **Test coverage:** Verified in `tests/test_matrix.md` (`T001` / `T005`) and `tests/test_sigma_logic.py`: matches synthetic Records 1 and 2 (`EventID: 4625` for `analyst01` on `workstation01` and `analyst02` on `workstation02`), and does not match Records 3–5 or unrelated `EventID: 4688`.
* **Known false positives:** Documented in `docs/false_positive_analysis.md` — user password typos, recently changed passwords still cached in sessions or apps, and scheduled tasks or service accounts running with expired or unrotated credentials.
* **Last modified:** 2026-11-25

---

## Rule 2: Windows Account Lockout Event Observed

* **Rule ID:** Unique Sigma UUIDv4 from `rules/windows/windows_account_lockout_event.yml` (`<rule-2-uuidv4>`)
* **Rule name:** Windows Account Lockout Event Observed (`windows_account_lockout_event.yml`)
* **Platform:** Windows
* **Log source:** Windows Security (`product: windows`, `service: security` in Sigma; maps to `source="WinEventLog:Security"` via `splunk_windows`)
* **Event ID:** `4740` (maps to `EventCode=4740` when converted to Splunk SPL)
* **Objective:** Surface Windows account lockouts so analysts can investigate whether a user account locked out due to routine credential issues/typos or due to repeated failed logon attempts and potential brute-force or disruption activity.
* **Severity:** Medium (or the exact `level` configured inside `rules/windows/windows_account_lockout_event.yml`)
* **ATT&CK mapping:** `T1110` (Brute Force) and `T1531` (Account Access Removal) when lockouts result from repeated authentication failures or disruptive attempts; single lockouts can also stem from benign password changes, stale sessions, or mistyped passwords.
* **Status:** Test / Experimental (lab training rule validated with `sigma check` and converted to SPL, not yet deployed to a production SIEM)
* **Test coverage:** Verified in `tests/test_matrix.md` (`T002` / `T004` / `T005`) and `tests/test_sigma_logic.py`: matches synthetic Record 4 (`EventID: 4740` for `analyst03` on `workstation03`), does not match Records 1–3 or 5, and is excluded by Rule 3 (`authentication_events`).
* **Known false positives:** Documented in `docs/false_positive_analysis.md` — repeated password typos by a user, password expiration/reset waves where devices or background apps retry old credentials, and helpdesk/reset troubleshooting.
* **Last modified:** 2026-11-25

---

## Rule 3: Windows Authentication Events of Interest

* **Rule ID:** Unique Sigma UUIDv4 from `rules/windows/windows_authentication_events_of_interest.yml` (`<rule-3-uuidv4>`)
* **Rule name:** Windows Authentication Events of Interest (`windows_authentication_events_of_interest.yml`)
* **Platform:** Windows
* **Log source:** Windows Security (`product: windows`, `service: security` in Sigma; maps to `source="WinEventLog:Security"` via `splunk_windows`)
* **Event ID:** `4624` or `4625` (maps to `(EventCode IN (4624, 4625))` when converted to Splunk SPL)
* **Objective:** Capture both successful (`4624`) and failed (`4625`) Windows authentication events as a broader visibility and investigation surface—helpful when tracing authentication timelines or pivoting around accounts and workstations, while recognizing that broad capture creates high baseline volume if treated as a standalone high-severity alert.
* **Severity:** Informational / Low (or the exact `level` configured inside `rules/windows/windows_authentication_events_of_interest.yml`)
* **ATT&CK mapping:** Contextual authentication visibility supporting investigations involving `T1078` (Valid Accounts) and `T1110` (Brute Force) when paired with logon type, source/host context, and surrounding events (`4625` followed by `4624`, unusual hours, or sensitive hosts); raw `4624`/`4625` events alone do not prove compromise.
* **Status:** Test / Experimental (lab training rule validated with `sigma check` and converted to SPL, not yet deployed to a production SIEM)
* **Test coverage:** Verified in `tests/test_matrix.md` (`T003` / `T004` / `T005`) and `tests/test_sigma_logic.py`: matches synthetic Records 1, 2, 3, and 5 (`4625` and `4624`), excludes Record 4 (`EventID: 4740`), and does not match unrelated `EventID: 4688`.
* **Known false positives:** Documented in `docs/false_positive_analysis.md` — high-volume routine user sign-ins (`4624`), normal background service/agent/scheduled-task logons (`4624`), and routine login typos or credential retries (`4625`).
* **Last modified:** 2026-11-25