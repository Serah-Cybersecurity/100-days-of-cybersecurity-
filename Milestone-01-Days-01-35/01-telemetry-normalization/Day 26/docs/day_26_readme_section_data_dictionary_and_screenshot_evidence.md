# Day 26 — README Section, Data Dictionary, and Screenshot Evidence

> **Synthetic Training Note:** Everything in this Day 26 exercise uses synthetic training data (`NS-2026-026`, `NS-2026-027`, `NS-WKS-014`, `NS-WKS-022`, `analyst01`, `svc_test02`, and RFC 5737 documentation IP `198.51.100.27`). Nothing represents a real organization, real endpoint, real user, live security incident, or forensic chain of custody, and no containment or Windows security settings were changed.

---

## 14.2 README Section Addition (Append to Repository `README.md`)

## Day 26 — Windows Incident Triage and Case Management

### Objective

Build a lightweight, local security case management exercise using synthetic data and Python validation to practice structured intake, validation, priority reasoning, evidence separation, handover/escalation reporting, and Tier 1 operational discipline.

### Skills demonstrated

* Security case structure and lifecycle

* Initial incident triage

* Priority reasoning

* Evidence referencing

* Observation versus hypothesis separation

* JSON validation

* Python unit testing

* Analyst handover documentation

### Project structure

* `src/day26/`: Python validation script (`validate_case.py`) and package marker (`__init__.py`) for checking JSON syntax, required fields, allowed status/priority values, types, and strict UTC timestamps.

* `tests/`: Automated unit test suite (`test_day26_case.py`) verifying valid cases, timestamp rules, type checks, and `copy.deepcopy()` fixture isolation.

* `data/raw/`, `data/processed/`, and `data/training/day26/`: Separation between untouched raw inputs, derived/processed outputs, and clearly labelled synthetic training records (`case_NS-2026-026.json` and `case_NS-2026-027.json`).

* `reports/day26/`: Operational triage outputs including handover notes (`handover.md`, `handover_NS-2026-027.md`), executive/lead summary (`case-summary.md`), and escalation note (`escalation_NS-2026-027.md`).

* `docs/day26/`: Day 26 methodology, decision-making notes, Lab B documentation, analyst habit notes, interview preparation, and schema documentation.

* `screenshots/day26/`: Unedited terminal and file captures verifying setup, validation runs, unit tests, reports, and Git state.

### Requirements

* Python 3

* Git

* Standard Python library (`unittest`, `json`, `argparse`, `logging`, `datetime`, `copy`, etc.)

### Run the validator

```powershell
python src/day26/validate_case.py data/training/day26/case_NS-2026-026.json
python src/day26/validate_case.py data/training/day26/case_NS-2026-027.json
```

### Run tests

```powershell
python -m unittest discover -s tests -p "test_day26_case.py" -v
```

### Test coverage

The unit test suite (`tests/test_day26_case.py`) and CLI validation checks cover:

* **Valid inputs:** Accepting a well-formed synthetic case record with valid required fields, allowed status/priority values, and strict UTC (`Z`) timestamps (`$LASTEXITCODE` = `0`).

* **Invalid inputs & edge cases:** Rejecting invalid status or priority values (such as `"priority": "URGENT-ISH"`), missing required fields, naive or non-UTC timestamps, non-boolean values where booleans are expected, non-object top-level JSON, and UTF-8 BOM JSON syntax issues (`$LASTEXITCODE` = `1` or `2` as appropriate), while isolating test mutations via `copy.deepcopy()`.

### Evidence

* **Case records:** `data/training/day26/case_NS-2026-026.json` and `data/training/day26/case_NS-2026-027.json`

* **Validator & tests:** `src/day26/validate_case.py` and `tests/test_day26_case.py` (all 7 unit tests passing)

* **Reports:** `reports/day26/handover.md`, `reports/day26/case-summary.md`, `reports/day26/handover_NS-2026-027.md`, and `reports/day26/escalation_NS-2026-027.md`

* **Screenshots:** Stored under `screenshots/day26/` (matching our verified session captures `d26_01` through `d26_26` for setup, validation, unit tests, case/handover/escalation files, directory listings, and `git status -s`).

### Limitations

* Synthetic data only.

* No live endpoint monitoring.

* No enterprise case-management platform.

* No authentication or access control.

* No real incident-response actions.

* The priority model is illustrative.

### References

* NIST SP 800-61 Rev. 3

* NIST CSF 2.0

* CISA incident response playbooks

* Microsoft SecOps incident operations guidance

---

## 14.3 Data Dictionary (`docs/day26/data-dictionary.md`)

| Field | Type | Meaning |
| --- | --- | --- |
| `case_id` | String | Unique case identifier |
| `title` | String | Short description |
| `status` | String | Current workflow state |
| `priority` | String | P1–P4 learning priority |
| `created_at_utc` | String | Case creation timestamp |
| `updated_at_utc` | String | Last update timestamp |
| `owner` | String | Assigned analyst |
| `source` | Object | Alert origin and identifier |
| `affected_assets` | Array | Systems within the case scope |
| `evidence` | Array | Evidence references |
| `observations` | Array | Directly supported statements |
| `hypotheses` | Array | Explanations still being tested |
| `findings` | Array | Supported investigation conclusions |
| `decisions` | Array | Recorded operational decisions |
| `next_actions` | Array | Outstanding work |
| `limitations` | Array | Evidence and investigation constraints |

---

## 14.4 Screenshot Evidence & Privacy Discipline

All captures are stored under `screenshots/day26/` with readable terminal output, no cropped errors, and no altered command outputs. In our session series, this covers our setup, validation, unit test, case/handover/escalation, directory, and `git status` captures (`d26_01` through `d26_26`) alongside the standard milestone mapping below:

| Milestone Capture | What It Shows | What It Proves—and Does Not Prove |
| --- | --- | --- |
| `01_day26_structure.png` | Day 26 folders in the repository | Proves the directory structure exists; not that the code works |
| `02_environment_checks.png` | Python, Git and PowerShell versions | Proves the displayed tools were available at capture time |
| `03_valid_case.png` | Successful validation of the sample JSON | Proves that this particular record passed the validator |
| `04_invalid_case.png` | Invalid priority rejected | Proves this particular invalid value was rejected |
| `05_unit_tests.png` | Your actual test results | Proves the displayed tests passed in that run |
| `06_case_record.png` | Open JSON case record | Shows the case structure; not that the scenario is real |
| `07_handover.png` | Completed handover report | Shows your documentation; not that an actual escalation occurred |
| `08_git_status.png` | Git status and changed files | Shows the repository's state at capture time |
| `09_git_commit.png` | Successful commit | Shows a recorded commit; not that an employer has reviewed or approved the work |

### Privacy Rule

I never publish real authentication logs, employee identities, internal hostnames, passwords, tokens, access keys, private IP details, or customer information. All public portfolio records use clearly labelled synthetic data and RFC 5737 documentation addresses (`198.51.100.27`).