# Part 8 — Diagnostic Assessment & Remediation Log

## 1. 6-Stage Remediation Loop Reference
1. **Stage 1 — Identify the error:** Pinpoint the exact mistake or omission (e.g., treating a naive timestamp as valid UTC or matching events solely by recycled PID).
2. **Stage 2 — Identify the prerequisite:** Name the foundational rule or concept needed (e.g., `dt.tzinfo` presence vs. absence or durable `ProcessGuid`/lineage correlation).
3. **Stage 3 — Study the concept:** Review what it means, why it matters, how it works, common failure modes, log/code symptoms, and correct application (including the 9-point timestamp pathway for `D03`: timezone-aware strings, timezone-naive rejection, UTC conversion, `event_time` vs. `ingestion_time`, clock drift, delayed telemetry, out-of-order events, timestamp validation, and timeline reconstruction).
4. **Stage 4 — Guided practice:** Work through a targeted practice item with feedback.
5. **Stage 5 — Independent retest:** Complete a fresh, unseen scenario/test in `retest/` without hints (`retest_verification.py` passed all 3 unit tests).
6. **Stage 6 — Record honest mastery status:** Assign one of the five official levels (`Not corrected`, `Partially corrected`, `Corrected with guidance`, `Demonstrated independently`, or `Independently demonstrated and verified`).

## 2. Diagnostic Codes (`D01`–`D12`) Mapped to Assessment Areas
- `D01` (EDR architecture) -> Section A
- `D02` (Telemetry quality) -> Section B
- `D03` (Timestamp handling) -> Section C
- `D04` (Entity resolution) -> Section C / D
- `D05` (Investigation reasoning) -> Section D
- `D06` (Detection engineering) -> Section E
- `D07` (SOC case management) -> Section F
- `D08` (Python engineering) -> Section G
- `D09` (Test interpretation) -> Section E / G / J
- `D10` (Cross-platform reasoning) -> Section H
- `D11` (Evidence quality) -> Section J
- `D12` (Professional judgement) -> Section F / I / J
