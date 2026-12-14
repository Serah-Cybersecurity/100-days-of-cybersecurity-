from typing import Any


def reconstruct_timeline(records: list[dict[str, Any]], correlations: list[dict[str, Any]]) -> list[dict[str, Any]]:
    corr_by_event: dict[str, list[str]] = {}
    for c in correlations:
        cid = c["correlation_id"]
        corr_by_event.setdefault(c["left_event_id"], []).append(cid)
        corr_by_event.setdefault(c["right_event_id"], []).append(cid)

    ordered = sorted(
        records,
        key=lambda r: (r["_event_time_dt"], r.get("_ingestion_time_dt") or r["_event_time_dt"], r["event_id"]),
    )

    timeline: list[dict[str, Any]] = []
    for idx, r in enumerate(ordered, start=1):
        eid = r["event_id"]
        host = r.get("host") or {}
        user = r.get("user") or {}
        proc = r.get("process") or {}
        net = r.get("network") or {}
        dns = r.get("dns") or {}
        timeline.append({
            "sequence": idx,
            "event_time_utc": r["event_time_utc"],
            "event_time_original": r["event_time_original"],
            "ingestion_time_utc": r["ingestion_time_utc"],
            "ingestion_time_original": r["ingestion_time_original"],
            "event_id": eid,
            "source": r["source"],
            "event_type": r["event_type"],
            "asset_id": host.get("asset_id") if isinstance(host, dict) else None,
            "hostname": host.get("hostname") if isinstance(host, dict) else None,
            "user_id": user.get("id") if isinstance(user, dict) else None,
            "process_entity_id": proc.get("entity_id") if isinstance(proc, dict) else None,
            "pid": proc.get("pid") if isinstance(proc, dict) else None,
            "dns_query": dns.get("query") if isinstance(dns, dict) else None,
            "destination_ip": net.get("destination_ip") if isinstance(net, dict) else None,
            "destination_port": net.get("destination_port") if isinstance(net, dict) else None,
            "correlation_ids": sorted(set(corr_by_event.get(eid, []))),
            "missing_correlations": r.get("missing_correlations", []),
            "provenance": r.get("provenance"),
        })
    return timeline
