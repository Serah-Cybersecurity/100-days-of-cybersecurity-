import argparse
import ipaddress
import json
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Any

WINDOW = timedelta(minutes=10)
TARGET_GROUP = "Privileged-Operators"
SUPPORTED_TYPES = {
    "identity.privileged_group_added",
    "process.started",
    "network.connection",
}


def get_field(record: Any, *path: str) -> Any:
    value = record
    for part in path:
        if not isinstance(value, dict) or part not in value:
            return None
        value = value[part]
    return value


def parse_utc(value: Any) -> datetime:
    if not isinstance(value, str) or not value.strip():
        raise ValueError("Timestamp must be a non-empty string")
    parsed = datetime.fromisoformat(value.strip().replace("Z", "+00:00"))
    if parsed.tzinfo is None or parsed.tzinfo.utcoffset(parsed) is None:
        raise ValueError("Timestamp must include timezone offset or 'Z'")
    return parsed.astimezone(timezone.utc)


def prepare_record(record: Any, line_number: int) -> dict[str, Any]:
    if not isinstance(record, dict):
        raise ValueError("Record must be a JSON object")

    event_id = record.get("event_id")
    source = record.get("source")
    event_type = record.get("event_type")
    event_time_raw = record.get("event_time")
    ingestion_time_raw = record.get("ingestion_time")
    asset_id = get_field(record, "host", "asset_id")
    user_id = get_field(record, "user", "id")

    if not event_id or not isinstance(event_id, str):
        raise ValueError("Missing or invalid event_id")
    if not source or not isinstance(source, str):
        raise ValueError("Missing or invalid source")
    if event_type not in SUPPORTED_TYPES:
        raise ValueError(f"Unsupported event_type: {event_type}")
    if not asset_id or not isinstance(asset_id, str):
        raise ValueError("Missing or invalid host.asset_id")
    if not user_id or not isinstance(user_id, str):
        raise ValueError("Missing or invalid user.id")

    event_time_utc = parse_utc(event_time_raw)
    ingestion_time_utc = (
        parse_utc(ingestion_time_raw) if ingestion_time_raw is not None else None
    )

    normalized: dict[str, Any] = {
        "line_number": line_number,
        "event_id": event_id,
        "source": source,
        "event_type": event_type,
        "event_time_raw": event_time_raw,
        "event_time_utc": event_time_utc,
        "ingestion_time_raw": ingestion_time_raw,
        "ingestion_time_utc": ingestion_time_utc,
        "host_asset_id": asset_id,
        "host_name": get_field(record, "host", "name"),
        "user_id": user_id,
        "group_name": None,
        "process_entity_id": None,
        "process_pid": get_field(record, "process", "pid"),
        "process_name": get_field(record, "process", "name"),
        "dest_ip": None,
        "dest_port": None,
        "raw_record": record,
    }

    if event_type == "identity.privileged_group_added":
        group_name = get_field(record, "group", "name")
        if not group_name or not isinstance(group_name, str):
            raise ValueError("Missing group.name for identity event")
        normalized["group_name"] = group_name

    elif event_type == "process.started":
        proc_entity_id = get_field(record, "process", "entity_id")
        proc_name = get_field(record, "process", "name")
        if not proc_entity_id or not isinstance(proc_entity_id, str):
            raise ValueError("Missing process.entity_id for process event")
        if not proc_name or not isinstance(proc_name, str):
            raise ValueError("Missing process.name for process event")
        normalized["process_entity_id"] = proc_entity_id
        normalized["process_name"] = proc_name

    elif event_type == "network.connection":
        proc_entity_id = get_field(record, "process", "entity_id")
        dest_ip = get_field(record, "network", "destination", "ip")
        dest_port = get_field(record, "network", "destination", "port")
        if not proc_entity_id or not isinstance(proc_entity_id, str):
            raise ValueError("Missing process.entity_id for network event")
        if not dest_ip or not isinstance(dest_ip, str):
            raise ValueError("Missing network.destination.ip for network event")
        try:
            ipaddress.ip_address(dest_ip)
        except ValueError as exc:
            raise ValueError(f"Invalid destination IP: {dest_ip}") from exc
        if (
            isinstance(dest_port, bool)
            or not isinstance(dest_port, int)
            or not (1 <= dest_port <= 65535)
        ):
            raise ValueError(f"Invalid destination port: {dest_port}")
        normalized["process_entity_id"] = proc_entity_id
        normalized["dest_ip"] = dest_ip
        normalized["dest_port"] = dest_port

    return normalized


def load_jsonl(path: str | Path) -> tuple[list[dict[str, Any]], list[dict[str, Any]]]:
    valid_records: list[dict[str, Any]] = []
    invalid_records: list[dict[str, Any]] = []
    seen_ids: set[str] = set()

    with Path(path).open("r", encoding="utf-8") as handle:
        for line_number, raw_line in enumerate(handle, start=1):
            stripped = raw_line.strip()
            if not stripped:
                continue
            try:
                parsed_json = json.loads(stripped)
                prepared = prepare_record(parsed_json, line_number)
                if prepared["event_id"] in seen_ids:
                    raise ValueError(f"Duplicate event_id: {prepared['event_id']}")
                seen_ids.add(prepared["event_id"])
                valid_records.append(prepared)
            except Exception as exc:
                invalid_records.append(
                    {
                        "line_number": line_number,
                        "error": str(exc),
                        "raw_line": stripped,
                    }
                )

    return valid_records, invalid_records


def evaluate_detection(
    records: list[dict[str, Any]], window: timedelta = WINDOW
) -> list[dict[str, Any]]:
    ordered = sorted(
        records, key=lambda r: (r["event_time_utc"], r["line_number"])
    )
    identity_events = [
        r
        for r in ordered
        if r["event_type"] == "identity.privileged_group_added"
        and r["group_name"] == TARGET_GROUP
    ]
    process_events = [
        r for r in ordered if r["event_type"] == "process.started"
    ]
    network_events = [
        r for r in ordered if r["event_type"] == "network.connection"
    ]

    candidates: list[dict[str, Any]] = []
    for idx, ident in enumerate(identity_events, start=1):
        matching_procs = [
            proc
            for proc in process_events
            if proc["host_asset_id"] == ident["host_asset_id"]
            and proc["user_id"] == ident["user_id"]
            and proc["event_time_utc"] >= ident["event_time_utc"]
            and (proc["event_time_utc"] - ident["event_time_utc"]) <= window
        ]
        for proc in matching_procs:
            matching_nets = [
                net
                for net in network_events
                if net["host_asset_id"] == ident["host_asset_id"]
                and net["user_id"] == ident["user_id"]
                and net["process_entity_id"] == proc["process_entity_id"]
                and net["event_time_utc"] >= proc["event_time_utc"]
                and (net["event_time_utc"] - ident["event_time_utc"]) <= window
            ]
            for net in matching_nets:
                elapsed_seconds = (
                    net["event_time_utc"] - ident["event_time_utc"]
                ).total_seconds()
                candidates.append(
                    {
                        "candidate_id": f"CAND-{idx:03d}",
                        "rule_id": "NS-D33-001",
                        "rule_name": "Privileged Change Followed by Endpoint Activity",
                        "severity_label": "MEDIUM_REVIEW_TRAINING",
                        "conclusion": "NOT_DETERMINED",
                        "matched_fields": {
                            "host.asset_id": ident["host_asset_id"],
                            "user.id": ident["user_id"],
                            "group.name": ident["group_name"],
                            "process.entity_id": proc["process_entity_id"],
                            "network.destination.ip": net["dest_ip"],
                            "network.destination.port": net["dest_port"],
                        },
                        "elapsed_seconds_from_identity": elapsed_seconds,
                        "source_event_ids": [
                            ident["event_id"],
                            proc["event_id"],
                            net["event_id"],
                        ],
                    }
                )

    return candidates


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Evaluate synthetic Day 33 detection events."
    )
    parser.add_argument("input_jsonl", help="Path to input JSONL event file")
    parser.add_argument(
        "--output-json",
        default="reports/day33/findings/detection_results.json",
        help="Path to write candidate results JSON",
    )
    parser.add_argument(
        "--invalid-jsonl",
        default="reports/day33/findings/invalid_records.jsonl",
        help="Path to write quarantined invalid records JSONL",
    )
    args = parser.parse_args()

    valid_records, invalid_records = load_jsonl(args.input_jsonl)
    candidates = evaluate_detection(valid_records)

    out_path = Path(args.output_json)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(
        json.dumps(
            {
                "rule_id": "NS-D33-001",
                "valid_record_count": len(valid_records),
                "invalid_record_count": len(invalid_records),
                "candidate_count": len(candidates),
                "candidates": candidates,
            },
            indent=2,
        )
        + "\n",
        encoding="utf-8",
    )

    inv_path = Path(args.invalid_jsonl)
    inv_path.parent.mkdir(parents=True, exist_ok=True)
    with inv_path.open("w", encoding="utf-8") as handle:
        for item in invalid_records:
            handle.write(json.dumps(item) + "\n")

    print(f"Valid records: {len(valid_records)}")
    print(f"Invalid records: {len(invalid_records)}")
    print(f"Review candidates: {len(candidates)}")


if __name__ == "__main__":
    main()
