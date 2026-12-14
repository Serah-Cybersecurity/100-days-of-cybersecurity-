# Day 35 Detection Specification (Synthetic Training Data)

## 1. Purpose
Specify Privileged Group Membership Change Without Verified Change Approval and supporting validation rules.

## 2. Environment
Python 3 (	elemetry_validator.py and 	est_telemetry_validator.py).

## 3. Input
Synthetic group-change events, approval ticket windows, and event IDs.

## 4. Method
Check event ID deduplication, parse UTC timestamps, scope privileged groups, match approved change tickets and time windows, and flag unmatched items for review.

## 5. Output
Deterministic status/reason dictionaries (pproved_change, lag_for_review, duplicate_ignored, quarantine, enign_non_privileged).

## 6. Interpretation
Unmatched or unapproved privileged changes warrant review rather than automatic confirmed-malice labels.

## 7. Limitations
Uses in-memory synthetic dictionaries and does not model live directory replication or out-of-band approvals.

## 8. Evidence Location
Day 35/Reports/detection-specification.md, Day 35/SRC/telemetry_validator.py, and 	Day 35/Tests/test_telemetry_validator.py.