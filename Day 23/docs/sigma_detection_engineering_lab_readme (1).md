# Sigma Detection Engineering Lab

## 1. Project Overview

`sigma-detection-engineering-lab` is a hands-on detection engineering lab built as part of my 100-day cybersecurity roadmap. Instead of stopping at writing a single query inside a SIEM console, I built this project to practice treating detection rules like structured, testable, and documented engineering artifacts.

Across this lab, I set up a reproducible Python virtual environment on Parrot OS, wrote Sigma rules for Windows authentication and account lockout events, validated them with `sigma check`, translated them into Splunk Search Processing Language (SPL) using `sigma convert` with the Windows pipeline, tested matching behavior against a controlled synthetic JSONL dataset (`tests/fixtures/windows_events.jsonl`), and documented false positives, limitations, and quality trade-offs. Everything in this repository uses controlled synthetic training data—not real Windows Event Log exports or live incident telemetry.

## 2. What Is Sigma?

Sigma is an open, vendor-agnostic signature format written in YAML for describing log events and suspicious or notable activity in a portable way. Rather than writing separate detection logic from scratch for every SIEM platform, detection engineers author rules once in Sigma—defining metadata, `logsource`, `detection` selections/conditions, and severity—and compile them into platform-specific queries.

In this lab, tools like `sigma-cli`, `pySigma`, and `pysigma-backend-splunk` (along with the Windows processing pipeline) bridge that gap by validating Sigma rules and translating them into target query languages such as Splunk SPL.

## 3. Project Objectives

My main goals for this repository were to build practical habits that hold up in real security operations and detection engineering teams:

* Author clean, valid Sigma YAML rules with unique identifiers (`id`), clear `logsource` definitions, and explicit `detection` logic.
* Validate rule structure and logic before conversion so syntax or condition errors get caught early.
* Translate Sigma rules into Splunk SPL and inspect how field names and logsource constraints map across pipelines.
* Test expected matches and non-matches against a controlled synthetic dataset (`tests/fixtures/windows_events.jsonl`) using both a test matrix (`tests/test_matrix.md`) and a Python test harness (`tests/test_sigma_logic.py`).
* Analyze false positives, alert fatigue risks, over-tuning trade-offs, and technical limitations honestly instead of treating every match as a high-severity alert.
* Organize rules, tests, converted queries, documentation, quality reports, and visual evidence into a clean Git repository.

## 4. Tools and Technologies

* **Operating System:** Parrot OS (Linux terminal workflow)
* **Language & Environment:** Python 3 with an isolated virtual environment (`.venv`) and `requirements.txt`
* **Detection & Conversion Toolchain:** `sigma-cli`, `pySigma`, `pysigma-backend-splunk`, and Windows pipeline support (`pysigma-pipeline-windows`), plus `PyYAML` for YAML parsing in helper checks
* **Target SIEM Query Format:** Splunk SPL (`converted/splunk/*.spl`)
* **Version Control & Evidence:** Git, GitHub, Markdown documentation, and curated terminal screenshots in `screenshots/`

## 5. Repository Structure

```text
sigma-detection-engineering-lab/
│
├── README.md
│
├── rules/
│   ├── windows/
│   │   ├── windows_failed_logon_event.yml
│   │   ├── windows_account_lockout_event.yml
│   │   └── windows_authentication_events_of_interest.yml
│   │
│   └── linux/
│
├── tests/
│   ├── fixtures/
│   │   └── windows_events.jsonl
│   │
│   ├── expected/
│   │
│   ├── test_matrix.md
│   └── test_sigma_logic.py
│
├── converted/
│   └── splunk/
│
├── docs/
│   ├── sigma_fundamentals.md
│   ├── detection_methodology.md
│   ├── false_positive_analysis.md
│   ├── data_dictionary.md
│   └── limitations.md
│
├── reports/
│   └── detection_quality_report.md
│
├── screenshots/
│
└── requirements.txt
```

## 6. Detection Architecture

The workflow in this lab follows a clear progression from source rule to tested output and documentation:

1. **Authoring (`rules/windows/*.yml`):** Define Windows detection rules in YAML with `logsource` (`product: windows`, `service: security`) and `EventID` selection logic.
2. **Validation (`sigma check`):** Verify rule structure, schema/metadata expectations, and condition logic before translating to another format.
3. **Backend Conversion (`sigma convert`):** Run `sigma-cli` / `pySigma` with `-t splunk` and `-p splunk_windows` to generate `.spl` queries in `converted/splunk/`.
4. **Logic & Fixture Verification (`tests/`):** Evaluate matching against `tests/fixtures/windows_events.jsonl` using `tests/test_matrix.md` and `tests/test_sigma_logic.py` (as well as YAML-aware fixture checks).
5. **Quality, False-Positive & Limitation Analysis (`docs/` & `reports/`):** Document benign causes, noise risks, over-tuning dangers, data field mappings, and lab boundaries.

## 7. Detection Rules

Currently, the repository contains three Windows rules under `rules/windows/`:

* **`windows_failed_logon_event.yml`:** Targets failed Windows logon activity (`EventID: 4625`) as a foundational signal for authentication errors, credential issues, or brute-force/password-spray attempts.
* **`windows_account_lockout_event.yml`:** Targets Windows account lockout events (`EventID: 4740`) where repeated failed authentication attempts or credential issues lock an account.
* **`windows_authentication_events_of_interest.yml`:** Broadly captures Windows authentication events of interest (`EventID: 4624` for successful logons and `EventID: 4625` for failed logons) to support visibility and investigation context.

## 8. Rule Validation

Before relying on converted queries, I validate the Sigma rules in `rules/windows/` using `sigma check` inside the active `.venv`:

```bash
sigma check rules/windows/
```

Running `sigma check` confirms that the YAML structure, detection selections, and condition expressions pass validation cleanly (`0 errors, 0 condition errors and 0 issues`) so broken syntax or invalid conditions don't slip downstream.

## 9. Splunk Conversion

To translate the Sigma rules into Splunk SPL, I convert each rule with `-t splunk` and `-p splunk_windows` and save the output under `converted/splunk/`:

```bash
sigma convert -t splunk -p splunk_windows rules/windows/windows_failed_logon_event.yml > converted/splunk/windows_failed_logon_event.spl
sigma convert -t splunk -p splunk_windows rules/windows/windows_account_lockout_event.yml > converted/splunk/windows_account_lockout_event.spl
sigma convert -t splunk -p splunk_windows rules/windows/windows_authentication_events_of_interest.yml > converted/splunk/windows_authentication_events_of_interest.spl
```

Through the Windows pipeline, `logsource` (`product: windows`, `service: security`) and `EventID` map into Splunk search constraints such as `source="WinEventLog:Security" EventCode=4625`, `source="WinEventLog:Security" EventCode=4740`, and `source="WinEventLog:Security" (EventCode IN (4624, 4625))`.

## 10. Synthetic Test Dataset

`tests/fixtures/windows_events.jsonl` is a JSON Lines (`.jsonl`) file containing five synthetic training records—one JSON object per line—representing Windows authentication and account lockout test events:

* **Record 1:** `EventID: 4625`, `EventType: Authentication`, `AccountName: analyst01`, `Computer: workstation01`, `Outcome: Failure`
* **Record 2:** `EventID: 4625`, `EventType: Authentication`, `AccountName: analyst02`, `Computer: workstation02`, `Outcome: Failure`
* **Record 3:** `EventID: 4624`, `EventType: Authentication`, `AccountName: analyst01`, `Computer: workstation01`, `Outcome: Success`
* **Record 4:** `EventID: 4740`, `EventType: AccountManagement`, `AccountName: analyst03`, `Computer: workstation03`, `Outcome: AccountLocked`
* **Record 5:** `EventID: 4624`, `EventType: Authentication`, `AccountName: analyst04`, `Computer: workstation04`, `Outcome: Success`

These records are controlled synthetic test fixtures created for local verification—they are **not** real Windows Event Log exports or production security data.

## 11. Test Results

I tracked expected versus actual test behavior in `tests/test_matrix.md` (`T001`–`T005`) and ran `python tests/test_sigma_logic.py` against `tests/fixtures/windows_events.jsonl`:

* **`failed_logon` (`EventID == 4625`):** Matched **2** records (Records 1 and 2: `analyst01` on `workstation01` and `analyst02` on `workstation02`).
* **`account_lockout` (`EventID == 4740`):** Matched **1** record (Record 4: `analyst03` on `workstation03`).
* **`authentication_events` (`EventID in (4624, 4625)`):** Matched **4** records (Records 1, 2, 3, and 5), properly excluding Record 4 (`EventID: 4740`).
* **Negative / non-match checks:** Verified that `authentication_events` skips `4740` (Record 4) and that unrelated event IDs (such as `4688`) do not match any of the three rules.

During testing, I also ran into practical lessons—such as installing `PyYAML` when a script needed `yaml`, avoiding alphabetical `glob` index assumptions when matching rules to test cases, and recording `Actual result` only after executing tests.

## 12. False Positive Analysis

Catching an event is not the same as delivering high-signal detection. In a real environment, password typos, expired credentials, password resets, and routine service or scheduled task authentications happen constantly. Alerting on every raw `4625`, `4740`, or `4624` event without context can create heavy noise and analyst fatigue, while overly broad allow-lists can hide real brute-force, password-spraying, or lateral movement activity.

Detailed notes for each rule—covering intended behavior, legitimate explanations, expected noise sources, investigation context, tuning ideas, and over-tuning risks—are documented in `docs/false_positive_analysis.md`.

## 13. MITRE ATT&CK Mapping

Single event IDs are foundational signals rather than standalone proof of an attack, so mappings here are framed with care and context:

* **Failed Logon (`EventID 4625`):** Commonly associated with **MITRE ATT&CK T1110 (Brute Force)**—such as password guessing or password spraying when observed across repeated or distributed attempts—while isolated events also occur from everyday user typos or stale credentials.
* **Account Lockout (`EventID 4740`):** Often relevant when investigating **T1110 (Brute Force)** or **T1531 (Account Access Removal)** if repeated bad logons lock a user account, though legitimate lockouts also happen from mistyped passwords or cached credentials.
* **Authentication Events of Interest (`EventID 4624` / `4625`):** Provides broad authentication visibility across successful and failed logons (useful alongside investigations involving **T1078 Valid Accounts** or **T1110** when paired with source, logon type, and behavioral context).

## 14. Limitations

* **Synthetic data only:** `tests/fixtures/windows_events.jsonl` contains five small synthetic records and does not capture real enterprise log volume, messy field values, or live attack behavior.
* **Single-event logic:** The current rules evaluate individual events rather than multi-event sequences, time windows, or behavioral baselines.
* **Logic harness vs. full pipeline execution:** `tests/test_sigma_logic.py` manually checks predicate logic in Python; while I also added a YAML-parsing check and converted SPL files, full end-to-end verification against live/sample Splunk search results is a separate step.
* **Lab scope:** Developed and tested in a local Parrot OS lab environment rather than a production SOC or enterprise SIEM deployment.

## 15. Lessons Learned

* **Structure and validation catch mistakes early:** Validating rules with `sigma check` and keeping files organized makes rules much easier to maintain and review.
* **Test both matches and non-matches:** Checking what a rule *should not* match is just as important as checking what it *should* match.
* **Balance signal, noise, and blind spots:** Good detection engineering weighs precision, recall, context, performance, and over-tuning risks rather than chasing raw alert counts.
* **Honest documentation builds credibility:** Clearly stating synthetic data boundaries, test limitations, and tuning trade-offs makes technical work far more trustworthy.

## 16. Future Improvements

* Add Linux detection rules under `rules/linux/` and corresponding synthetic Linux fixtures.
* Expand `tests/expected/` with structured expected-output files and automated assertions comparing actual vs. expected matches.
* Execute the converted SPL queries in `converted/splunk/` inside a Splunk instance against sample Windows security events and record those results in `tests/test_matrix.md`.
* Add correlation/threshold logic and automated CI/CD checks (such as `sigma check` and conversion verification on commits/pull requests).