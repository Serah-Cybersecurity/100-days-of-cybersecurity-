# Northstar Services Identity Review — `NORTHSTAR-IND-029`

## 1. Snapshot Overview
- **Dataset ID:** `NORTHSTAR-IND-029` (`synthetic: true`)
- **Domain:** `northstar-services.example`
- **Snapshot Timestamp (UTC):** `2026-11-30T14:30:00Z`
- **Scope:** 8 synthetic user records (`U101`–`U108`, covering Finance, IT, HR, and reporting service account `U106`) and 4 synthetic groups (`GRP-PRIV-ADMIN`, `GRP-FIN-AUDIT`, `GRP-RPT-SVC`, `GRP-IT-OPS`).

## 2. Findings: Data-Quality vs. Access-Governance

### Data-Quality Issues
- **`DUPLICATE_UPN` (`d.okonkwo@northstar-services.example`):** Shared across `U101` (`d.okonkwo`, enabled, `Finance`) and `U107` (`d.okonkwo.legacy`, disabled, `Finance`). Duplicate UPNs indicate directory attribute/provisioning or archive-naming hygiene issues rather than proof of intrusion.
  - *Context needed:* Authoritative identity source records, UPN generation/provisioning rules, and account-archiving workflow logs.
- **`UNKNOWN_MEMBER_REFERENCE` (`U999` in `GRP-FIN-AUDIT`):** Group `GRP-FIN-AUDIT` (`Finance-Ledger-Reviewers`) lists member ID `U999`, which does not match any user `object_id` in the snapshot. This points to a stale/orphaned group entry, deleted user object, or incomplete snapshot export.
  - *Context needed:* Full directory export, group membership change history, and user deletion/deprovisioning logs.

### Access-Governance Issues & Contextual Review
- **`DISABLED_USER_IN_PRIVILEGED_GROUP` (`U103` / `c.benitez` in `GRP-PRIV-ADMIN`):** Disabled account `U103` appears in privileged group `GRP-PRIV-ADMIN` (`Northstar-Tier0-Admin-Sim`, `privileged: true`). While disabling an account blocks standard interactive sign-in on that account, stale privileged group membership creates lifecycle/offboarding governance risk and requires review.
  - *Context needed:* HR offboarding or role-change tickets, privileged access approval records, group nesting/delegation rules, and authentication/audit logs.
- **Contextual Access Review (`U105` / `s.alvarez` in `GRP-IT-OPS` and `U108` / `t.nair` in `GRP-IT-OPS`):** `U105` belongs to `HR` (`department: "HR"`) yet appears in `GRP-IT-OPS` (`IT-Operations-Support`), and disabled `HR` user `U108` also appears in `GRP-IT-OPS`. Cross-department membership may be legitimate (for example, temporary project coordination or HRIS support) or an example of access drift/incomplete offboarding.
  - *Context needed:* Approved access request tickets, time-bound role assignments, manager sign-off, and actual permissions granted by `GRP-IT-OPS`.

## 3. Limitations and Non-Proof of Compromise
- All records are synthetic training data for `NORTHSTAR-IND-029` and do not reflect a live enterprise directory.
- None of these findings prove compromise or malicious intent on their own; each requires corroborating operational and audit context.
- Static snapshot fields do not cover live logon telemetry, effective resource ACLs, or external identity providers.
