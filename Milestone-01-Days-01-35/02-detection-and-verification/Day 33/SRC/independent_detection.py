import copy
import json
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Any

TARGET_GROUP = "Tier1-Admins"
DEFAULT_WINDOW = timedelta(minutes=10)


def parse_aware_utc(ts_value: Any) -> datetime:
    if not isinstance(ts_value, str) or not ts_value.strip():
        raise ValueError("Timestamp must be a non-empty string")
    normalized = ts_value.strip()
    if normalized.endswith("Z"):
        normalized = normalized[:-1] + "+00:00"
    dt = datetime.fromisoformat(normalized)
    if dt.tzinfo is None or dt.tzinfo.utcoffset(dt) is None:
        raise ValueError(f"Naive or ambiguous timestamp rejected: {ts_value}")
    return dt.astimezone(timezone.utc)


def _get_nested(obj: dict[str, Any], path: list[str]) -> Any:
    cur: Any = obj
    for key in path:
        if not isinstance(cur, dict) or key not in cur:
            return None
        cur = cur[key]
    return cur


def prepare_independent_record(raw_event: dict[str, Any], seq_index: int = 0) -> dict[str, Any]:
    if not isinstance(raw_event, dict):
        raise ValueError("Event must be a JSON object")
    event_id = raw_event.get("event_id")
    event_type = raw_event.get("event_type")
    asset_id = _get_nested(raw_event, ["host", "asset_id"])
    user_id = _get_nested(raw_event, ["user", "id"])
    if not all(isinstance(v, str) and v.strip() for v in [event_id, event_type, asset_id, user_id]):
        raise ValueError("Missing required top-level or host/user identifier")

    event_dt_utc = parse_aware_utc(raw_event.get("event_time"))
    ingestion_dt_utc = None
    if raw_event.get("ingestion_time") is not None:
        ingestion_dt_utc = parse_aware_utc(raw_event.get("ingestion_time"))

    process_entity_id = _get_nested(raw_event, ["process", "entity_id"])
    group_name = _get_nested(raw_event, ["group", "name"])
    dest_ip = _get_nested(raw_event, ["network", "destination", "ip"])
    dest_port = _get_nested(raw_event, ["network", "destination", "port"])

    if event_type == "identity.sensitive_group_added":
        if not (isinstance(group_name, str) and group_name.strip()):
            raise ValueError("Identity event missing group.name")
    elif event_type == "process.started":
        if not (isinstance(process_entity_id, str) and process_entity_id.strip()):
            raise ValueError("Process event missing process.entity_id")
    elif event_type == "network.connection":
        if not (isinstance(process_entity_id, str) and process_entity_id.strip()):
            raise ValueError("Incomplete network record: missing process.entity_id (INCONCLUSIVE correlation)")
        if not (isinstance(dest_ip, str) and dest_ip.strip()) or not isinstance(dest_port, int) or isinstance(dest_port, bool) or not (1 <= dest_port <= 65535):
            raise ValueError("Network event missing valid destination ip/port")

    return {
        "source_event": copy.deepcopy(raw_event),
        "event_id": event_id.strip(),
        "event_type": event_type.strip(),
        "event_dt_utc": event_dt_utc,
        "ingestion_dt_utc": ingestion_dt_utc,
        "asset_id": asset_id.strip(),
        "user_id": user_id.strip(),
        "group_name": group_name.strip() if isinstance(group_name, str) else None,
        "process_entity_id": process_entity_id.strip() if isinstance(process_entity_id, str) else None,
        "process_pid": _get_nested(raw_event, ["process", "pid"]),
        "process_name": _get_nested(raw_event, ["process", "name"]),
        "dest_ip": dest_ip.strip() if isinstance(dest_ip, str) else None,
        "dest_port": dest_port if isinstance(dest_port, int) else None,
        "seq_index": seq_index,
    }


def load_independent_jsonl(jsonl_path: Path) -> tuple[list[dict[str, Any]], list[dict[str, Any]]]:
    valid: list[dict[str, Any]] = []
    quarantined: list[dict[str, Any]] = []
    seen_ids: set[str] = set()
    raw_lines = jsonl_path.read_text(encoding="utf-8").splitlines()
    for line_no, line in enumerate(raw_lines, start=1):
        if not line.strip():
            continue
        try:
            parsed = json.loads(line)
            rec = prepare_independent_record(parsed, line_no)
            if rec["event_id"] in seen_ids:
                quarantined.append({"line": line_no, "reason": f"Duplicate event_id: {rec['event_id']}", "raw": line})
                continue
            seen_ids.add(rec["event_id"])
            valid.append(rec)
        except Exception as exc:
            quarantined.append({"line": line_no, "reason": str(exc), "raw": line})
    return valid, quarantined


def evaluate_independent(records: list[dict[str, Any]], window: timedelta = DEFAULT_WINDOW) -> list[dict[str, Any]]:
    ordered = sorted(records, key=lambda r: (r["event_dt_utc"], r["event_id"], r["seq_index"]))
    ident_events = [
        r for r in ordered
        if r["event_type"] == "identity.sensitive_group_added" and r["group_name"] == TARGET_GROUP
    ]
    proc_events = [r for r in ordered if r["event_type"] == "process.started"]
    net_events = [r for r in ordered if r["event_type"] == "network.connection"]

    candidates: list[dict[str, Any]] = []
    cand_num = 1
    for ident in ident_events:
        for proc in proc_events:
            if proc["asset_id"] != ident["asset_id"] or proc["user_id"] != ident["user_id"]:
                continue
            dt_proc = proc["event_dt_utc"] - ident["event_dt_utc"]
            if dt_proc < timedelta(0) or dt_proc > window:
                continue
            for net in net_events:
                if net["asset_id"] != ident["asset_id"] or net["user_id"] != ident["user_id"]:
                    continue
                if net["process_entity_id"] != proc["process_entity_id"]:
                    continue
                if net["event_dt_utc"] < proc["event_dt_utc"]:
                    continue
                total_delta = net["event_dt_utc"] - ident["event_dt_utc"]
                if total_delta < timedelta(0) or total_delta > window:
                    continue
                elapsed_sec = total_delta.total_seconds()
                lag_sec = (
                    (net["ingestion_dt_utc"] - net["event_dt_utc"]).total_seconds()
                    if net["ingestion_dt_utc"] is not None
                    else None
                )
                candidates.append({
                    "candidate_id": f"CAND-B{cand_num:03d}",
                    "rule_id": "NS-D33-B01",
                    "conclusion": "NOT_DETERMINED",
                    "source_event_ids": [ident["event_id"], proc["event_id"], net["event_id"]],
                    "elapsed_seconds_from_identity": elapsed_sec,
                    "network_ingestion_lag_seconds": lag_sec,
                    "matched_keys": {
                        "host.asset_id": ident["asset_id"],
                        "user.id": ident["user_id"],
                        "group.name": ident["group_name"],
                        "process.entity_id": proc["process_entity_id"],
                        "network.destination.ip": net["dest_ip"],
                        "network.destination.port": net["dest_port"],
                    },
                    "match_explanation": (
                        f"Identity {ident['event_id']} added {ident['user_id']} to {ident['group_name']} on {ident['asset_id']}; "
                        f"process {proc['event_id']} ({proc['process_entity_id']}) started after identity and network {net['event_id']} "
                        f"connected to {net['dest_ip']}:{net['dest_port']} within {elapsed_sec:.0f}s (window: {int(window.total_seconds())}s)."
                    ),
                })
                cand_num += 1
    return candidates


def run_cli(input_path: Path, output_path: Path) -> None:
    valid, quarantined = load_independent_jsonl(input_path)
    candidates = evaluate_independent(valid)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    payload = {
        "rule_id": "NS-D33-B01",
        "input_file": str(input_path),
        "valid_record_count": len(valid),
        "quarantined_record_count": len(quarantined),
        "candidate_count": len(candidates),
        "candidates": candidates,
        "quarantined": quarantined,
    }
    output_path.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")
    print(f"Valid: {len(valid)} | Quarantined: {len(quarantined)} | Candidates: {len(candidates)}")
    print(f"Wrote results to {output_path}")


if __name__ == "__main__":
    run_cli(
        Path("data/training/day33/independent_events.jsonl"),
        Path("reports/day33/findings/independent_results.json"),
    )
