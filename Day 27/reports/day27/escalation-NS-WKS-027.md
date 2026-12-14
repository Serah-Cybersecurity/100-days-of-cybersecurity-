# SOC Escalation Handoff - NS-WKS-027 (8.3)

- **Case or finding ID:** `CFG-027-001` (`NS027-F01`)
- **Affected asset:** `NS-WKS-027` (synthetic training dataset; Windows 11 Enterprise label)
- **Control and expected state:** Windows Firewall `Public` profile enabled (`true`) per `day27-learning-baseline-v1`
- **Observed state:** `Public` profile disabled (`false`); Defender `running_mode: "Normal"`
- **Evidence and collection time:** `data/training/day27/ns-wks-027.json` (`collected_at_utc: 2026-11-29T12:00:00.0000000Z`)
- **Business/security impact:** Potential loss of host firewall filtering on untrusted/Public networks; configuration drift/exposure only (does not prove compromise)
- **Confidence and limitations:** High confidence in reported JSON field value; limited by synthetic dataset scope and lack of live GPO/MDM policy context
- **Requested review or action:** Confirm effective firewall policy and whether an approved exception exists; if unauthorized, remediate via approved change control and provide a new post-change snapshot for reassessment
- **Responsible team and due date:** Endpoint / Windows Configuration Management Team (target review window: next business day / per SOC SLA)