# Day 27 — Engineering Limitations & Assessment Semantics

## 1. Scope & Intent
`collect_windows_posture.ps1` and `assess_posture.py` form a read-only Windows posture learning prototype. They evaluate a narrow set of host configuration indicators against an educational baseline (`day27-learning-baseline-v1`). This tooling is not an enterprise compliance scanner and does not certify CIS, NIST, or Microsoft security benchmark compliance.

---

## 2. Known Engineering Limitations (Subsection 6.2)

1. **Baseline Schema & Type Validation:**
   - *Current behavior:* Checks that required keys exist in `baseline["checks"]` and validates `bool` vs. `int` inside individual check helpers.
   - *Limitation:* A full baseline schema validator is not yet enforced before execution; unexpected extra keys or malformed metadata fields are not rejected upfront.
2. **Full Nested Observation Schema Validation:**
   - *Current behavior:* Validates top-level keys (`schema_version`, `collected_at_utc`, `asset`, `controls`).
   - *Limitation:* Nested structures (`controls.defender`, `controls.firewall_profiles`, `controls.uac`) are handled defensively per check rather than validated against a strict JSON Schema upfront.
3. **Defender Provider Context:**
   - *Current behavior:* Flags non-matching Defender checks as `REVIEW` when `running_mode` equals `"Passive"`.
   - *Limitation:* Does not query Windows Security Center (`ROOT\SecurityCenter2`) to identify which third-party antivirus provider is registered and active.
4. **Duplicate Firewall Profile Handling:**
   - *Current behavior:* Maps `firewall_profiles` by lowercased profile `name` into a dictionary.
   - *Limitation:* Malformed input containing duplicate profile names (`Domain`, `Private`, `Public`) would overwrite earlier entries instead of flagging an ambiguous dataset.
5. **Timestamp Normalization & Parsing:**
   - *Current behavior:* Records `collected_at_utc` in ISO-8601 UTC format (`ToUniversalTime().ToString("o")`).
   - *Limitation:* The Python engine preserves `collected_at_utc` as a string without parsing and enforcing timezone-aware UTC normalization or staleness thresholds.
6. **Collector Version & Script Integrity Hash:**
   - *Current behavior:* Records `schema_version` (`"1.0"`).
   - *Limitation:* Does not embed a collector script version or SHA-256 hash of `collect_windows_posture.ps1` in the collected JSON for end-to-end provenance tracking.
7. **Separation of Raw Evidence & Derived Reports:**
   - *Current practice:* Raw snapshots are stored untouched in `data/collected/day27/windows-posture.json`, while derived outputs are written to `reports/day27/posture-assessment.json`.
   - *Discipline required:* Downstream scripts must never overwrite raw collection artifacts in place.
8. **Sensitive Information Minimization:**
   - *Current practice:* Uses the privacy-safe asset label `"local-training-device"` instead of the machine's real hostname or user account identifiers.
   - *Discipline required:* Any future expansion (such as local user or service enumeration) must redact hostnames, SIDs, and tokens before committing artifacts to a public portfolio.

---

## 3. Why `UNKNOWN` Is a Professional Result (Subsection 6.3)

| Outcome | Condition | Engineering Meaning |
| :--- | :--- | :--- |
| **`PASS`** | Collection succeeded and observed value matches baseline expectation | Control aligns with the specific learning baseline check |
| **`FAIL`** | Collection succeeded and observed value differs from baseline expectation | Verifiable configuration discrepancy requiring investigation (not automatic proof of compromise) |
| **`REVIEW`** | Collection succeeded, but context determines legitimacy (e.g., Defender `Passive` mode) | Automated check cannot decide safely without verifying approved third-party AV or policy context |
| **`UNKNOWN`** | Collection failed (`collection_status != "success"`) or field was missing/malformed | Insufficient evidence to evaluate control state; never misreported as `FAIL` |

---

## 4. Operational & Portfolio Guardrails
- **Read-only execution:** Collection scripts inspect state only and never modify registry keys, firewall rules, or Defender settings.
- **No false `FAIL`s:** Missing permissions, unavailable modules, or cmdlet errors always map to `UNKNOWN`.
- **Evidence integrity:** Raw observations (`data/collected/day27/`) remain separated from derived findings (`reports/day27/`).