import argparse
import csv
import json
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

REQUIRED_FIELDS = {
    "timestamp_utc", "host_id", "os", "source_type", "event_type",
    "event_id", "process_guid", "parent_process_guid", "process_name",
    "user", "destination_ip", "destination_port", "observation",
}

ALLOWED_EVENT_TYPES = {"process_creation", "network_connection", "file_observation", "sensor_health"}

STRING_OR_NONE_FIELDS = {
    "host_id", "os", "source_type", "event_type", "event_id",
    "process_guid", "parent_process_guid", "process_name",
    "user", "destination_ip", "observation",
}

NON_EMPTY_STRINGS = {"host_id", "os", "source_type", "event_type", "event_id", "observation"}

def parse_utc_timestamp(value: Any) -> tuple[bool, str | datetime]:
    if not isinstance(value, str):
        return False, "timestamp_not_string"
    if not value.strip():
        return False, "empty_or_whitespace_timestamp"
    raw = value.strip()
    if raw.endswith("Z"):
        raw = raw[:-1] + "+00:00"
    try:
        parsed = datetime.fromisoformat(raw)
    except ValueError:
        return False, "malformed_timestamp"
    if parsed.tzinfo is None or parsed.tzinfo.utcoffset(parsed) is None:
        return False, "timestamp_missing_timezone"
    return True, parsed.astimezone(timezone.utc)

def format_utc_z(dt: datetime) -> str:
    return dt.astimezone(timezone.utc).isoformat().replace("+00:00", "Z")

def validate_record(obj: Any, seen_event_ids: set[str]) -> tuple[bool, dict[str, Any] | str]:
    if not isinstance(obj, dict):
        return False, "record_is_not_json_object"
    missing = sorted(REQUIRED_FIELDS - set(obj.keys()))
    if missing:
        joined = ",".join(missing)
        return False, f"missing_required_fields:{joined}"
    for field in STRING_OR_NONE_FIELDS:
        val = obj.get(field)
        if val is not None and not isinstance(val, str):
            return False, f"invalid_type_for_{field}"
        if field in NON_EMPTY_STRINGS and (not isinstance(val, str) or not val.strip()):
            return False, f"empty_required_field_{field}"
    event_type = obj["event_type"]
    if event_type not in ALLOWED_EVENT_TYPES:
        return False, f"unsupported_event_type:{event_type}"
    port = obj.get("destination_port")
    if port is not None:
        if isinstance(port, bool) or not isinstance(port, int):
            return False, "non_integer_destination_port"
        if port < 1 or port > 65535:
            return False, "out_of_range_destination_port"
    ts_ok, ts_result = parse_utc_timestamp(obj.get("timestamp_utc"))
    if not ts_ok:
        return False, str(ts_result)
    assert isinstance(ts_result, datetime)
    event_id = obj["event_id"]
    if event_id in seen_event_ids:
        return False, f"duplicate_event_id:{event_id}"
    seen_event_ids.add(event_id)
    normalised = dict(obj)
    normalised["timestamp_utc"] = format_utc_z(ts_result)
    normalised["_parsed_time"] = ts_result
    return True, normalised

def load_and_validate_jsonl(input_path: Path) -> tuple[list[dict[str, Any]], list[dict[str, Any]]]:
    valid_records: list[dict[str, Any]] = []
    quarantined: list[dict[str, Any]] = []
    seen_event_ids: set[str] = set()
    with input_path.open("r", encoding="utf-8") as handle:
        for line_number, raw_line in enumerate(handle, start=1):
            line = raw_line.strip()
            if not line:
                continue
            try:
                parsed_json = json.loads(line)
            except json.JSONDecodeError as exc:
                quarantined.append({
                    "line_number": line_number,
                    "reason": f"malformed_json:{exc.msg}",
                    "raw_line": raw_line.rstrip("\r\n"),
                })
                continue
            is_valid, outcome = validate_record(parsed_json, seen_event_ids)
            if is_valid:
                assert isinstance(outcome, dict)
                valid_records.append(outcome)
            else:
                quarantined.append({
                    "line_number": line_number,
                    "reason": str(outcome),
                    "record": parsed_json,
                })
    valid_records.sort(key=lambda r: (r["_parsed_time"], r["event_id"]))
    return valid_records, quarantined

def write_timeline(records: list[dict[str, Any]], csv_path: Path) -> None:
    fields = [
        "timestamp_utc", "host_id", "os", "source_type", "event_type",
        "event_id", "process_guid", "parent_process_guid", "process_name",
        "user", "destination_ip", "destination_port", "observation",
    ]
    with csv_path.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=fields, extrasaction="ignore")
        writer.writeheader()
        for record in records:
            row = {field: record.get(field) for field in fields}
            parsed_dt = record.get("_parsed_time")
            if isinstance(parsed_dt, datetime):
                row["timestamp_utc"] = format_utc_z(parsed_dt)
            else:
                row["timestamp_utc"] = "" if row.get("timestamp_utc") is None else row["timestamp_utc"]
            for k, v in list(row.items()):
                if v is None:
                    row[k] = ""
            writer.writerow(row)

def build_process_links(records: list[dict[str, Any]]) -> list[dict[str, Any]]:
    by_guid = {
        r["process_guid"]: r
        for r in records if r["event_type"] == "process_creation" and r.get("process_guid")
    }
    links: list[dict[str, Any]] = []
    for rec in records:
        if rec["event_type"] == "process_creation":
            parent_guid = rec.get("parent_process_guid")
            parent_rec = by_guid.get(parent_guid) if parent_guid else None
            links.append({
                "event_id": rec["event_id"],
                "timestamp_utc": format_utc_z(rec["_parsed_time"]),
                "process_guid": rec.get("process_guid"),
                "process_name": rec.get("process_name"),
                "parent_process_guid": parent_guid,
                "parent_process_name": parent_rec.get("process_name") if parent_rec else None,
            })
    return links
def analyse_telemetry(input_path: Path, output_dir: Path) -> dict[str, Any]:
    output_dir.mkdir(parents=True, exist_ok=True)
    records, invalid = load_and_validate_jsonl(input_path)
    write_timeline(records, output_dir / "endpoint_timeline.csv")

    with (output_dir / "invalid_records.jsonl").open("w", encoding="utf-8") as handle:
        for item in invalid:
            handle.write(json.dumps(item) + "\n")

    event_counts = Counter(record["event_type"] for record in records)

    network_observations = [
        {
            "event_id": r["event_id"],
            "timestamp_utc": format_utc_z(r["_parsed_time"]),
            "process_guid": r.get("process_guid"),
            "process_name": r.get("process_name"),
            "user": r.get("user"),
            "destination_ip": r.get("destination_ip"),
            "destination_port": r.get("destination_port"),
        }
        for r in records
        if r["event_type"] == "network_connection"
    ]

    process_links = build_process_links(records)

    for r in records:
        r.pop("_parsed_time", None)

    earliest_ts = records[0]["timestamp_utc"] if records else None
    latest_ts = records[-1]["timestamp_utc"] if records else None

    summary = {
        "dataset_type": "synthetic_training_data",
        "valid_record_count": len(records),
        "invalid_record_count": len(invalid),
        "event_type_counts": dict(event_counts),
        "unique_hosts": sorted({record["host_id"] for record in records}),
        "time_window_utc": {"earliest": earliest_ts, "latest": latest_ts},
        "network_observation_count": event_counts["network_connection"],
        "process_observation_count": event_counts["process_creation"],
        "process_relationships": process_links,
        "network_observations": network_observations,
        "analyst_review_required": True,
        "maliciousness_verdict": "not_determined",
        "limitations": [
            "Synthetic training data only",
            "No real EDR platform was used",
            "No threat-intelligence verdict was supplied",
            "The dataset may not represent complete endpoint activity",
        ],
    }

    with (output_dir / "endpoint_summary.json").open("w", encoding="utf-8") as handle:
        json.dump(summary, handle, indent=2)

    return summary


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Validate, normalise, and summarise synthetic endpoint telemetry JSONL."
    )
    parser.add_argument("--input", required=True, type=Path, help="Path to input JSONL file")
    parser.add_argument("--output-dir", required=True, type=Path, help="Directory for output artifacts")
    args = parser.parse_args()

    summary = analyse_telemetry(args.input, args.output_dir)
    print("Valid records:", summary["valid_record_count"])
    print("Invalid records:", summary["invalid_record_count"])
    print("Maliciousness verdict: NOT DETERMINED")


if __name__ == "__main__":
    main()
