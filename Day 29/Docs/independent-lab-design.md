# Day 29 — Lab B Independent Design (Northstar Services)

## 1. Purpose and Scope
This document records the independent design decisions for Lab B (`NORTHSTAR-IND-029`) using a completely fictional directory snapshot (`data/training/day29/independent_identity_case.json`) under the domain `northstar-services.example`. It models identity records across `Finance`, `IT`, and `Human Resources` (`HR`), a reporting application service account (`svc.reporting.app`), and four access groups (`GRP-PRIV-ADMIN`, `GRP-FIN-AUDIT`, `GRP-RPT-SVC`, and `GRP-IT-OPS`).

All names, identifiers, SIDs, and group assignments are synthetic training data. No live directory queries, credential handling, or account/group modifications are performed.

## 2. Dataset Design Decisions
- **User coverage (8 accounts):** Includes active human users in `Finance` (`U101`, `U104`), `IT` (`U102`), and `HR` (`U105`); a disabled `IT` user (`U103`); a reporting service account (`U106`); a disabled/legacy `Finance` account (`U107`) sharing UPN `d.okonkwo@northstar-services.example` with `U101`; and a disabled `HR` user (`U108`).
- **Group coverage (4 groups):** Includes one privileged group (`GRP-PRIV-ADMIN`) and three non-privileged groups (`GRP-FIN-AUDIT`, `GRP-RPT-SVC`, and `GRP-IT-OPS`) representing distinct access purposes.
- **Planted test cases:**
  - Disabled user in a privileged group: `U103` (`c.benitez`, `enabled: false`) in `GRP-PRIV-ADMIN` (`privileged: true`).
  - Duplicate UPN: `d.okonkwo@northstar-services.example` assigned to both `U101` and `U107`.
  - Unresolvable member reference: `U999` listed in `GRP-FIN-AUDIT` members without a matching entry in `users`.
  - Contextual review membership: `U105` (`HR` department) appearing in `GRP-IT-OPS` (`IT-Operations-Support`), where cross-department access may be legitimate (e.g., temporary project or HRIS integration support) or over-provisioned depending on ticket context.

## 3. Data-Quality vs. Access-Governance Classification
- **Data-quality findings (`DUPLICATE_UPN`, `UNKNOWN_MEMBER_REFERENCE`):** Point to directory integrity, attribute uniqueness, or synchronization/export consistency issues. They require checking authoritative identity records, provisioning/sync logs, and export scripts.
- **Access-governance findings (`DISABLED_USER_IN_PRIVILEGED_GROUP`, plus contextual group membership review):** Point to account lifecycle/offboarding hygiene, privilege boundaries, or least-privilege review (aligned with NIST SP 800-53 AC-2 and AC-6 concepts). They require checking HR offboarding/role-change tickets, approval records, and actual permission scope.

## 4. Assumptions and Limitations
- **Synthetic only:** Represents a fictional snapshot (`NORTHSTAR-IND-029`), not a real enterprise or live Active Directory environment.
- **Non-proof of compromise:** A duplicate UPN, orphaned member ID, or disabled account in a privileged group is a review indicator, not proof of intrusion or malicious intent.
- **Incomplete security picture:** Static group/user attributes do not show Kerberos/NTLM authentication logs, nested group expansion outside the snapshot, RBAC/ACL enforcement, or live directory state.
