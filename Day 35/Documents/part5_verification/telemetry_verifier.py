from datetime import datetime, timezone


COMMON_REQUIRED_FIELDS = ("event_id", "timestamp", "host", "event_type")


def parse_strict_utc(ts_value: str) -> str:
    if not isinstance(ts_value, str) or not ts_value.strip():
        raise ValueError("Invalid or empty timestamp")
    raw = ts_value.strip()
    if raw.endswith("Z"):
        raw = raw[:-1] + "+00:00"
    dt = datetime.fromisoformat(raw)
    if dt.tzinfo is None or dt.tzinfo.utcoffset(dt) is None:
        raise ValueError(f"Timezone-naive timestamp rejected: {ts_value}")
    return dt.astimezone(timezone.utc).isoformat().replace("+00:00", "Z")


def validate_and_normalize(record: dict) -> dict:
    if not isinstance(record, dict):
        raise ValueError("Record must be a dictionary")

    for field in COMMON_REQUIRED_FIELDS:
        if field not in record or record[field] in (None, ""):
            raise ValueError(f"Missing required field: {field}")

    event_type = record["event_type"]
    if event_type == "process":
        if "process_pid" not in record or record["process_pid"] is None:
            raise ValueError("Process event missing required process_pid")
    elif event_type == "network":
        for net_field in ("src_ip", "dst_ip", "dst_port"):
            if net_field not in record or record[net_field] in (None, ""):
                raise ValueError(f"Network event missing required {net_field}")
    else:
        raise ValueError(f"Unsupported event_type: {event_type}")

    # Preserve original raw fields and attach normalized UTC timestamp separately
    normalized = dict(record)
    normalized["raw_timestamp"] = record["timestamp"]
    normalized["timestamp_utc"] = parse_strict_utc(record["timestamp"])
    normalized["optional_tag"] = record.get("optional_tag")
    return normalized
