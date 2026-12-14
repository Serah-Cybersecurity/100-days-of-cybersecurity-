import ipaddress
from datetime import datetime, timezone
from typing import Any

SUPPORTED_EVENT_TYPES = {
    "process_start",
    "endpoint_network_connection",
    "dns_answer",
    "network_flow",
    "user_logon",
    "sensor_heartbeat",
}


def parse_utc_timestamp(value: Any) -> datetime:
    if not isinstance(value, str) or not value.strip():
        raise ValueError("Timestamp must be a non-empty string")
    normalised = value.strip()
    if normalised.endswith("Z"):
        normalised = normalised[:-1] + "+00:00"
    try:
        parsed = datetime.fromisoformat(normalised)
    except ValueError as exc:
        raise ValueError("Invalid ISO-8601 timestamp") from exc
    if parsed.tzinfo is None or parsed.tzinfo.utcoffset(parsed) is None:
        raise ValueError("Timestamp must include a timezone offset")
    return parsed.astimezone(timezone.utc)


def _valid_port(val: Any) -> bool:
    if val is None:
        return True
    if isinstance(val, bool) or not isinstance(val, int):
        return False
    return 1 <= val <= 65535


def _valid_ip(val: Any) -> bool:
    if val is None:
        return True
    if not isinstance(val, str) or not val.strip():
        return False
    try:
        ipaddress.ip_address(val.strip())
        return True
    except ValueError:
        return False


def _check_opt_dict(rec: dict[str, Any], key: str, errors: list[str]) -> dict[str, Any] | None:
    if key not in rec or rec[key] is None:
        return None
    if not isinstance(rec[key], dict):
        errors.append(f"field_{key}_must_be_object_or_null")
        return None
    return rec[key]


def validate_loaded_records(loaded_items: list[dict[str, Any]]) -> tuple[list[dict[str, Any]], list[dict[str, Any]]]:
    valid: list[dict[str, Any]] = []
    quarantined: list[dict[str, Any]] = []
    seen_by_source: dict[tuple[str, str], tuple[str, int]] = {}

    for item in loaded_items:
        rec = item["raw_record"]
        source_file = item["source_file"]
        line_number = item["line_number"]
        errors: list[str] = []
        missing_correlations: list[str] = []

        event_id = rec.get("event_id")
        if not isinstance(event_id, str) or not event_id.strip():
            errors.append("missing_or_invalid_event_id")
        source = rec.get("source")
        if not isinstance(source, str) or not source.strip():
            errors.append("missing_or_invalid_source")
        event_type = rec.get("event_type")
        if not isinstance(event_type, str) or event_type not in SUPPORTED_EVENT_TYPES:
            errors.append(f"unsupported_event_type:{event_type}")

        event_time_utc: datetime | None = None
        try:
            event_time_utc = parse_utc_timestamp(rec.get("event_time"))
        except ValueError as exc:
            errors.append(f"invalid_event_time:{exc}")

        ingestion_time_utc: datetime | None = None
        if "ingestion_time" in rec and rec.get("ingestion_time") is not None:
            try:
                ingestion_time_utc = parse_utc_timestamp(rec.get("ingestion_time"))
            except ValueError as exc:
                errors.append(f"invalid_ingestion_time:{exc}")
        else:
            missing_correlations.append("ingestion_time")

        host_obj = _check_opt_dict(rec, "host", errors)
        user_obj = _check_opt_dict(rec, "user", errors)
        proc_obj = _check_opt_dict(rec, "process", errors)
        net_obj = _check_opt_dict(rec, "network", errors)
        sess_obj = _check_opt_dict(rec, "session", errors)
        dns_obj = _check_opt_dict(rec, "dns", errors)
        sensor_obj = _check_opt_dict(rec, "sensor", errors)

        if host_obj is not None:
            if not host_obj.get("asset_id"):
                missing_correlations.append("host.asset_id")
        else:
            missing_correlations.append("host")

        if user_obj is not None:
            if not user_obj.get("id"):
                missing_correlations.append("user.id")
        else:
            missing_correlations.append("user.id")

        if proc_obj is not None:
            if "pid" in proc_obj and proc_obj["pid"] is not None:
                if isinstance(proc_obj["pid"], bool) or not isinstance(proc_obj["pid"], int) or proc_obj["pid"] < 0:
                    errors.append("process.pid_must_be_non_negative_int")
            if not proc_obj.get("entity_id"):
                missing_correlations.append("process.entity_id")

        if net_obj is not None:
            for ip_key in ("source_ip", "destination_ip", "client_ip", "resolver_ip"):
                if ip_key in net_obj and not _valid_ip(net_obj.get(ip_key)):
                    errors.append(f"invalid_ip:network.{ip_key}")
            for port_key in ("source_port", "destination_port"):
                if port_key in net_obj and not _valid_port(net_obj.get(port_key)):
                    errors.append(f"invalid_port:network.{port_key}")

        if event_type in ("process_start", "endpoint_network_connection"):
            if proc_obj is None or not isinstance(proc_obj.get("entity_id"), str) or not proc_obj["entity_id"].strip():
                errors.append("missing_process_entity_id_for_endpoint_event")
        if event_type == "endpoint_network_connection":
            if net_obj is None or not net_obj.get("destination_ip") or not net_obj.get("destination_port"):
                errors.append("missing_connection_endpoint_fields")
        if event_type == "network_flow":
            if net_obj is None or not net_obj.get("source_ip") or not net_obj.get("destination_ip"):
                errors.append("missing_flow_endpoints")
        if event_type == "dns_answer":
            if dns_obj is None or not dns_obj.get("query"):
                errors.append("missing_dns_query")
        if event_type == "user_logon":
            if user_obj is None or not user_obj.get("id"):
                errors.append("missing_user_id_for_logon")
        if event_type == "sensor_heartbeat":
            if sensor_obj is None or not isinstance(sensor_obj.get("sensor_id"), str) or not sensor_obj["sensor_id"].strip():
                errors.append("missing_sensor_id_for_heartbeat")

        if isinstance(source, str) and source.strip() and isinstance(event_id, str) and event_id.strip():
            scope_key = (source.strip(), event_id.strip())
            if scope_key in seen_by_source:
                prev_file, prev_line = seen_by_source[scope_key]
                errors.append(f"duplicate_event_id_in_source:{event_id.strip()}(first_seen={prev_file}:{prev_line})")
            else:
                seen_by_source[scope_key] = (source_file, line_number)

        if errors:
            quarantined.append({
                "source_file": source_file,
                "line_number": line_number,
                "event_id": event_id,
                "source": source,
                "reasons": errors,
                "raw_line": item["raw_line"],
                "raw_record": rec,
            })
            continue

        assert event_time_utc is not None
        valid.append({
            "source_file": source_file,
            "line_number": line_number,
            "raw_line": item["raw_line"],
            "raw_record": rec,
            "event_time_utc": event_time_utc,
            "ingestion_time_utc": ingestion_time_utc,
            "missing_correlations": missing_correlations,
        })

    return valid, quarantined
