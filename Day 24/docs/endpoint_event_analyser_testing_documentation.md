# Testing

## Environment

- **Operating System:** Parrot OS (`Linux parrot 7.0.9+parrot7-amd64 #1 SMP PREEMPT_DYNAMIC Parrot 7.0.9-1parrot1 (2026-05-28) x86_64 GNU/Linux`)
- **Python Version:** Python 3.13.5 (inside `.venv`)
- **Test Framework:** Python standard library `unittest`

## Test Command

From `~/cybersecurity-journey/day-24`:

```bash
python -m unittest discover -s tests -v
```

## Test Cases

| Test | Expected behaviour |
|---|---|
| Valid event | Accepted (`validate_event` returns `None`) |
| Missing host | Rejected (`Missing required field: host`) |
| Invalid timestamp | Rejected (`Invalid timestamp format`) |
| Non-integer event ID | Rejected (`Invalid event_id: expected integer`) |
| Non-object record | Rejected (`Event must be a JSON object`) |
| Malformed line quarantine (`test_analyse_events_quarantines_malformed_lines`) | Invalid/malformed lines are isolated without crashing the run |
| Chronological sorting & event groupings (`test_chronological_sorting_and_event_groupings`) | Valid events sort in chronological order and group into summary fields |
| Out-of-order fixture chronological sort (`test_fixture_out_of_order_file_sorts_chronologically`) | Out-of-order records in `tests/fixtures/out_of_order_events.jsonl` sort chronologically in `timeline` |

## Results

- **Latest recorded run (2026-11-26):** `Ran 7 tests in 0.005s` — `OK` (**7 passed**, **0 failed**, **0 skipped**, **0 errors**).
- Also verified across two repeated runs on `data/raw/ws_fin_04_events.jsonl` that core analytical counts (`total_valid_records`, `total_invalid_records`, `event_id_counts`, `successful_logons`, `failed_logons`) and `timeline` remain identical.

## Known Test Gaps

- Edge-case timezone offset comparisons (such as `+03:00` vs `Z` and naive vs offset-aware timestamps).
- Large-file streaming and performance benchmarks.
- CLI argument error handling (such as missing input files or invalid flag combinations).
- Dedicated tests verifying quarantine file contents on disk (`invalid_events.jsonl`) directly in every scenario.