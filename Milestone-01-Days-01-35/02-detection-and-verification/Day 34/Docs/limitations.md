# Investigation Limitations — NS-CASE-034-001

- **Synthetic Training Dataset:** All records belong to a fictional Northstar Services training scenario (`NS-CASE-034-001`) using documentation-only IP addresses (`192.0.2.34`, `203.0.113.44`) and simulated telemetry rather than live production logs[cite: 25, 27, 28, 37].
- **Unverified Authorisation & Account Context:** Change reference `CHG-034-TRAINING` is recorded as scheduled with approval detail `"Not independently verified"`, and `svc-maint` ownership or maintenance schedules are not independently confirmed in the dataset[cite: 28, 36].
- **Sensor Visibility Gap & Late Telemetry:** Endpoint agent health reports `partial_visibility` at `09:18:00Z` (`D34-E013`), and records such as `D34-E006` (`09:16:40Z`) and `D34-E003` (`09:17:00Z`) arrived after their event times, limiting completeness[cite: 28, 30, 36].
- **Incomplete Attribution & Unproven Impact:** Logs show process execution, DNS resolution (`updates.example.test` -> `203.0.113.44`), TCP port `443` activity, and `inventory-report.dat` (`verdict: not_determined`), without proving payload contents, human control, malicious intent, data exfiltration, or confirmed incident impact[cite: 26, 28, 30, 34, 36].
- **No Containment or Remediation Performed:** This exercise is analytical only and performed no endpoint isolation, account changes, or system remediation[cite: 37].
