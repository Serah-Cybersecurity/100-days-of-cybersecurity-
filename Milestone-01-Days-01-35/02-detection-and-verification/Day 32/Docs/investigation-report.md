# Day 32 Investigation Summary ? `NS-WKS-032`

See `reports/day32/findings/investigation-report.md` and `reports/day32/findings/timeline.csv` for the generated run output (`7` valid records, `0` quarantined records, `7` correlation links, verdict `NOT_DETERMINED`)[cite: 38, 39, 40].

## Key Takeaways
- **Chronology (`09:55:00Z` to `10:00:10Z`):** `ID-032-001` (`user_logon`) precedes `EDR-032-001` (`training-app.exe`), `EDR-032-002` (`helper-component.exe`), `DNS-032-001` (`service.example.test` -> `203.0.113.40`), `EDR-032-003` (`endpoint_network_connection`), `NET-032-001` (`network_flow`), and `HEALTH-032-001` (`sensor_heartbeat`)[cite: 39, 40].
- **Uncertainties & Gaps:** `NET-032-001` lacks `host.asset_id` and `process` attribution, DNS-to-flow matching is approximate, and synthetic records cannot prove intent (`NOT_DETERMINED`)[cite: 39, 40].
