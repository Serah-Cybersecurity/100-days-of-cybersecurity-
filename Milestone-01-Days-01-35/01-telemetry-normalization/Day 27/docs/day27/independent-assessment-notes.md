# Day 27 Lab B - Independent Assessment Notes (NS-WKS-027)

## 1. Input Validation & Baseline Audit
- **Input file:** `data/training/day27/ns-wks-027.json` (verified valid JSON, UTF-8 without BOM, synthetic training data).
- **Baseline applied:** `data/baselines/day27/windows-learning-baseline.json` (`day27-learning-baseline-v1`, unchanged).
- **Engine validation gaps observed in `assess_posture.py`:**
- Baseline schema/type checks happen per field rather than validating the full baseline schema upfront.
- Nested observation types (`controls.defender`, `firewall_profiles`, `uac`) are not strictly schema-validated before evaluation.
- Duplicate firewall profile names are not explicitly rejected or flagged before dictionary mapping.
- `collected_at_utc` is not parsed into a timezone-aware `datetime` object to verify strict UTC formatting or staleness.
- No collector script hash or provenance metadata is checked for synthetic inputs.

---

## 2. Independent Answers to the Eight Challenge Questions

### Q1. Direct Configuration Mismatches
- Comparing `ns-wks-027.json` against `windows-learning-baseline.json`, the explicit mismatches are the `Public` firewall profile being disabled (`enabled: false` vs. expected `true`) and UAC `prompt_on_secure_desktop` being `0` (vs. expected `1`). Defender antivirus and real-time protection are `true` (`running_mode: "Normal"`), `Domain` and `Private` firewall profiles are `true`, and UAC `enable_lua` is `1`.

### Q2. Contextual / Policy Review Items
- Even when Defender reports `running_mode: "Normal"` with `antivirus_enabled: true` and `real_time_protection_enabled: true`, `signature_last_updated` is `null` in the synthetic data, so signature freshness is not confirmed from that field alone. Disabled firewall or UAC settings also require checking device role, network exposure, and managed policy rather than inventing an unverified corporate exception.

### Q3. Disabled Firewall Profile vs. Proof of Attack
- A disabled `Public` firewall profile increases exposure to unsolicited network traffic on untrusted networks and indicates configuration drift or an exposure gap, not proof of compromise or active intrusion.

### Q4. What the Hotfix Inventory Establishes
- The `patch_inventory` entry (`KB-EXAMPLE-001`, `2026-11-20`) only shows that one synthetic placeholder hotfix identifier with that date appears in this training dataset; it does not establish live host state.

### Q5. Why Hotfix Inventory Fails to Prove Full Patch Compliance
- A single synthetic hotfix record cannot prove complete patch compliance because real servicing posture depends on cumulative and security updates, build/revision currency, pending installs or reboots, and third-party application or driver patches.

### Q6. If Defender Collection Had Failed
- If Defender collection had failed (such as `collection_status` in error or missing/unreadable fields), the result would be `UNKNOWN` rather than `FAIL` or `REVIEW`, because a collection error leaves insufficient evidence to confirm whether protection is enabled or disabled.

### Q7. Extra Info Needed Before Recommending Changes
- Before recommending configuration changes, confirm the workstation's role and network exposure, whether GPO or MDM manages the device, approved change-control windows, and whether any legitimate tools or workflows depend on the current setting.

### Q8. First Finding to Escalate & Why
- Escalate the disabled `Public` firewall profile (`NS027-F01`) first because it directly removes host firewall filtering on the Public profile, followed by reviewing `prompt_on_secure_desktop: 0` (`NS027-F02`) and noting the synthetic patch/build scope (`NS027-F03`).