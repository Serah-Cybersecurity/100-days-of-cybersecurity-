# Lab A — Build a Structured Security Case (Day 26)

## Why Lab A Matters for My Case-Management Workflow

In **Lab A**, I moved from checking my environment to building and testing a structured synthetic case record (`NS-2026-026`) for a fictional Northstar Services scenario involving `NS-WKS-014` and account `analyst01`. Instead of keeping triage notes scattered or unverified, I created a clear directory structure, saved a structured JSON case record, built a Python validator with explicit exit codes, tested a deliberate failure, and ran automated unit tests to verify the validation logic.

Everything in this lab uses **synthetic training data**—it does not represent a real organization, real user, real security incident, or forensic evidence.

## 1. Creating the Project Structure (`5.1`)

From my repository root (`C:\Users\Admin\OneDrive\Documentos\PORTFOLIO\100-days-of-cybersecurity`), I used PowerShell to create the required directories with `New-Item -ItemType Directory -Force`:

* `data\training\day26`

* `src\day26`

* `tests`

* `docs\day26`

* `reports\day26`

* `screenshots\day26`

Using `-Force` lets the loop create missing directories cleanly without throwing errors if any directory already exists, and `Get-ChildItem -Recurse -Directory` confirms the folder layout on disk (while keeping in mind that folder creation only verifies structure, not file contents or code correctness).

## 2. Creating the Structured Case Record (`5.2`)

I wrote `data\training\day26\case_NS-2026-026.json` using `[System.IO.File]::WriteAllLines` with UTF-8 encoding without a BOM (`[System.Text.UTF8Encoding]::new($false)`) and verified it with `Test-Path` (`True`).

In my record, I structured the fields so each piece of information has a clear role:

* **Metadata & ownership:** `case_id` (`"NS-2026-026"`), `title`, `status` (`"Open"` in my case record/validator allowlist), `priority` (`"P3"`), `created_at_utc`, `updated_at_utc`, and `owner` (`"analyst01"`).

* **Alert origin & scope:** `source` (`system`, `alert_id`, `received_at_utc`), `summary`, `affected_assets` (`["NS-WKS-014"]`), and `entities` (`accounts`, `logon_ids` including `0x4A1` and `0x4A2`, `process_guids` including `{TRAINING-PROC-001}`, and `ip_addresses`).

* **Evidence & reasoning separation:** `evidence` (`EV-026-001` with `is_original: false` and explicit training-record limitations), `observations` (what is stated/observed), `hypotheses` (possible explanations to test), `findings` (left empty `[]` until backed by verified evidence), `decisions`, `next_actions`, `escalation` (`required: false`), and `limitations` (explicitly noting synthetic data and initial validator scope).

## 3. JSON Validation Concepts, Implementation, and Execution (`5.3`–`5.7`)

### Syntax vs. Structural vs. Semantic Validation (`5.3`)

A file can be valid JSON syntax yet contain values that break case rules (such as `"priority": "URGENT-ISH"`). That is why I separate:

* **Syntax validation:** Is the JSON well-formed and free of syntax errors or unexpected BOM bytes?

* **Structural validation:** Are the required fields present and of the expected types (objects/dicts, arrays/lists, strings, booleans, `None`/`null`)?

* **Semantic validation:** Are values within allowed sets and consistent with rules (such as allowed `priority` and `status` values and valid UTC timestamps)?

### Building and Running `src\day26\validate_case.py` (`5.4`–`5.6`)

I saved `src\day26\validate_case.py` (UTF-8 without BOM, `Test-Path` returning `True`) using standard-library modules (`argparse`, `json`, `logging`, `sys`, `datetime`, `pathlib`), `REQUIRED_FIELDS`, `ALLOWED_STATUSES`, `ALLOWED_PRIORITIES`, and clear exit codes (`0` for success, `1` for validation failure, and `2` for I/O or JSON syntax failure).

Running `python src\day26\validate_case.py data\training\day26\case_NS-2026-026.json` from the repository root printed `INFO | Validation passed for case 'NS-2026-026' (data\training\day26\case_NS-2026-026.json).` and set `$LASTEXITCODE` to `0`—useful because automated pipelines depend on exit codes rather than parsing human messages alone.

### Testing a Deliberate Failure and Catching a BOM Detail (`5.7`)

When I created a temporary copy (`data\training\day26\case_invalid.json`) with `"priority": "URGENT-ISH"`:

* **First attempt (`Set-Content -Path $invalidCopy -Encoding utf8`):** PowerShell wrote a UTF-8 BOM, so `validate_case.py` flagged a JSON syntax error (`Unexpected UTF-8 BOM`) and returned `$LASTEXITCODE` = `2`.

* **Second attempt (`[System.IO.File]::WriteAllText(..., [System.Text.UTF8Encoding]::new($false))`):** Without the BOM, `validate_case.py` parsed the JSON and failed semantic validation with `Case validation failed: Invalid priority 'URGENT-ISH'. Allowed values: ['P1', 'P2', 'P3', 'P4']` and `$LASTEXITCODE` = `1`, after which I removed the temporary `case_invalid.json` file.

I also keep in mind the initial limitations of this first validator version: it does not validate every nested field deeply, enforce full state transitions, verify `updated_at_utc` relative to `created_at_utc`, check evidence hashes, authenticate analysts, prevent concurrent edits, or enforce access control.

## 4. Unit Testing and Troubleshooting (`5.8`–`5.9`)

I saved `tests\test_day26_case.py` (UTF-8 without BOM, `Test-Path` returning `True`) using `unittest` and `copy.deepcopy()` so tests mutating nested lists or dictionaries (`affected_assets`, `entities`, `evidence`, `escalation`) stay isolated from `VALID_CASE`.

Running `python -m unittest discover -s tests -p "test_day26_case.py" -v` from the repository root executed all **7 tests** (`Ran 7 tests in 0.003s` — `OK`) and returned `$LASTEXITCODE` = `0`:

* `test_accepts_valid_case_and_utc_timestamps`

* `test_deepcopy_isolates_nested_mutation`

* `test_rejects_invalid_status_and_priority`

* `test_rejects_missing_required_field`

* `test_rejects_naive_or_non_utc_timestamps`

* `test_rejects_non_boolean_where_boolean_expected`

* `test_rejects_non_object_top_level`

### Troubleshooting Habits I Keep Handy (`5.9`)

* If `python` isn't found, check `py --version`; if `git` isn't found, check existing installations/`PATH` before reinstalling.

* Run `unittest` from the repository root so `src` imports resolve cleanly (and add `__init__.py` in `src` and `src\day26` if package imports need explicit package markers).

* Use `copy.deepcopy()` whenever mutating nested fixtures in tests, and check line/column numbers if a JSON syntax error occurs.

## 5. How Lab A Applies in the Job Market (Big Tech & Global Roles)

In SOC automation, detection engineering, and security tooling roles, teams care deeply about **data contracts and clean failure handling**:

* **Schema + semantic checks stop bad records early:** Catching malformed JSON or invalid enums/timestamps before downstream scripts or dashboards consume them prevents silent bugs.

* **Exit codes and isolated unit tests are standard engineering practice:** Returning meaningful exit codes (`0`, `1`, `2`) and writing independent test cases that don't mutate shared state are expectations across software and security engineering teams globally.

## 6. What I Document and What I Must Remember

### What I Document

* My created Day 26 directory layout (`data\training\day26`, `src\day26`, `tests`, `docs\day26`, `reports\day26`, `screenshots\day26`) and `data\training\day26\case_NS-2026-026.json` record (noting `findings` starts empty `[]` until backed by evidence and `limitations` explicitly flags synthetic data).

* My actual `validate_case.py` runs (valid case exit code `0`, BOM syntax check exit code `2`, invalid priority test exit code `1`) and actual `unittest` output (`Ran 7 tests in 0.003s` — `OK`, exit code `0`).

### What I Must Remember

* **This scenario and dataset are synthetic**—never treat them as real telemetry, real incidents, or real forensic evidence.

* **Only record actual outputs I have run myself** rather than pasting unverified example outputs.

* **Use `copy.deepcopy()`** when mutating nested test fixtures so tests stay isolated.

## Reference Resources

* [Python Documentation — `json` Encoder and Decoder](https://docs.python.org/3/library/json.html)

* [Python Documentation — `unittest` Framework](https://docs.python.org/3/library/unittest.html)

* [Python Documentation — `pathlib` Object-Oriented Filesystem Paths](https://docs.python.org/3/library/pathlib.html)

* [Python Documentation — `argparse` Parser for Command-Line Options](https://docs.python.org/3/library/argparse.html)