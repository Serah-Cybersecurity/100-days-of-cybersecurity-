# Northstar Services — Preliminary Configuration Assessment (`NS-WKS-027`)

## Executive Summary
This report summarizes a preliminary configuration evaluation of synthetic workstation dataset `NS-WKS-027` (`data/training/day27/ns-wks-027.json`) against `day27-learning-baseline-v1` using `assess_posture.py`, generating `reports/day27/ns-wks-027-assessment.json`. This is a synthetic training assessment—it does not represent live endpoint telemetry, does not prove compromise, and does not establish full patch compliance.

---

## Findings

### NS027-F01 — Public Firewall Profile Disabled (`FAIL`)
- **Evidence Path:** `controls.firewall_profiles` (Public profile)
- **Expected State:** Enabled (`true`) per learning baseline
- **Observed State:** Disabled (`false`), `running_mode: "Normal"`
- **Risk Interpretation:** Disabling the Public firewall profile removes host-level network filtering on untrusted/public networks, increasing exposure to unsolicited inbound/outbound traffic; it indicates configuration drift/exposure, not proof of active compromise.
- **Reasoned Next Action:** Verify intended network exposure and GPO/MDM management for `NS-WKS-027` with the endpoint owner before re-enabling the Public profile under change control, because blind changes could disrupt legitimate remote or local test traffic if misconfigured.

### NS027-F02 — UAC Secure Desktop Prompt Disabled (`FAIL`)
- **Evidence Path:** `controls.uac.prompt_on_secure_desktop`
- **Expected State:** `1` (prompt on secure desktop enabled)
- **Observed State:** `0` (prompt on secure desktop disabled), while `enable_lua` is `1`
- **Risk Interpretation:** Prompting on the secure desktop isolates elevation prompts from standard desktop processes; disabling it weakens phishing/UI spoofing resistance during elevation prompts, though it does not by itself prove compromise.
- **Reasoned Next Action:** Confirm whether enterprise policy or accessibility/automation tooling governs this setting before restoring `1`, because changing UAC behavior without checking policy ownership can conflict with managed baselines or approved workflows.

### NS027-F03 — Limited Synthetic Patch & Telemetry Scope (`REVIEW` / Limitation)
- **Evidence Path:** `patch_inventory` (`KB-EXAMPLE-001`, `2026-11-20`) and `asset.operating_system.build_number` (`EXAMPLE-BUILD`)
- **Expected State:** Verifiable, complete patch/servicing posture (outside scope of `windows-learning-baseline-v1`)
- **Observed State:** Single synthetic placeholder entry (`KB-EXAMPLE-001`) and placeholder build (`EXAMPLE-BUILD`)
- **Risk Interpretation:** A single synthetic hotfix record does not prove full OS or application patch compliance, nor does it indicate compromise on its own.
- **Reasoned Next Action:** Request full Windows Update / servicing inventory and authorized baseline standards for `NS-WKS-027` if patch assurance is required, because a single synthetic hotfix entry cannot verify unpatched vulnerabilities or pending updates.

---

## Synthetic Dataset & Patch Compliance Limitations
- **Synthetic data only:** `ns-wks-027.json` uses synthetic/placeholder values (including `EXAMPLE-BUILD` and `KB-EXAMPLE-001`) and is not real endpoint telemetry.
- **No proof of compromise or full patch compliance:** Configuration mismatches highlight exposure or baseline drift—not intrusion—and a single synthetic hotfix item does not prove complete patch compliance.