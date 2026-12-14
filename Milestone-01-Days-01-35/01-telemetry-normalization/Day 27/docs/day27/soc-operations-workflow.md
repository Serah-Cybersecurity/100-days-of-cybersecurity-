# Day 27 Lab C - SOC Configuration Review Workflow & Standards (8.1-8.3)

## 1. Eight-Step Operational Workflow (8.1)
1. **Receive the assessment request:** Log the ticket/request, requester, and review objective.
2. **Confirm scope & baseline:** Verify asset ID (`NS-WKS-027`), environment/scope, business/endpoint owner, approved baseline (`day27-learning-baseline-v1`), and assessment window.
3. **Validate the evidence:** Verify timestamp (`2026-11-29T12:00:00.0000000Z`), source (`data/training/day27/ns-wks-027.json`), synthetic dataset flag, and collection status (`success` vs. error/missing).
4. **Assess configuration:** Compare observed values against the approved baseline—never against an ad-hoc checklist.
5. **Investigate deviations:** Separate approved exceptions, context-dependent states (`REVIEW`), missing/failed data (`UNKNOWN`), and configuration mismatches (`FAIL`).
6. **Prioritise and escalate:** Rank priority by exposure, affected assets, compensating controls, and evidence confidence.
7. **Track the authorised action:** Record owning team, approval/change ticket ID, target due date, and closure evidence.
8. **Reassess:** Collect a fresh snapshot after approved changes and compare against the prior result to verify closure.

---

## 2. Standardised Finding Format (8.2)
- **Finding ID & Status:** `CFG-027-001` - Requires review
- **Title:** Public firewall profile does not meet the learning baseline
- **Observation:** The supplied assessment data reports the `Public` firewall profile as disabled (`enabled: false`).
- **Expected state:** Enabled (`true`), according to `day27-learning-baseline-v1` (v1.0).
- **Evidence:** Synthetic JSON observation (`data/training/day27/ns-wks-027.json`) and report (`reports/day27/ns-wks-027-assessment.json`).
- **Risk interpretation:** The endpoint may lack intended host-level network filtering when connected to a network classified as Public.
- **Uncertainty:** The synthetic dataset does not establish whether the setting was intentionally managed, whether an approved exception or alternative control applies, or whether effective GPO/MDM policy differs.
- **Recommended next step:** Confirm approved endpoint policy and effective firewall configuration with the authorised endpoint administrator before making changes.
- **Conclusion:** Configuration deviation against the learning baseline. No conclusion of compromise.