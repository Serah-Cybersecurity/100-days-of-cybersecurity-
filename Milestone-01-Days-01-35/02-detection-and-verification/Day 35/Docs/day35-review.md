# Day 35 Review

## 1. Purpose
Summarize Day 35 telemetry validation, entity resolution, detection logic, and SOC triage work using synthetic training data.

## 2. Environment
Windows PowerShell and Python 3 on local workstation within the 100-days-of-cybersecurity repository.

## 3. Input
Synthetic training records covering MR-WS01/MR-WS02 (T01–T08), CA-WS-04 (C01–C05), group-change tickets, and Halcyon HS-WKS-035 (H01–H09).

## 4. Method
Validated UTC timezone parsing, separated required vs. schema-specific fields, preserved raw provenance, and evaluated privileged group additions against approved change windows.

## 5. Output
Structured assessment notes, Python validation/detection module, unit tests passing via unittest, and case reports.

## 6. Interpretation
Timestamp proximity, shared PIDs across time/hosts, or unverified change tickets do not prove malicious intent or single-session causation.

## 7. Limitations
All datasets are synthetic training data; no live SIEM/EDR ingestion or production ticket APIs are connected.

## 8. Evidence Location
Day 35/Docs/, Day 35/SRC/telemetry_validator.py, 	Day 35/Tests/test_telemetry_validator.py, and Day 35/Reports/.