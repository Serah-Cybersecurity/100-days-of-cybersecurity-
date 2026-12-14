# Testing Sigma Detections with Synthetic Data and Test Matrices

## Why Untested Detection Rules Aren't Enough

Writing a Sigma rule and having it pass `sigma check` or convert into SPL doesn't prove it actually works the way I expect against real event shapes. In Part 15, I moved into **testing my detections with synthetic data** so I could verify true positives and true negatives safely without touching real systems or generating live security events.

I want to be explicit about what these records are: the entries in `tests/fixtures/windows_events.jsonl` are **synthetic training records**, not authentic Windows Event Log exports and not real security incidents. They give me a controlled, repeatable baseline to verify my rule matching logic.

## Creating and Verifying `tests/fixtures/windows_events.jsonl`

Using JSON Lines (`.jsonl`) means putting **one self-contained JSON object per line**. That makes it easy to inspect individual records, count lines accurately, and parse each line cleanly in Python.

I created `tests/fixtures/windows_events.jsonl` with five synthetic Windows event records:

```jsonl
{"EventID":4625,"EventType":"Authentication","AccountName":"analyst01","Computer":"workstation01","Outcome":"Failure"}
{"EventID":4625,"EventType":"Authentication","AccountName":"analyst02","Computer":"workstation02","Outcome":"Failure"}
{"EventID":4624,"EventType":"Authentication","AccountName":"analyst01","Computer":"workstation01","Outcome":"Success"}
{"EventID":4740,"EventType":"AccountManagement","AccountName":"analyst03","Computer":"workstation03","Outcome":"AccountLocked"}
{"EventID":4624,"EventType":"Authentication","AccountName":"analyst04","Computer":"workstation04","Outcome":"Success"}
```

After saving the file, I checked the line count (`wc -l`) and parsed every non-empty line with `json.loads` in Python to verify there were 5 valid records and no formatting errors.

## Expected Test Results and Test Coverage Thinking

Tracing each of the five records against my three rules helped me think more deliberately about **test coverage**—not just whether a rule triggers on the right event, but also whether it *stays quiet* on events outside its scope:

* **Rule 1 (`EventID = 4625` — Windows Failed Logon Event Observed):**
  * **Expected matches:** **Record 1** (`analyst01`, `workstation01`, `4625`) and **Record 2** (`analyst02`, `workstation02`, `4625`).
  * **Non-matches:** Records 3, 4, and 5.

* **Rule 2 (`EventID = 4740` — Windows Account Lockout Event Observed):**
  * **Expected match:** **Record 4** (`analyst03`, `workstation03`, `4740`).
  * **Non-matches:** Records 1, 2, 3, and 5.

* **Rule 3 (`EventID = 4624 OR 4625` — Windows Authentication Events of Interest):**
  * **Expected matches:** **Record 1**, **Record 2**, **Record 3**, and **Record 5**.
  * **Non-match:** **Record 4** (`EventID: 4740`, account lockout).

Seeing **Record 4** not match Rule 3 is a great example of why negative coverage matters: Rule 3 targets authentication events (`4624` and `4625`), so an account management lockout event (`4740`) should *not* slip into its matches.

## Building and Running `tests/test_matrix.md` (`T001`–`T005`)

Next, I created `tests/test_matrix.md` to track my test cases systematically:

| Test ID | Event | Expected result | Actual result |
| :--- | :--- | :--- | :--- |
| `T001` | EventID 4625 | Rule 1 matches | Matched Records 1 & 2 (script summary printed `No match` due to alphabetical glob order) |
| `T002` | EventID 4740 | Rule 2 matches | Matched Record 4 (script summary printed `No match` due to alphabetical glob order) |
| `T003` | EventID 4624 | Rule 3 matches | Matched Records 3 & 5 (script summary printed `No match` due to alphabetical glob order) |
| `T004` | EventID 4740 | Rule 3 does not match | Rule 3 does not match (Record 4 only matched Rule 2) |
| `T005` | Unrelated event ID | No match | No match (fixture contains only `4624`, `4625`, and `4740`) |

### A Useful Bug I Caught During Testing

When I wrote a quick Python runner using `sorted(glob.glob("rules/windows/*.yml"))`, `PyYAML` wasn't installed in `.venv` at first (`ModuleNotFoundError: No module named 'yaml'`). After installing `PyYAML` into `.venv` and adding it to `requirements.txt`, the per-record check confirmed that Records 1 & 2 matched Rule 1 and Rule 3, Record 4 matched Rule 2 only, and Records 3 & 5 matched Rule 3. However, because `glob` sorted filenames alphabetically (`windows_account_lockout_event.yml` came before `windows_failed_logon_event.yml`), indexing `rules[0]` pointed to Rule 2 instead of Rule 1—causing the summary lines to print `No match`. Documenting that exact behavior in `tests/test_matrix.md` kept my test notes honest and clear.

## How This Applies in Real Work and Interviews

In SOC, detection engineering, and security engineering roles—including at larger or global tech teams—detections are increasingly tested like code before deployment. Showing that you design both positive and negative test cases, leave `Actual result` blank until tests are run, and document unexpected runner/script quirks accurately reflects mature engineering habits.

## What I Must Document and Remember

### What to Document in My Day 23 Notes / `docs/`

* Creation and JSON line-by-line verification of `tests/fixtures/windows_events.jsonl` (Records 1–5) and a clear note that these are synthetic training records, not real Windows event exports.

* Expected match results per rule (Rule 1 → Records 1–2; Rule 2 → Record 4; Rule 3 → Records 1, 2, 3, and 5, excluding Record 4).

* My `tests/test_matrix.md` (`T001`–`T005`) and my discipline of recording `Actual result` only **after** executing each test.

### What I Must Remember

* **Synthetic fixtures ≠ real logs:** Always treat fixtures as controlled test inputs for verifying logic, not proof of live production telemetry.

* **Test both matches and non-matches:** Negative test cases (`T004`, `T005`) catch overly broad matching just as positive tests catch missed events.

* **Never pre-fill `Actual result`:** Run the test first, then record what actually occurred.

## Reference Resources

* [SigmaHQ Rules Documentation](https://sigmahq.io/docs/basics/rules.html)

* [JSON Lines (JSONL) Specification](https://jsonlines.org/)

* [Detection Engineering Guide: Sigma, Testing and Coverage](https://nhimg.org/detection-engineering-guide)