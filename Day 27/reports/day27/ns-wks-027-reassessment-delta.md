# NS-WKS-027 Before vs. After Reassessment Delta

- **Baseline:** `day27-learning-baseline-v1` (unchanged)
- **Before Report:** `reports/day27/ns-wks-027-assessment.json` (from `data/training/day27/ns-wks-027.json`)
- **Post-Change Snapshot:** `data/training/day27/ns-wks-027-reassessed.json`
- **After Report:** `reports/day27/ns-wks-027-reassessed-assessment.json`

## Summary Comparison
- **Before:** `PASS: 5`, `FAIL: 2`, `REVIEW: 0`, `UNKNOWN: 0`
- **After:** `PASS: 6`, `FAIL: 1`, `REVIEW: 0`, `UNKNOWN: 0`

## Changed Control
- **Windows Firewall Public Profile Enabled:** `FAIL` -> `PASS` (`enabled` changed from `false` to `true` in the synthetic post-change snapshot; `UAC PromptOnSecureDesktop` remains `FAIL` at `0` in this training simulation).