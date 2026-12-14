# Building the Day 25 Investigation Timeline and Unit Tests in Python

## Why I Built a Python Timeline Script Instead of Sorting Manually

After manually inspecting and validating the nine synthetic records in `data\training\day25_endpoint_events.jsonl` in PowerShell, I moved into **Section 6** to turn the dataset into a repeatable, reviewable investigation timeline. Manually sorting and checking event records is slow and easy to get wrong once datasets grow to hundreds or thousands of lines, whereas a well-structured Python script can apply consistent validation and UTC timestamp normalization—as long as I document its assumptions and limitations clearly.

This work extends my earlier Day 24 Python telemetry analysis rather than replacing it, and keeps the original JSONL dataset untouched as the source input while treating generated CSV timelines as derived artifacts.

## 1. How `src/build_day25_timeline.py` Works Across Its Six Stages (`6.1`–`6.3`)

In PowerShell from my repository root (`C:\Users\Admin\OneDrive\Documentos\PORTFOLIO\100-days-of-cybersecurity`), I verified that `data\training\day25_endpoint_events.jsonl` existed (`Test-Path` returned `True`), created `src` and `tests` along with `src\__init__.py`, and wrote `src\build_day25_timeline.py` using UTF-8 encoding without BOM.

The script uses Python standard-library modules (`csv`, `json`, `datetime`, `timezone`, and `pathlib.Path`) with no extra external packages required, and follows six stages:

1. **Read structured records:** Reads JSONL lines from `INPUT_FILE` (`data/training/day25_endpoint_events.jsonl`) with line numbers and parses each line with `json.loads`.
2. **Validate records:** Checks that each parsed record is a JSON object (`dict`), contains all `REQUIRED_FIELDS` (`timestamp`, `host`, `source`, `event_id`, `observation`), has non-empty text for `host`, `source`, and `observation`, and has a true integer `event_id`—explicitly rejecting `bool` values (`True` or `False`) because in Python `bool` is a subclass of `int` (`isinstance(True, int)` is `True`). Optional fields (`account`, `logon_id`, `logon_type`, `source_ip`, `process_name`, `process_guid`, `parent_process_guid`) are allowed to be missing or `null` because not every Windows or Sysmon event populates every field.
3. **Normalize timestamps to UTC:** Parses ISO 8601 strings, requires timezone information (rejecting naive timestamps without timezone data), and converts to `timezone.utc`. Normalizing to UTC avoids misordering events across offsets—for example, `2026-11-26T12:00:00+03:00` converts to `2026-11-26T09:00:00+00:00` (`09:00 UTC`), which is earlier than `2026-11-26T09:30:00Z`.
4. **Quarantine invalid records:** Separates malformed JSON lines or records failing validation into `INVALID_FILE` (`reports/day25/day25_invalid_records.jsonl`) rather than silently dropping them or crashing the entire run. (In a real incident investigation, I would also preserve original raw files, record hashes, and follow formal evidence-handling procedures rather than treating a training script as a full forensic evidence-management system.)
5. **Sort chronologically and preserve fields:** Orders valid records by normalized UTC timestamp and retains the structured `OUTPUT_FIELDS` so key identifiers like `logon_id`, `source_ip`, `process_name`, and `process_guid` stay intact.
6. **Export for human review:** Writes the sorted timeline to `OUTPUT_FILE` (`reports/day25/day25_timeline.csv`) as a derived output convenient for spreadsheet review and sharing, while keeping the original JSONL dataset intact as the source for analysis.

## 2. Running the Timeline Script and Inspecting Outputs (`6.4`)

From the repository root, I ran:

```
python src/build_day25_timeline.py
Get-Content "reports/day25/day25_timeline.csv"
Get-Content "reports/day25/day25_invalid_records.jsonl"

```

Checking the actual output files on my machine—rather than assuming everything worked just because the dataset was clean—lets me verify that `reports/day25/day25_timeline.csv` contains the header plus all nine ordered synthetic events for `NS-WKS-014` (`09:00:00Z` through `09:15:00Z`) and `reports/day25/day25_invalid_records.jsonl` has zero quarantined records for the valid training file.

## 3. Unit Testing with `unittest` (`6.5`)

I wrote `tests\test_day25_timeline.py` using Python's built-in `unittest` module and ran:

```
python -m unittest discover -s tests -v

```

All **10 tests** passed (`Ran 10 tests in 0.022s` — `OK`), covering:

* **Normal & offset timestamps:** Validating UTC `Z` timestamps (`test_utc_timestamp`) and converting `+03:00` offsets into `09:00:00+00:00` (`test_timezone_conversion`).
* **Missing / naive timestamps:** Rejecting timestamps lacking timezone information (`test_reject_timestamp_without_timezone`) and rejecting records missing `timestamp` (`test_reject_missing_timestamp`).
* **Type & host validation:** Rejecting string `event_id` values (`test_reject_non_integer_event_id`), rejecting boolean `event_id` values (`test_reject_boolean_event_id`), rejecting records missing `host` (`test_reject_missing_host`), and rejecting whitespace-only/empty hostnames (`test_reject_empty_hostname`).
* **Boundary & quarantine behavior:** Accepting valid records when optional fields are absent (`test_accepts_record_with_optional_fields_absent`) and quarantining malformed JSONL lines with line numbers (`test_quarantines_malformed_jsonl_line`).

When talking about these tests, I keep four realities in mind: each test checks a specific expected behavior, passing tests do not prove an entire program is bug-free in every scenario, a failing test is helpful diagnostic feedback rather than something to hide, and a strong suite tests normal cases, invalid inputs, and boundary conditions together.

## 4. How Section 6 Applies in the Job Market (Big Tech and Global Roles)

Hiring teams for SOC automation, detection engineering, and incident response look for analysts who treat scripts and data pipelines like engineering artifacts:

* **Defensive parsing and quarantine:** Never silently dropping or crashing on malformed log lines shows maturity around real-world messy telemetry.

* **Timezone and type safety:** Normalizing to UTC and guarding against Python's `bool` / `int` edge case prevent subtle bugs in high-volume log processing.

* **Reproducible verification:** Running real inputs and unit tests—and explaining what tests *do* and *do not* prove—builds strong trust in technical interviews.

## 5. What I Need to Document and Remember

### What to Document in My Notes (`docs\day25\day25-investigation-notes.md`)

* How `src/build_day25_timeline.py` works across its six stages (read, validate, normalize UTC timestamps, sort chronologically, preserve fields, export CSV + quarantine invalid JSONL).

* Results of running `python src/build_day25_timeline.py` and inspecting both `reports/day25/day25_timeline.csv` and `reports/day25/day25_invalid_records.jsonl`.

* Results of `python -m unittest discover -s tests -v` and what additional normal, invalid, and boundary tests I added.

### What I Must Remember

* **CSV is a derived output**—keep my original JSONL dataset intact as the source for analysis.

* **In Python, `bool` is a subclass of `int`**—always check `isinstance(x, bool)` separately when validating integer fields like `event_id`.

* **Never silently discard malformed records**—quarantine them and document script assumptions and limitations.

## Reference Resources

* [Python Official Documentation — `datetime` & `timezone`](https://docs.python.org/3/library/datetime.html)

* [Python Official Documentation — `csv` Module](https://docs.python.org/3/library/csv.html)

* [Python Official Documentation — `json` Module](https://docs.python.org/3/library/json.html)

* [Python Official Documentation — `pathlib` Module](https://docs.python.org/3/library/pathlib.html)

* [Python Official Documentation — `unittest` Framework](https://docs.python.org/3/library/unittest.html)