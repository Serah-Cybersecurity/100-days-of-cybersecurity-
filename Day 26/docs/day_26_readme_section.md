## Day 26 — Windows Incident Triage and Case Management

### Objective

Build a lightweight, local security case management exercise using synthetic Windows security data, structured JSON case records, Python validation (`validate_case.py`), unit tests (`test_day26_case.py`), and shift handover/escalation documentation—practiced from first principles in Windows PowerShell (`C:\Users\Admin\OneDrive\Documentos\PORTFOLIO\100-days-of-cybersecurity`).

### Skills demonstrated

* **Security case structure and lifecycle:** Creating independent synthetic case records (`NS-2026-026` and `NS-2026-027`) with explicit timestamps, status (`Open`), and owner tracking (`analyst01`) without cloning or mutating prior cases.

* **Initial incident triage:** Applying an eight-step Tier 1 operational workflow (intake, scope, validation, context, prioritization, documentation, decision, and handover) while respecting Tier 1 guardrails.

* **Priority reasoning:** Selecting and justifying priorities (`P3`) based on impact, urgency, scope, and evidence confidence rather than inflating severity without supporting evidence.

* **Evidence referencing:** Tracking labelled evidence items (`EV-026-001`, `EV-027-001`, `EV-027-002`) with file paths, collection times, original vs. derived flags (`is_original`), and explicit limitations.

* **Observation versus hypothesis separation:** Keeping factual observations and empty unproven `findings` (`[]`) strictly distinct from testable hypotheses and unknowns.

* **JSON validation:** Validating case syntax, required fields, allowed status/priority values, and explicit UTC timestamps via `src/day26/validate_case.py` (exit code `0` on valid inputs, `1` on validation errors, `2` on syntax/I/O errors).

* **Python unit testing:** Testing valid and invalid inputs in `tests/test_day26_case.py` with `unittest` and `copy.deepcopy()` fixture isolation (all 7 tests passing in `0.002s`–`0.003s`).

* **Analyst handover documentation:** Writing clear, reproducible shift handovers, case summaries, triage methodology notes, and structured Tier 1 escalation messages.

### Project structure

* `data/training/day26/`: Synthetic JSON case records (`case_NS-2026-026.json` for Lab A on `NS-WKS-014` and `case_NS-2026-027.json` for Lab B on `NS-WKS-022` / `svc_test02`).

* `src/day26/`: Case validation script (`validate_case.py`) and package marker (`__init__.py`).

* `tests/`: Automated unit tests (`test_day26_case.py`) verifying valid records, invalid status/priority values, missing fields, non-UTC/naive timestamps, boolean checks, top-level types, and `deepcopy()` isolation.

* `docs/day26/`: Triage methodology (`triage-methodology.md`) and schema/field reference (`data-dictionary.md`).

* `reports/day26/`: Shift handovers, case summaries, and Tier 1 escalation notes (`handover_NS-2026-027.md`, `escalation_NS-2026-027.md`, and related Day 26 reports).

* `screenshots/day26/`: Terminal and workflow screenshots captured from local PowerShell runs (`Get-Location`, `validate_case.py`, `unittest`, `Get-ChildItem`, and `git status -s`).

### Requirements

* **Python 3** (for running `src/day26/validate_case.py` and `unittest` discovery)

* **Git** (for tracking Day 26 files and commits cleanly)

* **Standard Python library** (`unittest`, `copy`, `json`, `datetime`, `pathlib`/`sys`—no third-party packages required)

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

The test suite in `tests/test_day26_case.py` (7 unit tests, passing in `0.002s`–`0.003s`) covers:

* **Valid inputs:** Accepts valid case records (`case_NS-2026-026.json` / fixtures) with valid status, priority, and explicit UTC ISO 8601 timestamps.

* **Invalid inputs & edge cases:** Rejects invalid status and priority values (such as an invalid priority string), missing required fields, naive or non-UTC timestamps, non-boolean values where booleans are expected, and non-object top-level JSON structures, while using `copy.deepcopy()` so nested mutations do not leak across test cases.

### Evidence

* **Case Records:** `data/training/day26/case_NS-2026-026.json` and `data/training/day26/case_NS-2026-027.json`

* **Validation & Test Code:** `src/day26/validate_case.py` and `tests/test_day26_case.py`

* **Reports & Notes:** `reports/day26/handover_NS-2026-027.md`, `reports/day26/escalation_NS-2026-027.md`, `docs/day26/triage-methodology.md`, and `docs/day26/data-dictionary.md`

* **Screenshots:** Captured under `screenshots/day26/` from local PowerShell sessions (showing `Get-Location`, `validate_case.py` passing on `case_NS-2026-026.json` and `case_NS-2026-027.json`, all 7 unit tests passing in `0.002s`–`0.003s`, `Get-ChildItem` file listings, and `git status -s`).

### Limitations

* **Synthetic data only:** All scenarios, hosts (`NS-WKS-014`, `NS-WKS-022`), accounts (`analyst01`, `svc_test02`), alert IDs (`ALT-NS-2026-026`, `ALT-NS-2026-027`), and RFC 5737 documentation IPs (`192.0.2.44`, `203.0.113.20`, `198.51.100.27`) are synthetic training records.

* **No live endpoint monitoring:** No real endpoints or live Windows event/EDR/SIEM streams were queried.

* **No enterprise case-management platform:** Cases are stored as local JSON files and Markdown notes rather than a production SOAR/ticketing platform.

* **No authentication or access control:** No RBAC, audit signing, or multi-user access controls are enforced on local files.

* **No real incident-response actions:** No host isolation, account disabling, credential resets, firewall changes, or Windows security configuration changes were performed.

* **The priority model is illustrative:** `P1`–`P4` tiers (such as `P3`) demonstrate structured reasoning around impact, urgency, scope, and confidence rather than a production SLA matrix.

### References

* **NIST SP 800-61 Rev. 3** (Incident Response Recommendations and Considerations)

* **NIST CSF 2.0** (Cybersecurity Framework — Detect & Respond functions)

* **CISA incident response playbooks** (Structured triage, scoping, and escalation practices)

* **Microsoft SecOps incident operations guidance** (Tier 1 triage, evidence discipline, and human-in-the-loop guardrails)