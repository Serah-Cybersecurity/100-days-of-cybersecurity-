# Final Case Report — NS-CASE-034-001 (Alert NS-D34-001)

## Summary
Fictional Northstar Services training investigation (`NS-CASE-034-001`, alert `NS-D34-001`) on `NS-WKS-034` (`ASSET-034`) involving `svc-maint` and `ops-admin` within the `08:45–10:00 UTC` investigation window (`2026-12-08`).

## Evidence-Based Findings
- Recorded `svc-maint` added to `Workstation-Operators` (`D34-E001`, `09:00:00Z`), service-context logon (`D34-E002`, `09:02:00+00:00`), change reference `CHG-034-TRAINING` (`D34-E003`, `09:05:00Z`, `Not independently verified`), sensor health (`D34-E012`, `09:06:00Z`), `maint-agent.exe` (`D34-E004`, `09:07:00Z`), `inventory-check.exe` (`D34-E005`, `09:09:00Z`), DNS query for `updates.example.test` -> `203.0.113.44` (`D34-E010`, `09:11:45Z`), endpoint connection to `203.0.113.44:443` TCP (`D34-E006`, `09:12:00Z`), network flow observation (`D34-E009`, `09:12:02Z`), file observation for `inventory-report.dat` (`D34-E007` / `D34-E011`, `09:13:00Z`, `verdict: not_determined`), `report-viewer.exe` reusing PID `4200` under `analyst-local` (`D34-E008`, `09:14:00Z`), and `partial_visibility` (`D34-E013`, `09:18:00Z`).
- Not established: unauthorized group change, account compromise, malicious destination, data transfer, malicious file, human control, activity inside sensor gap, or confirmed incident.

## Data-Quality Findings
- Late ingestion (`D34-E006` at `09:16:40Z`; `D34-E003` at `09:17:00Z`), duplicate `D34-E006` event ID, numeric PID `4200` reuse across distinct process entities/sessions, unverified change approval, partial sensor visibility at `09:18:00Z`, and duplicate-like file records (`D34-E007` and `D34-E011`).

## Alternative Explanations
- Both an unauthorized identity/privilege sequence (Hypothesis A) and an approved maintenance operation with inventory and service check-in (Hypothesis B) remain plausible pending external verification.

## Disposition, Confidence & Potential Impact
- **Disposition:** Open — Inconclusive; escalate for authorised review.
- **Confidence:** Moderate that the synthetic sequence occurred as represented; low that purpose or authorisation is established.
- **Potential Impact:** Potentially significant (sensitive group change); actual business impact not established.

## Further Evidence Required & Synthetic Limitations
- Documented authorized requests: authoritative `CHG-034-TRAINING` record, `svc-maint` purpose/ownership, maintenance schedule, `ASSET-034` inventory, identity/process/sensor context, destination service context, and sensor gap details.
- Simplified synthetic training data with documentation-only IPs (`192.0.2.34`, `203.0.113.44`); no remediation or isolation performed.
