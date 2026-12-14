# Sigma Detection Engineering Lab

## 1. Project Overview

`sigma-detection-engineering-lab` is my hands-on Detection-as-Code practice repository built as part of my cybersecurity learning journey. In this lab, I author Sigma detection rules in YAML, validate their structure and logic, translate them into Splunk Search Processing Language (SPL) queries, test them against controlled synthetic Windows event fixtures, and document real-world false-positive trade-offs and limitations.

Rather than keeping detection queries scattered in scratch notes or clicking around a SIEM console without version control, this repository treats detection engineering as a repeatable engineering workflow. Every rule, test fixture, test matrix, converted query, documentation file, and quality note lives together so I can inspect, test, explain, and improve my work over time.

## 2. What Is Sigma?

Sigma is an open, vendor-agnostic detection rule format written in YAML. Instead of writing a separate detection rule from scratch in every SIEM query language (such as Splunk SPL, Microsoft Sentinel KQL, or Elastic EQL), a detection engineer can express the core detection logic once in a structured Sigma rule and compile it into target SIEM queries.

A typical Sigma rule pairs metadata (such as `title`, unique `id`, `status`, `description`, `author`, `date`, and `level`) with a `logsource` block (defining the `product`, `service`, or category) and a `detection` block (defining named event `selection` or `filter` blocks and a boolean `condition`). Using `sigma-cli`, `pySigma`, and target backends/pipelines like `pysigma-backend-splunk` and `pysigma-pipeline-windows`, I can validate Sigma rules and translate them into Splunk searches consistently.

## 3. Project Objectives

My goals for this lab are practical and focused on building strong, honest engineering habits:

* **Author clean Sigma rules:** Write clear, well-structured Windows security detection rules with unique UUIDv4 identifiers, accurate `logsource` definitions, and readable `selection` / `condition` blocks.

* **Validate rules before use:** Run `sigma check` to catch YAML structure, schema, or condition errors early before attempting conversion or deployment.

* **Convert rules to Splunk SPL:** Use `sigma-cli` and `pySigma` with the Splunk backend and Windows pipeline to translate Sigma rules into SPL queries and inspect the generated output.

* **Test with controlled synthetic data:** Build a synthetic JSONL dataset (`tests/fixtures/windows_events.jsonl`), track expected vs. actual outcomes in `tests/test_matrix.md`, and run Python verification scripts to test both matches and non-matches.

* **Engineer for detection quality, not just novelty:** Analyze benign explanations, noise sources, analyst investigation context, tuning options, and over-tuning risks so I don't confuse raw event matching with high-signal detection.

* **Document limitations and build a portfolio inventory:** Maintain clear documentation, a detection catalogue, and genuine terminal screenshots that accurately reflect what works, what is synthetic, and what remains to be improved.

## 4. Tools and Technologies

* **Operating System & Shell:** Parrot OS (Linux terminal environment / Konsole)

* **Language & Isolation:** Python 3 inside a dedicated virtual environment (`.venv`) to keep dependencies isolated and reproducible (`requirements.txt`)

* **Detection & Conversion Toolchain:** `sigma-cli`, `pySigma`, `pysigma-backend-splunk`, `pysigma-pipeline-windows`, and `PyYAML`

* **Target SIEM Query Format:** Splunk Search Processing Language (SPL)

* **Version Control & Documentation:** Git, GitHub, and Markdown (`README.md`, `docs/`, `tests/`, `reports/`)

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

* `rules/windows/` holds the three Windows Sigma detection rules built in this lab, while `rules/linux/` is prepared for future Linux detection rules.

* `tests/fixtures/` stores synthetic JSON Lines (`.jsonl`) test records, `tests/expected/` is set up for structured expected-output assertions, `tests/test_matrix.md` tracks test cases (`T001`–`T005`), and `tests/test_sigma_logic.py` provides a Python logic test harness.

* `converted/splunk/` stores `.spl` queries generated from the Sigma rules.

* `docs/` and `reports/` hold my technical notes, false-positive analysis, detection catalogue, data dictionary, limitations, and quality assessment.

* `screenshots/` contains curated, genuine visual evidence from the lab.

## 6. Detection Architecture

The workflow in this lab follows a clear progression from source rule to verification and documentation:

```text
  Sigma YAML Rules (rules/windows/*.yml)
                │
                ▼
  Structural & Logic Validation (sigma check)
                │
                ├──► Backend Conversion (sigma convert -t splunk -p splunk_windows)
                │          │
                │          ▼
                │    Splunk SPL Queries (converted/splunk/*.spl)
                │
                └──► Synthetic Testing & Evaluation
                           │
                           ├──► JSONL Fixtures (tests/fixtures/windows_events.jsonl)
                           ├──► Python Logic Harness (tests/test_sigma_logic.py)
                           └──► Test Matrix & FP Register (tests/test_matrix.md, docs/false_positive_analysis.md)
```

In this stage of the lab, rules are authored as single-event YAML definitions, checked locally with `sigma check`, compiled to Splunk SPL via `sigma-cli` / `pySigma`, and tested locally against synthetic JSONL records before any live SIEM deployment is claimed.

## 7. Detection Rules

I created three Windows Security detection rules under `rules/windows/`:

1. **`windows_failed_logon_event.yml` (Windows Failed Logon Event Observed):** Targets Windows failed logon events (`EventID: 4625`) from Windows Security logs as a foundational signal for failed authentication attempts, credential errors, or potential brute-force/password-spray activity.

2. **`windows_account_lockout_event.yml` (Windows Account Lockout Event Observed):** Targets Windows account lockout events (`EventID: 4740`) from Windows Security logs, capturing moments when an account is locked out after repeated bad authentication attempts or credential issues.

3. **`windows_authentication_events_of_interest.yml` (Windows Authentication Events of Interest):** Targets Windows authentication events matching either `EventID: 4624` (successful logon) or `EventID: 4625` (failed logon) from Windows Security logs to provide broader authentication visibility for investigation and correlation.

## 8. Rule Validation

Before converting or relying on any rule, I validate my rules directory using `sigma check`:

```bash
sigma check rules/windows/
```

Running `sigma check rules/windows/` parses the Sigma YAML rules and checks syntax, required fields, structure, and conditions—confirming `0 errors, 0 condition errors and 0 issues` when the rules are properly formed. Catching formatting or condition issues here prevents broken rules from moving downstream.

## 9. Splunk Conversion

I convert Sigma rules into Splunk SPL using `sigma-cli` with the Splunk backend (`splunk`) and Windows pipeline (`splunk_windows`), saving the output into `converted/splunk/`:

```bash
sigma convert -t splunk -p splunk_windows rules/windows/windows_failed_logon_event.yml > converted/splunk/windows_failed_logon_event.spl
sigma convert -t splunk -p splunk_windows rules/windows/windows_account_lockout_event.yml > converted/splunk/windows_account_lockout_event.spl
sigma convert -t splunk -p splunk_windows rules/windows/windows_authentication_events_of_interest.yml > converted/splunk/windows_authentication_events_of_interest.spl
```

Applying the `splunk_windows` pipeline maps Sigma's `EventID` and Windows Security logsource to Splunk search terms such as:

* `source="WinEventLog:Security" EventCode=4625`

* `source="WinEventLog:Security" EventCode=4740`

* `source="WinEventLog:Security" (EventCode IN (4624, 4625))`

Inspecting the generated `.spl` files directly helps verify that field names and event code expressions match what Splunk expects.

## 10. Synthetic Test Dataset

To test rule matching safely without generating real security incidents or relying on live production logs, I created a five-record synthetic dataset at `tests/fixtures/windows_events.jsonl` in JSON Lines format (one JSON object per line):

* **Record 1:** `{"EventID":4625,"EventType":"Authentication","AccountName":"analyst01","Computer":"workstation01","Outcome":"Failure"}`

* **Record 2:** `{"EventID":4625,"EventType":"Authentication","AccountName":"analyst02","Computer":"workstation02","Outcome":"Failure"}`

* **Record 3:** `{"EventID":4624,"EventType":"Authentication","AccountName":"analyst01","Computer":"workstation01","Outcome":"Success"}`

* **Record 4:** `{"EventID":4740,"EventType":"AccountManagement","AccountName":"analyst03","Computer":"workstation03","Outcome":"AccountLocked"}`

* **Record 5:** `{"EventID":4624,"EventType":"Authentication","AccountName":"analyst04","Computer":"workstation04","Outcome":"Success"}`

**Important note:** These records are synthetic training fixtures created for testing logic—they are **not** real Windows Event Log exports and do **not** represent live production telemetry or real attacks.

## 11. Test Results

I tested my rules using both `tests/test_matrix.md` (`T001`–`T005`) and my Python logic test harness (`python tests/test_sigma_logic.py`):

* **`failed_logon` (`EventID == 4625`):** Matched **2** records — Record 1 (`4625 analyst01 workstation01`) and Record 2 (`4625 analyst02 workstation02`).

* **`account_lockout` (`EventID == 4740`):** Matched **1** record — Record 4 (`4740 analyst03 workstation03`).

* **`authentication_events` (`EventID in (4624, 4625)`):** Matched **4** records — Records 1, 2, 3, and 5 (`4625` and `4624`), while skipping Record 4 (`4740`).

* **Negative / non-match checks:** Confirmed Record 4 (`4740`) does not match `authentication_events` (`T004`), and verified with an unrelated event (`EventID: 4688`) that all three logic functions return `False` (`T005`).

I also ran into and documented practical troubleshooting details during testing—such as installing `PyYAML` inside `.venv` when `yaml` was missing, ensuring `sigma-cli` and its Splunk/Windows pipeline packages were installed in the active `.venv`, and noticing how alphabetical file ordering in quick scripts can affect index-based summaries if you aren't careful.

## 12. False Positive Analysis

Matching an event ID does not automatically mean an alert is high-signal. In `docs/false_positive_analysis.md`, I evaluate each rule across:

* **Intended Behaviour**

* **Possible Legitimate Explanations** (such as mistyped passwords, recently changed passwords with stale sessions/cached credentials, or scheduled tasks using old secrets)

* **Expected Noise Sources** (such as everyday login typos, expired/rotated service credentials, or routine `4624` successful logons across active workstations)

* **Required Investigation Context** (checking `AccountName`, `Computer`, logon/event context, whether attempts are isolated or part of a burst/spray, and surrounding `4624`/`4625`/`4740` activity)

* **Tuning Considerations** and **Risks of Over-Tuning** (warning against broad allow-lists or sweeping exclusions that could let attackers hide credential guessing or lateral movement behind exceptions)

## 13. MITRE ATT&CK Mapping

Single Windows authentication and account lockout events are foundational building blocks rather than standalone proof of an intrusion, so I map them carefully to relevant MITRE ATT&CK concepts:

* **Failed Logon (`EventID 4625`):** Commonly relevant to **Credential Access — Brute Force (`T1110`)** (including password guessing `T1110.001` or password spraying `T1110.003` when observed across repeated attempts or multiple accounts/sources), while single events also occur from ordinary user errors.

* **Account Lockout (`EventID 4740`):** Often seen alongside **Brute Force (`T1110`)** or **Account Access Removal (`T1531`)** when repeated failed authentication attempts lock an account, though benign password mistakes or stale credentials can also trigger lockouts.

* **Authentication Events of Interest (`EventID 4624` / `4625`):** Broad authentication visibility relevant to investigating **Valid Accounts (`T1078`)** and **Brute Force (`T1110`)** activity when paired with host, user, time, and sequence context.

## 14. Limitations

Being honest about boundaries is core to good engineering:

* **Synthetic fixtures ≠ production data:** `tests/fixtures/windows_events.jsonl` has only five simplified records and does not capture real Windows XML/EVTX richness, field variations, or high-volume production noise.

* **Single-event rules vs. correlation:** My current rules evaluate individual events rather than multi-event sequences, time windows, or statistical baselines.

* **Hardcoded Python logic vs. full YAML/SPL execution:** `tests/test_sigma_logic.py` checks hardcoded Python conditions rather than parsing YAML rules directly or executing converted SPL inside a live Splunk instance with indexed telemetry.

* **Environment scope:** All commands and tests in this lab stage were run in a local Parrot OS lab environment.

## 15. Lessons Learned

* **Never confuse "it matched" with "it's a great alert":** Raw `4625`, `4740`, and `4624` events need context, tuning awareness, and false-positive documentation so analysts aren't flooded with noise.

* **Test both matches and non-matches:** Checking why Record 4 (`4740`) does not match `authentication_events` and why an unrelated event (`4688`) returns `False` helps catch overly broad rules.

* **Record actual results only after running tests:** Leaving `Actual result` blank until a test runs—and documenting real quirks like missing packages or filename sort order—keeps testing honest.

* **Keep virtual environments and dependencies clean:** Always working inside `.venv` and recording packages in `requirements.txt` makes setups repeatable.

## 16. Future Improvements

* **Expand rule coverage:** Add Linux detection rules under `rules/linux/` and additional Windows rules covering other high-value security behaviors.

* **Automate YAML-to-fixture and SPL testing:** Expand automated tests under `tests/` and `tests/expected/` to parse Sigma YAML files directly, validate conversions, and run converted SPL queries against sample/ingested data in Splunk.

* **Add CI/CD checks:** Automate `sigma check`, conversion checks, and test runs on pull requests or commits.

* **Evaluate with realistic telemetry:** Test detections against richer sample datasets and real log sources to study precision, recall, noise, and query performance under realistic conditions.