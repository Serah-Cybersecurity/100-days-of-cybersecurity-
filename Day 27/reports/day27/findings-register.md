# Day 27 — Posture Assessment Findings Register

- **Asset Label:** `local-training-device`
- **Baseline:** `day27-learning-baseline-v1` (v1.0)
- **Collection Timestamp (UTC):** `2026-11-27T19:33:46.2900328Z`
- **Raw Evidence:** `data/collected/day27/windows-posture.json`
- **Derived Assessment:** `reports/day27/posture-assessment.json`

## Summary Counts
- **PASS:** 7
- **FAIL:** 0
- **REVIEW:** 0
- **UNKNOWN:** 0

## Control Findings

| Control | Status | Expected | Observed | Evidence Path | Notes |
| :--- | :--- | :--- | :--- | :--- | :--- |
| Microsoft Defender Antivirus Enabled | `PASS` | `true` | `true` | `controls.defender.antivirus_enabled` | Active mode verified |
| Microsoft Defender Real-Time Protection Enabled | `PASS` | `true` | `true` | `controls.defender.real_time_protection_enabled` | Real-time protection active |
| Windows Firewall Domain Profile Enabled | `PASS` | `true` | `true` | `controls.firewall_profiles.domain.enabled` | Domain profile enabled |
| Windows Firewall Private Profile Enabled | `PASS` | `true` | `true` | `controls.firewall_profiles.private.enabled` | Private profile enabled |
| Windows Firewall Public Profile Enabled | `PASS` | `true` | `true` | `controls.firewall_profiles.public.enabled` | Public profile enabled |
| UAC EnableLUA | `PASS` | `1` | `1` | `controls.uac.enable_lua` | Admin Approval Mode enabled |
| UAC PromptOnSecureDesktop | `PASS` | `1` | `1` | `controls.uac.prompt_on_secure_desktop` | Secure desktop prompt enabled |

## Validation Note
A separate synthetic snapshot (`data/training/day27/synthetic-posture-example.json`) was also evaluated into `reports/day27/synthetic-posture-assessment.json` to confirm that `FAIL` (1), `REVIEW` (2), and `UNKNOWN` (2) states trigger accurately without altering host settings.