# Chain of Custody & Evidence Integrity Register

## Evidence Summary Table

| Evidence ID | Description | Source System | Collection Timestamp (UTC) | Collected By | SHA-256 Integrity Hash | Storage Location |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **EV-001** | Synthetic Alert Queue (lert-queue.jsonl) | Local Lab Environment | 2026-11-02T15:00:00Z | Analyst (Serah) | $h1 | lab/data/alert-queue.jsonl |
| **EV-002** | Synthetic Case Context (case-context.md) | Local Lab Environment | 2026-11-02T15:05:00Z | Analyst (Serah) | $h2 | lab/data/case-context.md |
| **EV-003** | Malformed Test Queue (malformed.jsonl) | Local Test Suite | 2026-11-02T15:12:00Z | Analyst (Serah) | $h3 | 	ests/malformed.jsonl |

---

## Evidence Handling Protocols

1. **Acquisition Protocol:** All log files and datasets are ingested into read-only analytical directories to prevent accidental modification during triage.
2. **Verification Protocol:** Prior to running parsing scripts or performing forensic investigations, the SHA-256 hash is calculated and verified against the acquisition baseline.
3. **Storage & Access Protocol:** Evidence files reside inside structured project folders (lab/data/ and 	ests/) with standard access permissions.
4. **Retention & Cleanup:** Evidence is maintained strictly for portfolio documentation and lab verification.