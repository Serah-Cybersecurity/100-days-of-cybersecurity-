# Detection Quality Report

## Executive Summary

When I built the initial Windows detection rules in `sigma-detection-engineering-lab`, my main goal was to practice the end-to-end engineering workflow: authoring valid Sigma YAML rules (`rules/windows/*.yml`), validating them with `sigma check`, translating them into Splunk SPL (`converted/splunk/*.spl`) via the Windows pipeline, and verifying matching logic against a controlled synthetic dataset (`tests/fixtures/windows_events.jsonl`).

This report evaluates the current quality of those detections from a practical SOC and detection engineering perspective. Because these rules are lab detections tested on five synthetic records rather than live enterprise telemetry, this report focuses on **qualitative quality dimensions**, **precision vs. recall trade-offs**, **noise and context risks**, and **concrete next steps**—not artificial production precision or recall percentages calculated off a tiny test file.

## Balancing Coverage, Accuracy, Performance, Explainability, and Operational Value

A common trap early in detection engineering is assuming a detection is strong just because it catches something unusual or matches a log event. In practice, a genuinely useful detection has to balance five core traits:

* **Coverage:** Whether the rule monitors the intended behavior and log source without glaring blind spots.

* **Accuracy:** Whether it surfaces relevant activity (true positives) without flooding analysts with false alarms (false positives) or missing real activity (false negatives).

* **Performance:** Whether the converted query or detection runs cleanly and efficiently without creating unnecessary search overhead or latency.

* **Explainability:** Whether the rule logic and metadata are clear enough that another analyst or engineer can tell *why* it matched and what to check next.

* **Operational value:** Whether the detection provides practical signal and triage context rather than raw, unactionable volume.

## Scope of Evaluated Detections

* **`windows_failed_logon_event.yml`:** Matches Windows failed logon events (`EventID: 4625` / `source="WinEventLog:Security" EventCode=4625`).

* **`windows_account_lockout_event.yml`:** Matches Windows account lockout events (`EventID: 4740` / `source="WinEventLog:Security" EventCode=4740`).

* **`windows_authentication_events_of_interest.yml`:** Matches Windows authentication events of interest (`EventID: 4624` or `4625` / `source="WinEventLog:Security" (EventCode IN (4624, 4625))`).

* **Test Fixture & Checks:** Five synthetic JSONL records in `tests/fixtures/windows_events.jsonl`, `tests/test_matrix.md` (`T001`–`T005`), and `tests/test_sigma_logic.py` (plus negative/non-match checks including `EventID: 4688`).

## Assessment Across the Seven Detection Quality Dimensions

| Dimension | Question | Assessment | Detailed Observations | 
| ----- | ----- | ----- | ----- | 
| **Coverage** | Does the rule identify the intended behaviour? | **Scoped / Foundational** | Covers three core Windows Security event IDs (`4625`, `4740`, and `4624`/`4625`) in a lab environment, while leaving multi-event correlation, Linux rules (`rules/linux/`), and broader Windows event coverage for future expansion. | 
| **Precision** | How many matches are genuinely relevant? | **Low-to-Moderate if Unrefined** | Catching `4625`, `4740`, or `4624` matches legitimate everyday activity (typos, password resets, routine logons, service/task activity) as well as suspicious attempts; precision depends heavily on context, correlation, and environment scoping. | 
| **Recall** | How much of the relevant activity is detected? | **Good for Exact EventIDs in Lab** | Reliably matches the exact `EventID` values defined in each rule against the synthetic fixture, though real-world recall depends on complete log ingestion, field/pipeline accuracy, and covering behavioral variants beyond a single event ID. | 
| **Noise** | How many irrelevant alerts are generated? | **Potentially High on Broad/Raw Rules** | Especially for `windows_authentication_events_of_interest.yml` (`4624` and `4625`) and raw `4625` events in active environments—high routine volume can cause alert fatigue if treated as high-severity standalone alerts. | 
| **Performance** | Can the query run efficiently? | **Lightweight at Lab Scale** | Simple equality and `IN` checks on `EventID` / `EventCode` under `WinEventLog:Security` are straightforward, though production search performance always depends on time range, index scoping, and data volume in Splunk. | 
| **Context** | Does the alert provide enough information? | **Foundational / Needs Enrichment** | Captures core event, account, host, and outcome details in the fixture, but real triage benefits from logon type, source network/host details, privilege status, and surrounding event sequences (`4625` $\rightarrow$ `4740` or `4624`). | 
| **Maintainability** | Can another analyst understand the rule? | **Strong for a Starter Lab** | Rules follow clean YAML structure, pass `sigma check` with zero errors, map cleanly to `.spl` files, and pair with `tests/test_matrix.md`, `docs/false_positive_analysis.md`, `docs/data_dictionary.md`, and `docs/limitations.md`. | 

## Precision vs. Recall: Why I Don't Claim Production Metrics from a 5-Line Fixture

In detection engineering, **precision** measures the proportion of detected events that are genuinely relevant:

$$
\text{Precision} = \frac{\text{True\ Positives}}{\text{True\ Positives} + \text{False\ Positives}}
$$

And **recall** measures the proportion of relevant events that were successfully detected:

$$
\text{Recall} = \frac{\text{True\ Positives}}{\text{True\ Positives} + \text{False\ Negatives}}
$$

I intentionally avoid reporting fake production precision or recall numbers based on `tests/fixtures/windows_events.jsonl`. Five synthetic lines cannot represent real user habits, background services, or attacker behavior at scale. In real operations, the trade-off between precision and recall is constant:

* **Too many irrelevant alerts / low precision** $\rightarrow$ **alert fatigue**, slower analyst response, and a higher chance that real attacks get buried in routine noise.

* **Over-aggressive exclusions or missing visibility / low recall** $\rightarrow$ **blind spots** where real brute-force, password-spraying, or unauthorized logon activity goes undetected.

## False-Positive and Tuning Takeaways

As detailed in `docs/false_positive_analysis.md`:

* **Legitimate and noisy sources** include mistyped passwords, stale or recently rotated credentials, service/scheduled-task authentications, password reset waves, and normal user sign-ins (`4624`).

* **Tuning** should focus on adding helpful investigation context, reviewing patterns/frequency or adjacent events (such as failed logons preceding a lockout or successful logon), and scoping carefully—while avoiding overly broad allow-lists (such as sweeping host, subnet, or shared account exclusions) that can hide real attacker activity.

## Actionable Next Steps to Improve Quality

1. **Test converted SPL in Splunk:** Run the `.spl` queries in `converted/splunk/` against sample or indexed Windows data in Splunk and compare actual results against expected test cases in `tests/test_matrix.md`.

2. **Strengthen automated test assertions:** Build out `tests/expected/` and expand test scripts so actual vs. expected outcomes are verified cleanly rather than relying only on manual inspection or hardcoded predicates.

3. **Evolve from single events to richer context and correlation:** Pair event visibility with correlation/threshold logic and richer investigation context around accounts, hosts, sources, and time windows.

4. **Expand cross-platform and CI/CD rigor:** Add Linux rules under `rules/linux/` and automate validation and conversion checks in CI/CD.

## What I Must Document and Remember

### What to Document in My Day 23 Notes / Repository

* This quality assessment (`reports/detection_quality_report.md`) covering the five core balance traits and all seven quality dimensions (`Coverage`, `Precision`, `Recall`, `Noise`, `Performance`, `Context`, `Maintainability`) across the three Windows rules.

* Why precision and recall trade off in real operations and why synthetic fixture counts are not treated as production metrics.

* Concrete follow-up steps for Splunk search execution, test assertions, context/correlation, and CI/CD automation.

### What I Must Remember

* **A matching rule is not automatically a high-quality detection:** Balance coverage, accuracy, performance, explainability, and operational value.

* **Protect both signal and visibility:** Reduce unnecessary noise thoughtfully without creating dangerous blind spots through over-tuning.

* **Keep claims grounded in evidence:** Be transparent about what has been tested in the lab and what still needs real-world or SIEM-level validation.