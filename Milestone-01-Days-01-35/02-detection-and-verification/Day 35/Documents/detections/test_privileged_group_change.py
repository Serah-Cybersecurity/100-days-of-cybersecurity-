PRIVILEGED_GROUPS = {"local-support-admins", "domain admins", "administrators"}


def evaluate_group_change(event: dict, seen_event_ids: set) -> dict:
    # 1. Malformed / type check
    if not isinstance(event, dict):
        return {"status": "error", "reason": "malformed_record"}

    ev_id = event.get("event_id")
    if not ev_id or not isinstance(ev_id, str):
        return {"status": "error", "reason": "malformed_or_missing_event_id"}

    # 2. Duplicate check
    if ev_id in seen_event_ids:
        return {"status": "ignored", "reason": "duplicate_event_id"}
    seen_event_ids.add(ev_id)

    # 3. Incomplete telemetry check
    if event.get("telemetry_status") == "degraded_visibility":
        return {"status": "review_gap", "reason": "incomplete_telemetry"}

    target_group = event.get("target_group")
    if not target_group or not isinstance(target_group, str):
        return {"status": "error", "reason": "malformed_or_missing_target_group"}

    group_norm = target_group.strip().lower()
    # Negative check: non-privileged group stays quiet
    if group_norm not in PRIVILEGED_GROUPS:
        return {"status": "benign", "reason": "non_privileged_group"}

    # Missing-field / boundary check on change reference
    chg_ref = event.get("change_ticket")
    chg_status = (event.get("change_status") or "").strip().lower()
    if not chg_ref or chg_status != "approved":
        return {
            "status": "alert",
            "reason": "privileged_group_add_without_approved_change",
            "change_status": chg_status or "missing",
        }

    return {"status": "benign", "reason": "approved_change"}


def main() -> None:
    seen = set()
    tests = [
        (
            "Positive",
            {
                "event_id": "EV-101",
                "target_group": "Local-Support-Admins",
                "change_ticket": "CHG-MR-2026-017",
                "change_status": "unverified_verbal_note",
            },
        ),
        (
            "Negative",
            {
                "event_id": "EV-102",
                "target_group": "Printers-Readers",
                "change_ticket": None,
                "change_status": None,
            },
        ),
        (
            "Boundary",
            {
                "event_id": "EV-103",
                "target_group": "local-support-admins",
                "change_ticket": "CHG-103",
                "change_status": "approved",
            },
        ),
        (
            "Missing-field",
            {
                "event_id": "EV-104",
                "target_group": "Administrators",
            },
        ),
        (
            "Malformed",
            {
                "event_id": "EV-105",
                "target_group": 99999,
            },
        ),
        (
            "Duplicate",
            {
                "event_id": "EV-101",
                "target_group": "Local-Support-Admins",
                "change_ticket": "CHG-MR-2026-017",
                "change_status": "unverified_verbal_note",
            },
        ),
        (
            "Incomplete telemetry",
            {
                "event_id": "EV-106",
                "target_group": "Domain Admins",
                "telemetry_status": "degraded_visibility",
            },
        ),
    ]

    for label, payload in tests:
        print(f"{label:20s} -> {evaluate_group_change(payload, seen)}")


if __name__ == "__main__":
    main()
