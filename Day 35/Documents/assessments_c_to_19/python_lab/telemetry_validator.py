from datetime import datetime, timezone


def parse_utc_timestamp(ts_value: object) -> str:
    if not isinstance(ts_value, str) or not ts_value.strip():
        raise ValueError("Timestamp must be a non-empty string")
    raw = ts_value.strip()
    iso_ready = raw[:-1] + "+00:00" if raw.endswith("Z") else raw
    parsed = datetime.fromisoformat(iso_ready)
    if parsed.tzinfo is None or parsed.tzinfo.utcoffset(parsed) is None:
        raise ValueError(f"Timezone-naive timestamp rejected: {ts_value}")
    return parsed.astimezone(timezone.utc).isoformat().replace("+00:00", "Z")


def normalize_record(record: object) -> dict:
    if not isinstance(record, dict):
        raise ValueError("Record must be a dictionary")

    for req_key in ("timestamp", "host", "event_type"):
        if req_key not in record or record[req_key] is None or str(record[req_key]).strip() == "":
            raise ValueError(f"Missing required field: {req_key}")

    event_type = str(record["event_type"]).strip().lower()
    utc_ts = parse_utc_timestamp(record["timestamp"])

    if event_type == "process":
        for p_key in ("process_name", "process_pid"):
            if p_key not in record or record[p_key] is None or str(record[p_key]).strip() == "":
                raise ValueError(f"Missing process field: {p_key}")
    elif event_type == "network":
        for n_key in ("src_ip", "dst_ip", "dst_port"):
            if n_key not in record or record[n_key] is None or str(record[n_key]).strip() == "":
                raise ValueError(f"Missing network field: {n_key}")
    else:
        raise ValueError(f"Unsupported event_type: {event_type}")

    out = {
        "raw_event": dict(record),
        "raw_timestamp": record["timestamp"],
        "timestamp_utc": utc_ts,
        "host": str(record["host"]).strip(),
        "event_type": event_type,
        "optional_note": record.get("note"),
    }
    if event_type == "process":
        out["process_name"] = str(record["process_name"]).strip()
        out["process_pid"] = record["process_pid"]
    else:
        out["src_ip"] = str(record["src_ip"]).strip()
        out["dst_ip"] = str(record["dst_ip"]).strip()
        out["dst_port"] = record["dst_port"]
    return out


def evaluate_group_change(event: dict, approved_changes: dict, seen_event_ids: set) -> dict:
    event_id = event.get("event_id")
    if not event_id:
        return {"status": "quarantine", "reason": "missing_event_id"}
    if event_id in seen_event_ids:
        return {"status": "duplicate_ignored", "reason": "already_processed"}
    seen_event_ids.add(event_id)

    try:
        event_utc = parse_utc_timestamp(event.get("timestamp"))
    except ValueError as exc:
        return {"status": "quarantine", "reason": f"invalid_timestamp: {exc}"}

    target_user = event.get("target_user")
    target_group = event.get("target_group")
    if not target_user or not target_group:
        return {"status": "review_missing_account", "reason": "missing_target_user_or_group"}

    privileged_groups = {"Domain Admins", "Administrators", "Enterprise Admins"}
    if target_group not in privileged_groups:
        return {"status": "benign_non_privileged", "reason": "group_outside_privileged_scope"}

    change_id = event.get("change_id")
    if not change_id or change_id not in approved_changes:
        return {"status": "flag_for_review", "reason": "missing_or_unmatched_change_approval"}

    ticket = approved_changes[change_id]
    if ticket.get("status") != "approved":
        return {"status": "flag_for_review", "reason": f"change_status_{ticket.get('status')}"}

    if ticket.get("target_group") != target_group or ticket.get("target_user") != target_user:
        return {"status": "flag_for_review", "reason": "change_target_mismatch"}

    if not (ticket["window_start_utc"] <= event_utc <= ticket["window_end_utc"]):
        return {"status": "flag_for_review", "reason": "outside_approved_time_window"}

    return {"status": "approved_change", "reason": "matched_approved_window"}
