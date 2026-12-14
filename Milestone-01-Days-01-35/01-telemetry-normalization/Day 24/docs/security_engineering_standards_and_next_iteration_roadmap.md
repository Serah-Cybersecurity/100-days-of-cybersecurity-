# Security Engineering Standards and Next-Iteration Roadmap

## Making the Analyser Easier to Test, Review, and Maintain

Working through **Section 6** of Day 24 made me look at my code the way a senior engineer or code reviewer does: not just *"does this run on my happy-path file?"*, but *"how does it behave on broken inputs, can someone else reproduce the exact same counts, are tests clean and fixture-backed, is real telemetry protected, and is the code structured for maintainability rather than unnecessary length?"*

In my Parrot OS workspace (`~/cybersecurity-journey/day-24` with `.venv` active), I put several of these engineering checks through hands-on verification and added a test fixture plus a new unit test before pushing to GitHub.

## 1. Hands-On Verification of Error Handling, Reproducibility, and Fixtures

### Testing Graceful Error Handling and Quarantine on Mixed Input
To verify that `analyse_events()` validates before processing and isolates malformed or incomplete lines without crashing the run, I ran a temporary test script (`tempfile.TemporaryDirectory()`) containing one valid record alongside four broken lines (`missing host`, `event_id` passed as a string `"4624"`, invalid timestamp `"not-a-date"`, and malformed JSON):

```
Valid count: 1
Invalid count: 4
  Line 2 -> Missing required field: host
  Line 3 -> Invalid event_id: expected integer
  Line 4 -> Invalid timestamp format
  Line 5 -> Malformed JSON: Expecting property name enclosed in double quotes


```

The tool did not crash—it counted the one valid record and quarantined all four bad records with exact line numbers and clear failure reasons.

### Verifying Deterministic Reproducibility Across Runs
To confirm that identical input produces consistent analytical counts, I ran `python src/analyse_events.py` twice on `data/raw/ws_fin_04_events.jsonl` writing to `/tmp/run1.json` and `/tmp/run2.json` (with separate quarantine paths `/tmp/q1.jsonl` and `/tmp/q2.jsonl`), then asserted equality across `total_valid_records`, `total_invalid_records`, `event_id_counts`, `successful_logons`, `failed_logons`, and `timeline`:

```
Reproducibility verified: all analytical fields match identically across runs.


```

Both runs reported `Valid records: 6` and `Invalid records: 0`, and all analytical fields matched identically before I cleaned up the temporary files in `/tmp`.

### Adding `tests/fixtures/out_of_order_events.jsonl` and Reaching 7 Passing Tests
Instead of keeping every test dataset inline inside Python test methods, I created `tests/fixtures/out_of_order_events.jsonl` with events intentionally out of chronological order (`09:05:00Z`, `09:01:00Z`, `09:03:00Z`) and added `test_fixture_out_of_order_file_sorts_chronologically` to `tests/test_analyse_events.py`. Running:

```
python -m unittest discover -s tests -v


```

executed all **7 tests** cleanly (`Ran 7 tests in 0.005s - OK`). I then staged `day-24/tests/`, committed (`Add out-of-order test fixture and unit test for chronological sorting`, `[main 502064c]`), and pushed to `origin/main` (`nothing to commit, working tree clean`).

## 2. How My Day 24 Project Meets the 9 Minimum Engineering Standards

| Standard Area | Required Behaviour | How My Day 24 Project Addresses It | 
| ----- | ----- | ----- | 
| **Input handling** | Validate records before processing | Checks JSON objects, required fields (`timestamp`, `host`, `channel`, `event_id`), ISO timestamps, and integer `event_id` types before incrementing counters or building timeline entries. | 
| **Error handling** | Identify malformed data without crashing the entire run | Catches malformed JSON and schema validation errors per line, records line number and reason in `invalid_records` / quarantine output, and continues processing remaining lines. | 
| **Logging** | Record execution status and failures | Uses Python's `logging` module with timestamps and levels to report analysis completion, valid/invalid counts, and output paths. | 
| **Testing** | Test valid, invalid, and incomplete records | Covers valid events, missing fields, bad timestamps, invalid `event_id` types, malformed/incomplete record quarantine, and fixture-based chronological sorting via `unittest` (7 passing tests). | 
| **Reproducibility** | Same input should produce consistent analytical counts | Uses deterministic parsing, UTC timestamp sorting, and `.venv`, verified across two separate runs on `ws_fin_04_events.jsonl` with matching analytical fields. | 
| **Data protection** | Keep real endpoint logs private | Keeps local PowerShell exports (`security-events.csv` / `security-events.json`) out of GitHub, uses synthetic data and RFC 5737 documentation IPs in public files, and excludes `.venv/` and real exports via `.gitignore`. | 
| **Documentation** | Explain schema, assumptions, and limitations | Documents expected fields, synthetic training assumptions, known tool limitations (no `ProcessGuid`/`LogonId` correlation, file hashing, or deduplication), and reproducible setup/run commands in `README.md`, `reports/`, and `docs/`. | 
| **Git** | Commit meaningful changes | Makes focused, descriptive commits for completed work and verifies repository status after pushing to `origin/main`. | 
| **Security** | Read-only collection; no unauthorised system modification | Reads input JSONL files and Windows logs in read-only mode, writing only to designated report/quarantine/documentation paths without modifying system settings or live endpoints. | 

## 3. Future Improvements / Roadmap (Next Iteration)

Following the discipline of keeping the working core solid before adding new abstractions, here are the **10 improvements** I plan to introduce in future iterations—each aimed at making the tool easier to test, review, and maintain rather than simply longer:

1. **Typed Python functions:** Add complete type annotations across helper, validation, analysis, and CLI functions so contracts are explicit and easier to verify.

2. **Separate parser, validator, and reporting modules:** Split responsibilities into focused modules (such as parsing/loading, schema validation, timeline/aggregation logic, and report rendering) as complexity grows.

3. **Structured internal event schema:** Represent normalized records with a structured schema (such as a Python `@dataclass`) instead of passing raw dictionaries everywhere.

4. **UTC timezone enforcement:** Enforce timezone-aware UTC normalization consistently so timestamps with different offsets or naive strings never cause subtle ordering or comparison mistakes.

5. **Stable event fingerprints:** Generate a deterministic cryptographic hash (such as SHA-256 over canonical event fields) to support deduplication and stable event references independent of line numbers.

6. **Test fixtures:** Expand reusable test files under `tests/fixtures/` (for example, malformed lines, missing fields, and out-of-order timestamps) to keep test cases clean and repeatable.

7. **Configurable input path:** Parameterize input, report, and quarantine paths cleanly in core functions so callers and tests can target any file without relying on global defaults.

8. **Command-line arguments:** Continue building out `argparse` options (`--input`, `--output-report`, `--quarantine-file`, etc.) for flexible CLI execution across datasets.

9. **Machine-readable report schema:** Define a consistent, documented JSON report structure (with clear field names and optional schema version metadata) that downstream tools or scripts can parse reliably.

10. **Clear exit-code policy:** Define explicit process exit codes (for example, `0` for clean success, `1` for fatal input/runtime errors, and distinct codes when invalid/quarantined records are encountered) for automation and CI pipelines.

## 4. How This Applies in the Job Market (Big Tech & Global Roles)

Engineering teams at Big Tech companies and global security organizations look closely at how you evolve small utilities:

* **Pacing abstractions:** Adding dataclasses, extra modules, or exit codes *after* the core parser and tests work shows pragmatic engineering judgment rather than over-engineering up front.

* **Testing edge cases and determinism:** Proving that bad lines quarantine cleanly, out-of-order fixtures sort accurately, and repeated runs give identical numbers builds confidence in your tooling during code reviews and technical assessments.

* **Data hygiene and read-only safety:** Protecting real endpoint telemetry, keeping `.venv/` and `__pycache__/` out of commits, and sticking to read-only collection are baseline expectations in security engineering.

## 5. What I Must Document and Remember

### What to Document in My Notes / Repository

* How my Day 24 project satisfies all **9 minimum security engineering standards** (input validation, graceful error handling/quarantine, logging, unit tests, deterministic counts, private real-log protection, honest documentation, meaningful Git commits, and read-only execution).

* A clear **"Future Improvements / Roadmap"** section in my `README.md` or `docs/` listing the **10 next-iteration upgrades** (modularization, dataclass schema, UTC enforcement, SHA-256 event fingerprints, `tests/fixtures/`, machine-readable report schema, and explicit exit codes) so reviewers see my architectural foresight.

### What I Must Remember

* **My engineering goal is to make the tool easier to test, review, and maintain—not simply longer.**

* **Keep the core working and tested first** before layering on new abstractions.

* **Never commit real endpoint logs, `.venv/`, or `__pycache__/`** to public GitHub, and keep every collection/analysis step strictly **read-only**.

## Reference Resources

* [Python Official Documentation — `dataclasses` (Structured Internal Schemas)](https://docs.python.org/3/library/dataclasses.html)

* [Python Official Documentation — `typing` Support for Type Hints](https://docs.python.org/3/library/typing.html)

* [Python Official Documentation — `argparse` Command-Line Parsing](https://docs.python.org/3/library/argparse.html)

* [Python Official Documentation — `logging` HOWTO](https://docs.python.org/3/howto/logging.html)