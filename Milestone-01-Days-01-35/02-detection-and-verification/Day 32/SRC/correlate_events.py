from typing import Any


def correlate_records(records: list[dict[str, Any]], time_window_seconds: float = 10.0) -> list[dict[str, Any]]:
    correlations: list[dict[str, Any]] = []
    counter = 0

    def next_id() -> str:
        nonlocal counter
        counter += 1
        return f"CORR-032-{counter:03d}"

    by_proc_entity: dict[str, list[dict[str, Any]]] = {}
    for r in records:
        proc = r.get("process") or {}
        if isinstance(proc, dict) and proc.get("entity_id"):
            by_proc_entity.setdefault(proc["entity_id"], []).append(r)

    for child in records:
        proc = child.get("process") or {}
        if not isinstance(proc, dict):
            continue
        parent_eid = proc.get("parent_entity_id")
        child_eid = proc.get("entity_id")
        if parent_eid and parent_eid in by_proc_entity:
            for parent in by_proc_entity[parent_eid]:
                if parent["event_id"] == child["event_id"]:
                    continue
                dt_diff = abs((child["_event_time_dt"] - parent["_event_time_dt"]).total_seconds())
                correlations.append({
                    "correlation_id": next_id(),
                    "left_event_id": parent["event_id"],
                    "right_event_id": child["event_id"],
                    "relationship": "parent_process_entity_to_child_process",
                    "match_type": "exact_synthetic_entity_reference",
                    "matching_fields": ["process.entity_id == process.parent_entity_id"],
                    "child_process_entity_id": child_eid,
                    "time_window_seconds": time_window_seconds,
                    "time_difference_seconds": dt_diff,
                    "confidence": "supported_but_not_conclusive",
                    "limitations": ["relies on synthetic process entity linkage"],
                })

    ep_conns = [r for r in records if r.get("event_type") == "endpoint_network_connection" and isinstance(r.get("network"), dict)]
    net_flows = [r for r in records if r.get("event_type") == "network_flow" and isinstance(r.get("network"), dict)]
    t_keys = ("source_ip", "source_port", "destination_ip", "destination_port", "protocol")

    for ep in ep_conns:
        en = ep["network"]
        for fl in net_flows:
            fn = fl["network"]
            if all(en.get(k) is not None and en.get(k) == fn.get(k) for k in t_keys):
                dt_diff = abs((fl["_event_time_dt"] - ep["_event_time_dt"]).total_seconds())
                if dt_diff <= time_window_seconds:
                    correlations.append({
                        "correlation_id": next_id(),
                        "left_event_id": ep["event_id"],
                        "right_event_id": fl["event_id"],
                        "relationship": "endpoint_connection_matches_network_flow",
                        "match_type": "exact_tuple_and_bounded_time",
                        "matching_fields": list(t_keys),
                        "time_window_seconds": time_window_seconds,
                        "time_difference_seconds": dt_diff,
                        "confidence": "supported_but_not_conclusive",
                        "limitations": [
                            "network record does not identify the process",
                            "source host attribution is based on IP mapping",
                            "clock accuracy has not been independently verified",
                        ],
                    })

    dns_recs = [r for r in records if r.get("event_type") == "dns_answer" and isinstance(r.get("dns"), dict) and isinstance(r.get("network"), dict)]
    for dns_r in dns_recs:
        answers = dns_r["dns"].get("answers") or []
        dns_client = dns_r["network"].get("client_ip")
        for fl in net_flows:
            fn = fl["network"]
            flow_dst = fn.get("destination_ip")
            flow_src = fn.get("source_ip")
            if flow_dst and isinstance(answers, list) and flow_dst in answers:
                dt_diff = abs((fl["_event_time_dt"] - dns_r["_event_time_dt"]).total_seconds())
                if dt_diff <= time_window_seconds:
                    same_client = bool(dns_client and flow_src and dns_client == flow_src)
                    correlations.append({
                        "correlation_id": next_id(),
                        "left_event_id": dns_r["event_id"],
                        "right_event_id": fl["event_id"],
                        "relationship": "dns_answer_matches_network_flow_destination",
                        "match_type": "approximate_answer_and_bounded_time",
                        "matching_fields": ["dns.answers", "network.destination_ip"],
                        "same_client_ip": same_client,
                        "time_window_seconds": time_window_seconds,
                        "time_difference_seconds": dt_diff,
                        "confidence": "approximate_contextual_only",
                        "limitations": ["approximate link; shared IPs or DNS caching can mislead"],
                    })

    logons = [r for r in records if r.get("event_type") == "user_logon"]
    ep_events = [r for r in records if r.get("source") == "endpoint_simulator"]
    for logon in logons:
        l_asset = (logon.get("host") or {}).get("asset_id")
        l_user = (logon.get("user") or {}).get("id")
        if not l_asset or not l_user:
            continue
        for ep in ep_events:
            e_asset = (ep.get("host") or {}).get("asset_id")
            e_user = (ep.get("user") or {}).get("id")
            if l_asset == e_asset and l_user == e_user and logon["_event_time_dt"] <= ep["_event_time_dt"]:
                correlations.append({
                    "correlation_id": next_id(),
                    "left_event_id": logon["event_id"],
                    "right_event_id": ep["event_id"],
                    "relationship": "earlier_user_logon_context_for_endpoint_event",
                    "match_type": "contextual_asset_user_and_preceding_time",
                    "matching_fields": ["host.asset_id", "user.id"],
                    "confidence": "contextual_only",
                    "limitations": ["contextual session link only"],
                })

    heartbeats = [r for r in records if r.get("event_type") == "sensor_heartbeat" and isinstance(r.get("sensor"), dict)]
    for hb in heartbeats:
        sid = hb["sensor"].get("sensor_id")
        if not sid:
            continue
        for r in records:
            if r["event_id"] == hb["event_id"]:
                continue
            r_sid = (r.get("sensor") or {}).get("sensor_id") if isinstance(r.get("sensor"), dict) else None
            if not r_sid and isinstance(r.get("network"), dict):
                r_sid = r["network"].get("sensor_id")
            if r_sid == sid:
                correlations.append({
                    "correlation_id": next_id(),
                    "left_event_id": hb["event_id"],
                    "right_event_id": r["event_id"],
                    "relationship": "sensor_heartbeat_shares_sensor_id",
                    "match_type": "exact_synthetic_sensor_reference",
                    "matching_fields": ["sensor_id"],
                    "confidence": "supported_but_not_conclusive",
                    "limitations": ["single heartbeat does not prove uninterrupted collection"],
                })

    return correlations
