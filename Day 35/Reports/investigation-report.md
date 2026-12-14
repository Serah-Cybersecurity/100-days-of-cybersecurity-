# Day 35 Investigation Report (Synthetic Training Data)

## 1. Purpose
Document structured timeline and hypothesis analysis for MR-WS01 (T01–T08) and Halcyon HS-WKS-035 (H01–H09).

## 2. Environment
Day 35 analytical notes and local workspace.

## 3. Input
Synthetic training event records with ingestion lag, PID reuse cases, partial telemetry warnings, and an invalid timestamp.

## 4. Method
Order valid records by UTC event_time, preserve ingestion_time separately, quarantine invalid timestamps, and evaluate competing hypotheses.

## 5. Output
UTC timelines, evidence limits, competing hypotheses, and escalation reasoning.

## 6. Interpretation
Causation and malicious intent remain unproven where telemetry is partial or durable lineage is absent.

## 7. Limitations
All records are synthetic training data with incomplete visibility.

## 8. Evidence Location
Day 35/Reports/investigation-report.md and Day 35/Documents/part-19-halcyon-challenge.md.