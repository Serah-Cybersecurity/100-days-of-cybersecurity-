# Testing

## Environment

- **Operating System:** Parrot OS (`Linux parrot 7.0.9+parrot7-amd64 #1 SMP PREEMPT_DYNAMIC Parrot 7.0.9-1parrot1 (2026-05-28) x86_64 GNU/Linux`)
- **Python Version:** Python 3.13.5 (inside `.venv`)
- **Test Runner:** `unittest` discovery (`tests/test_analyse_events.py` and fixture `tests/fixtures/out_of_order_events.jsonl`)

## Test Command

From `~/cybersecurity-journey/day-24`:

```bash
python -m unittest discover -s tests -v
```

## Test Cases

| Test | Expected behaviour |
|---|---|
| Valid event (`test_valid_event`) | Accepted (`validate_event` returns `None`) |
| Missing host (`test_missing_host`) | Rejected (`Missing required field: host`) |
| Invalid timestamp (`test_invalid_timestamp`) | Rejected (`Invalid timestamp format`) |
| Non-integer event ID (`test_invalid_event_id_type`) | Rejected (`Invalid event_id: expected integer`) |
| Non-object record (`test_non_object_event` / non-dict check) | Rejected (`Event must be a JSON object`) |
| Malformed line quarantine (`test_analyse_events_quarantines_malformed_lines`) | Invalid/malformed lines are quarantined without crashing analysis |
| Chronological sorting & event groupings (`test_chronological_sorting_and_event_groupings`) | Valid events sort chronologically and populate summary groupings |
| Out-of-order fixture sorting (`test_fixture_out_of_order_file_sorts_chronologically`) | Out-of-order records in `tests/fixtures/out_of_order_events.jsonl` sort chronologically in `timeline` |

## Results

- **Latest recorded test run (2026-11-26):** `Ran 7 tests in 0.005s` — `OK` (**7 passed**, **0 failed**).
- **Earlier test runs in my lab progression:** `Ran 5 tests in 0.002s` — `OK` (initial Lab A suite) and `Ran 6 tests in 0.006s` — `OK` (Lab B expanded suite).
- **Reproducibility check (2026-11-26):** Running `src/analyse_events.py` twice on `data/raw/ws_fin_04_events.jsonl` produced identical analytical counts and `timeline` output (`Valid records: 6`, `Invalid records: 0`).

## Known Test Gaps

- Edge-case timezone offset comparisons (such as non-UTC offsets vs `Z` and naive timestamps).
- Large-file streaming and throughput/memory tests.
- CLI argument failure/edge-case tests (such as missing `--input` file handling).
- Additional fixtures for missing-field and malformed-JSON edge cases.