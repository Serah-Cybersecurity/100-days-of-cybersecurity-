# Adding a Python Test Harness and Moving Toward Detection-as-Code

## What a Python Test Harness Does—and Where It Fits

After building my synthetic event fixture (`tests/fixtures/windows_events.jsonl`) and setting up `tests/test_matrix.md`, I wanted a quick way to test my detection logic locally in Python. In Part 16, I created `tests/test_sigma_logic.py` as an extra logic sanity check against my five synthetic Windows event records.

What I want to be clear about up front is that a simple Python test harness is **not** a replacement for testing converted SPL inside Splunk. Splunk has its own search parser, field names (`EventCode` vs. `EventID`), logsource filters (`source="WinEventLog:Security"`), and data behavior that a quick in-memory Python check doesn't replicate.

## Building and Running `tests/test_sigma_logic.py`

Inside `~/cybersecurity-journey/day-23` with my `.venv` activated, I created `tests/test_sigma_logic.py` with helper logic to load `tests/fixtures/windows_events.jsonl` and evaluate three detection functions: `failed_logon_rule`, `account_lockout_rule`, and `authentication_events_rule`:

```python
import json
from pathlib import Path

DATA_FILE = Path("tests/fixtures/windows_events.jsonl")


def load_events():
    events = []
    with DATA_FILE.open("r", encoding="utf-8") as file:
        for line in file:
            if line.strip():
                events.append(json.loads(line))
    return events


def failed_logon_rule(event):
    return event.get("EventID") == 4625


def account_lockout_rule(event):
    return event.get("EventID") == 4740


def authentication_events_rule(event):
    return event.get("EventID") in (4624, 4625)


def main():
    events = load_events()
    tests = {
        "failed_logon": failed_logon_rule,
        "account_lockout": account_lockout_rule,
        "authentication_events": authentication_events_rule,
    }

    for rule_name, rule_function in tests.items():
        matches = [
            event
            for event in events
            if rule_function(event)
        ]
        print(f"\nRule: {rule_name}")
        print(f"Matches: {len(matches)}")
        for event in matches:
            print(
                event["EventID"],
                event["AccountName"],
                event["Computer"]
            )


if __name__ == "__main__":
    main()
```

## Verifying Output Line by Line Against Expected Results

To verify the output carefully, I didn't just glance at the counts—I checked both **how many** records matched and **which exact records** appeared (and didn't appear) against my five numbered lines in `tests/fixtures/windows_events.jsonl` (`nl -ba tests/fixtures/windows_events.jsonl`):

* **Record 1:** `EventID: 4625`, `AccountName: analyst01`, `Computer: workstation01`, `Outcome: Failure`

* **Record 2:** `EventID: 4625`, `AccountName: analyst02`, `Computer: workstation02`, `Outcome: Failure`

* **Record 3:** `EventID: 4624`, `AccountName: analyst01`, `Computer: workstation01`, `Outcome: Success`

* **Record 4:** `EventID: 4740`, `AccountName: analyst03`, `Computer: workstation03`, `Outcome: AccountLocked`

* **Record 5:** `EventID: 4624`, `AccountName: analyst04`, `Computer: workstation04`, `Outcome: Success`

Running `python tests/test_sigma_logic.py` gave me:

* **`failed_logon` (`EventID == 4625`):** `Matches: 2` — `4625 analyst01 workstation01` (Record 1) and `4625 analyst02 workstation02` (Record 2), with Records 3, 4, and 5 excluded.

* **`account_lockout` (`EventID == 4740`):** `Matches: 1` — `4740 analyst03 workstation03` (Record 4).

* **`authentication_events` (`EventID in (4624, 4625)`):** `Matches: 4` — Records 1, 2, 3, and 5 (`4625` and `4624`), while skipping Record 4 (`4740`).

I also ran a quick one-liner test with an unrelated event (`EventID: 4688`) and confirmed all three rules returned `False`.

## Critical Limitation of a Hardcoded Python Harness

Looking closely at `tests/test_sigma_logic.py`, there is a major limitation I need to keep in mind:

1. **It manually re-implements the detection logic in Python** (`event.get("EventID") == 4625`, etc.).

2. **It does not parse my actual Sigma YAML files** (`rules/windows/*.yml`), so if a `.yml` rule has a typo, broken selection, or wrong value, `test_sigma_logic.py` won't catch that drift.

3. **It does not prove `pySigma` / Splunk backend conversion or real Splunk execution**—meaning it doesn't verify whether `--target splunk --pipeline splunk_windows` produces accurate SPL or how that SPL behaves against data in Splunk.

## Applying the 5-Step Detection-as-Code Workflow

To close that gap and work closer to real Detection-as-Code practices, I walked through the five-step flow:

1. **Load Sigma rules directly from source control (`.yml` files):** Read rule definitions from `rules/windows/*.yml` rather than hardcoding event IDs in Python.

2. **Validate their structure:** Run `sigma check rules/windows/` to verify syntax, structure, and Sigma logic (`0 errors, 0 condition errors and 0 issues`).

3. **Convert them using the target backend:** Convert the rules with `sigma convert -t splunk -p splunk_windows` into `converted/splunk/` and inspect the generated SPL (`source="WinEventLog:Security" EventCode=4625`, `source="WinEventLog:Security" EventCode=4740`, and `source="WinEventLog:Security" (EventCode IN (4624, 4625))`).

4. **Execute against a controlled test dataset:** Run checks against `tests/fixtures/windows_events.jsonl` (covering expected matches and non-matches) using `tests/check_rules_against_fixture.py`—and test converted SPL in Splunk against sample/indexed data.

5. **Compare actual and expected results:** Check what actually matched against what was expected before treating any test as passed.

## How This Applies in Real Work and Interviews

In SOC, detection engineering, and security engineering roles—including at larger or global tech teams—Detection-as-Code workflows are standard. Being able to explain *why* a hand-written Python helper is only an extra check, how YAML parsing + validation + backend conversion + controlled fixture testing fit together, and why you always compare actual vs. expected results shows practical engineering maturity.

## What I Must Document and Remember

### What to Document in My Day 23 Notes / `docs/`

* Exact verification steps and outputs from running `python tests/test_sigma_logic.py` against `tests/fixtures/windows_events.jsonl` (`2` matches for `failed_logon`, `1` for `account_lockout`, and `4` for `authentication_events` skipping Record 4).

* Why `test_sigma_logic.py` has a critical limitation (hardcoded Python predicates, no `.yml` rule parsing, and no verification of `pySigma` / Splunk backend conversion or Splunk search execution).

* How I applied the 5-step Detection-as-Code workflow (`.yml` rule loading → `sigma check` validation → `sigma convert` to SPL → controlled fixture testing → comparing actual vs. expected results).

### What I Must Remember

* **Always verify both match counts and exact matched records** (and confirm non-matching records are excluded).

* **A Python logic test harness is an extra sanity check—not a substitute** for validating `.yml` rules, converting through the target backend, and testing converted SPL in Splunk.

* **Always compare actual results against expected results** rather than assuming a test passes.

## Reference Resources

* [Sigma Getting Started Guide](https://sigmahq.io/docs/guide/getting-started.html)

* [SigmaHQ `pySigma` Repository](https://github.com/SigmaHQ/pySigma)

* [Splunk Blog — What Is Detection as Code (DaC)?](https://www.splunk.com/en_us/blog/learn/detection-as-code.html)

* [Building a CI/CD Pipeline for Sigma Rules](https://andreafortuna.org/2026/06/22/sigma-cicd-pipeline/)