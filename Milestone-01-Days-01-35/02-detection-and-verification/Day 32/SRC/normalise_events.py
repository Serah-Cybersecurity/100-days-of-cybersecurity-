from collections import defaultdict
from datetime import timezone
from typing import Any


def format_iso_z(dt):
    return dt.astimezone(timezone.utc).isoformat().replace("+00:00", "Z")


def normalise_records(validated_items: list[dict[str, Any]]) -> list[dict[str, Any]]:
    normalised_list: list[dict[str, Any]] = []
    for item in validated_items:
        rec = item["raw_record"]
        ev_dt = item["event_time_utc"]
        ing_dt = item["ingestion_time_utc"]
        prov = dict(rec.get("provenance") or {})
        prov.setdefault("record_origin", "synthetic")
        prov.setdefault("original_event_id", rec["event_id"])
        prov["source_file"] = item["source_file"]
        prov["line_number"] = item["line_number"]

        normalised_list.append({
            "schema_version": rec.get("schema_version", "1.0"),
            "source": rec["source"],
            "event_id": rec["event_id"],
            "event_type": rec["event_type"],
            "event_time_original": rec.get("event_time"),
            "event_time_utc": format_iso_z(ev_dt),
            "ingestion_time_original": rec.get("ingestion_time"),
            "ingestion_time_utc": format_iso_z(ing_dt) if ing_dt is not None else None,
            "_event_time_dt": ev_dt,
            "_ingestion_time_dt": ing_dt,
            "host": rec.get("host"),
            "user": rec.get("user"),
            "process": rec.get("process"),
            "network": rec.get("network"),
            "session": rec.get("session"),
            "dns": rec.get("dns"),
            "sensor": rec.get("sensor"),
            "provenance": prov,
            "missing_correlations": list(item.get("missing_correlations") or []),
            "original_record": rec,
            "original_line": item["raw_line"],
        })
    return normalised_list


def build_entity_indexes(records: list[dict[str, Any]]) -> dict[str, dict[str, list[dict[str, Any]]]]:
    by_eid: dict[str, list[dict[str, Any]]] = defaultdict(list)
    by_asset: dict[str, list[dict[str, Any]]] = defaultdict(list)
    by_proc: dict[str, list[dict[str, Any]]] = defaultdict(list)
    by_user: dict[str, list[dict[str, Any]]] = defaultdict(list)
    by_sensor: dict[str, list[dict[str, Any]]] = defaultdict(list)

    for r in records:
        by_eid[r["event_id"]].append(r)
        host = r.get("host") or {}
        if isinstance(host, dict) and isinstance(host.get("asset_id"), str) and host["asset_id"].strip():
            by_asset[host["asset_id"].strip()].append(r)
        proc = r.get("process") or {}
        if isinstance(proc, dict) and isinstance(proc.get("entity_id"), str) and proc["entity_id"].strip():
            by_proc[proc["entity_id"].strip()].append(r)
        user = r.get("user") or {}
        if isinstance(user, dict) and isinstance(user.get("id"), str) and user["id"].strip():
            by_user[user["id"].strip()].append(r)
        sensor = r.get("sensor") or {}
        sid = sensor.get("sensor_id") if isinstance(sensor, dict) else None
        if not sid and isinstance(r.get("network"), dict):
            sid = r["network"].get("sensor_id")
        if isinstance(sid, str) and sid.strip():
            by_sensor[sid.strip()].append(r)

    return {
        "events_by_event_id": dict(by_eid),
        "events_by_asset_id": dict(by_asset),
        "events_by_process_entity_id": dict(by_proc),
        "events_by_user_id": dict(by_user),
        "events_by_sensor_id": dict(by_sensor),
    }
