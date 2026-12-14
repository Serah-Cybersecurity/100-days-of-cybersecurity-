# Tier 1 Triage & Queue Prioritisation - Day 34 Lab C

## 13.1 Tier 1 SOC Analyst Role & Authority Boundaries
- **Case / Alert Reference:** `NS-CASE-034-001` / Meridian Retail `MR-CASE-034-B` (`MR-ALERT-034-B`)
- **Triage Window (UTC):** `13:00:00Z` to `14:30:00Z` on `2026-12-13` (normalized `MR-D34-EV-002` `2026-12-13T15:10:00+02:00` -> `2026-12-13T13:10:00Z`)
- **What I Did (Within Tier 1 Authority):**
  - Acknowledged the queue item and verified the event sequence across available synthetic streams (`MR-D34-EV-001` through `MR-D34-EV-011`).
  - Normalized timestamps to UTC, deduplicated repeated `MR-D34-EV-005` (`13:16:00Z`), and rejected false correlation across numeric PID `6140` (`MR-PROC-502` vs. `MR-PROC-503`).
  - Flagged unverified change reference `CHG-MR-2026-017` (`MR-D34-EV-003`, arrived late at `13:26:30Z`) and `degraded_visibility` (`MR-D34-EV-011` at `13:21:00Z`).
- **What I Did NOT Do (Outside Tier 1 Authority):**
  - Did not isolate `MR-WKS-017` (`MR-ASSET-017`, `192.0.2.17`), terminate processes, disable `it-support-17` or `svc-device-update`, or alter firewall/detection rules. Any containment or privilege change is requested/recommended for authorised owners.

## 13.2 Queue Prioritisation (8 Operational Dimensions)
| Dimension | Assessment for `NS-CASE-034-001` / `MR-CASE-034-B` | Known vs. Unknown |
| --- | --- | --- |
| **Potential Impact** | Moderate-to-significant potential impact if `Local-Support-Admins` or `svc-device-update` is abused, with no confirmed harm yet. | Known: workstation/service context; Unknown: whether `bundle-017.pkg` is authorized or benign. |
| **Urgency** | Initial sequence occurred around `13:02:00Z`-`13:24:00Z` with late ingestion up to `13:26:30Z`; requires prompt structured triage per local policy without panic isolation. | Known: event & ingestion timestamps; Unknown: whether any live follow-on activity exists outside synthetic logs. |
| **Confidence** | High confidence in chronological sequence after deduplication and PID `6140` disambiguation; low-to-moderate confidence in root intent. | Known: exact event IDs and timestamps; Unknown: package hash verification and change approval. |
| **Asset Criticality** | Workstation `MR-WKS-017` (`MR-ASSET-017`, `192.0.2.17`); evaluate against local asset criticality tier rather than assuming domain-controller criticality. | Known: host ID, hostname, IP; Unknown: business tier tag in CMDB. |
| **Identity Privilege** | Involves privileged group `Local-Support-Admins`, user `it-support-17` (added by `admin-ops-04`), and service context `svc-device-update`. | Known: actor/target/service IDs; Unknown: whether group addition had formal approval. |
| **Scope** | Centered on `MR-WKS-017` (`MR-SES-101` and `MR-SES-202`) with outbound DNS/TCP to `repo.example.net` (`203.0.113.17`). | Known: single workstation in synthetic set; Unknown: broader fleet-wide occurrence. |
| **Business Context** | References change ticket `CHG-MR-2026-017` with status `unverified_verbal_note` (`MR-D34-EV-003`) and `device-upgrade-runner.exe` / `bundle-017.pkg`. | Known: ticket string and verbal-note status; Unknown: authoritative change-management confirmation. |
| **Visibility** | Partial telemetry gap: `edr-agent-mr-017` reported `degraded_visibility` (`MR-D34-EV-011`), `MR-D34-EV-007` lacks `session_id`, and `bundle-017.pkg` has `hash_status: unverified_in_log`. | Known: degraded visibility flag and missing fields; Unknown: full unbatched telemetry during gap. |

- **Disposition:** `KEEP_OPEN_INCONCLUSIVE` (training disposition label) pending authorised verification.
