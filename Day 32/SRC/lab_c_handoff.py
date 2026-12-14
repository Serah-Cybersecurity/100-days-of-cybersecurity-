import argparse
import json
from datetime import datetime, timezone
from pathlib import Path
from typing import Any
from src.day32.load_events import load_jsonl_files
from src.day32.validate_events import validate_loaded_records, parse_utc_timestamp
from src.day32.normalise_events import normalise_records
from src.day32.correlate_events import correlate_records
from src.day32.build_timeline import reconstruct_timeline
from src.day32.investigate import detect_coverage_gaps


def validate_alert(alert: dict[str, Any]) -> dict[str, Any]:
    required = ["alert_id", "case_id", "source_system", "event_time", "ingestion_time", "host", "user"]
    missing = [k for k in required if not alert.get(k)]
    ev_utc = parse_utc_timestamp(alert["event_time"]).astimezone(timezone.utc).isoformat().replace("+00:00", "Z")
    ing_utc = parse_utc_timestamp(alert["ingestion_time"]).astimezone(timezone.utc).isoformat().replace("+00:00", "Z")
    return {
        "complete": len(missing) == 0,
        "missing_fields": missing,
        "alert_id": alert.get("alert_id"),
        "case_id": alert.get("case_id"),
        "source_system": alert.get("source_system"),
        "rule_name": alert.get("rule_name"),
        "event_time_original": alert.get("event_time"),
        "event_time_utc": ev_utc,
        "ingestion_time_original": alert.get("ingestion_time"),
        "ingestion_time_utc": ing_utc,
        "asset_id": (alert.get("host") or {}).get("asset_id"),
        "hostname": (alert.get("host") or {}).get("hostname"),
        "user_id": (alert.get("user") or {}).get("id"),
        "username": (alert.get("user") or {}).get("name"),
    }


def render_handoff(
    alert_info: dict[str, Any],
    normalised: list[dict[str, Any]],
    quarantined: list[dict[str, Any]],
    timeline: list[dict[str, Any]],
    correlations: list[dict[str, Any]],
    gaps: list[str],
    window_seconds: float,
) -> str:
    sources_present = sorted({r["source"] for r in normalised})
    has_ep = any(r["source"] == "endpoint_simulator" for r in normalised)
    has_net = any(r["source"] == "network_sensor_simulator" for r in normalised)
    has_dns = any(r["source"] == "dns_sensor_simulator" for r in normalised)
    has_id = any(r["source"] == "identity_simulator" for r in normalised)
    has_hb = any(r["event_type"] == "sensor_heartbeat" for r in normalised)

    lines: list[str] = []
    lines.append("# SOC Investigation Handoff")
    lines.append("")
    lines.append("## 1. Case information")
    lines.append("Case ID: `" + str(alert_info["case_id"]) + "`")
    lines.append("Alert ID: `" + str(alert_info["alert_id"]) + "` (`" + str(alert_info["rule_name"]) + "`)")
    lines.append("Analyst: Junior SOC Analyst (Triage Review & Escalation Handoff)")
    lines.append("Investigation time: `" + datetime.now(timezone.utc).isoformat().replace("+00:00", "Z") + "`")
    lines.append(
        "Scope: Host `" + str(alert_info["hostname"]) + "` (`" + str(alert_info["asset_id"]) + "`), "
        + "Account `" + str(alert_info["username"]) + "` (`" + str(alert_info["user_id"]) + "`), "
        + "Alert event `" + str(alert_info["event_time_utc"]) + "` (ingested `" + str(alert_info["ingestion_time_utc"]) + "`)"
    )
    lines.append("")
    lines.append("## 2. Investigative question")
    lines.append("")
    lines.append(
        "What sequence of identity, process, DNS, endpoint connection, and network-flow events occurred around `"
        + str(alert_info["event_time_utc"]) + "` on `" + str(alert_info["hostname"]) + "` (`"
        + str(alert_info["username"]) + "`), how defensible are the links, and does the evidence support a routine "
        + "scheduled finance sync or warrant senior-analyst escalation?"
    )
    lines.append("")
    lines.append("## 3. Evidence sources")
    lines.append("")
    lines.append("| Source | Available? | Coverage | Limitations |")
    lines.append("|---|---|---|---|")
    lines.append("| `identity_simulator` | " + ("Yes" if has_id else "No") + " | Interactive user logon (`AUTH-308-001`) | Session context only; does not prove individual child process launch |")
    lines.append("| `endpoint_simulator` | " + ("Yes" if has_ep else "No") + " | Process starts (`PROC-308-001`, `PROC-308-002`) and connection (`CONN-308-003`) | Duplicate `PROC-308-002` quarantined; synthetic entity IDs |")
    lines.append("| `dns_sensor_simulator` | " + ("Yes" if has_dns else "No") + " | A-record lookup (`DNS-308-001`, `+03:00` converted to `09:12:04Z`) | Shared/dynamic IP answers and DNS caching can affect precision |")
    lines.append("| `network_sensor_simulator` | " + ("Yes" if has_net else "No") + " | Outbound TCP/443 flow (`FLOW-308-001`) | Lacks `host.asset_id` and `process`; ingested ~12.4 min late |")
    lines.append("| `sensor_health_simulator` | " + ("Yes" if has_hb else "No") + " | Heartbeat for `NS-FLOW-CORE-02` (`HB-308-001`) | Point-in-time status; does not prove zero drops across entire window |")
    lines.append("")
    lines.append("## 4. Timeline")
    lines.append("")
    lines.append("| UTC time | Event ID | Source | Observation | Correlation |")
    lines.append("|---|---|---|---|---|")
    for row in timeline:
        obs = row["event_type"]
        if row.get("dns_query"):
            obs += " (" + str(row["dns_query"]) + ")"
        elif row.get("destination_ip"):
            obs += " (" + str(row["destination_ip"]) + ":" + str(row["destination_port"]) + ")"
        cids = ", ".join(row["correlation_ids"]) if row["correlation_ids"] else "none"
        lines.append(
            "| `" + str(row["event_time_utc"]) + "` | `" + str(row["event_id"]) + "` | `"
            + str(row["source"]) + "` | " + obs + " | `" + cids + "` |"
        )
    lines.append("")
    lines.append("## 5. Correlation findings")
    lines.append("")
    lines.append("| Linked records | Matching fields | Match type | Uncertainty |")
    lines.append("|---|---|---|---|")
    for c in correlations:
        fields_str = ", ".join(c.get("matching_fields") or [])
        dt_val = c.get("time_difference_seconds", "n/a")
        unc = "; ".join(c.get("limitations") or []) + f" (dt={dt_val}s, win={window_seconds}s)"
        lines.append(
            "| `" + str(c["left_event_id"]) + "` -> `" + str(c["right_event_id"]) + "` (" + str(c["relationship"])
            + ") | `" + fields_str + "` | `" + str(c["match_type"]) + "` | " + unc + " |"
        )
    lines.append("")
    lines.append("## 6. Competing explanations")
    lines.append("")
    lines.append("### Hypothesis A")
    lines.append("Routine scheduled/user-initiated finance sync: `fin.ops2` logged on (`09:00:00Z`), `finance-scheduler.exe` spawned `ledger-sync-helper.exe` (`09:12:02Z`), resolved `sync.fin.example.test` (`198.51.100.140`, `09:12:04Z`), and opened HTTPS/443 (`09:12:06Z` / flow `09:12:07Z`).")
    lines.append("Supporting evidence: Aligned timestamps (`09:12:00Z` to `09:12:07Z`), matching 5-tuple (`192.0.2.208:54812` -> `198.51.100.140:443`), matching DNS answer (`198.51.100.140`), and `fin.ops2` session context.")
    lines.append("Contradicting evidence: None directly contradicting the sequence in the synthetic records, though network flow arrived with a ~12-minute ingestion delay (`09:24:30Z`).")
    lines.append("Missing evidence: No code signature, binary hash, allowlist/change-ticket record, or TLS/payload inspection confirming `sync.fin.example.test` is an approved finance destination.")
    lines.append("")
    lines.append("### Hypothesis B")
    lines.append("Scripted/helper-driven unauthorised outbound connection or masqueraded/compromised helper tool using a finance-like naming pattern to reach `198.51.100.140:443`.")
    lines.append("Supporting evidence: Alert `ALT-20261205-0088` flagged an outbound TLS connection following scripted helper execution; `FLOW-308-001` lacks host/process fields and was delayed in ingestion.")
    lines.append("Contradicting evidence: DNS query (`sync.fin.example.test`) and process names align with a finance sync job under `fin.ops2`.")
    lines.append("Missing evidence: Full parent/grandparent command line, binary signer/hash provenance, proxy/TLS SNI logs, and verification of `fin.ops2` activity.")
    lines.append("")
    lines.append("## 7. Evidence gaps")
    lines.append("")
    for g in gaps:
        lines.append("- " + g)
    lines.append("- Quarantined records: " + str(len(quarantined)) + " (duplicate `PROC-308-002` detected and isolated).")
    lines.append("- No binary hash, code-signing status, proxy/TLS SNI log, or change/job schedule confirmation is present in the evidence package.")
    lines.append("")
    lines.append("## 8. Findings")
    lines.append("")
    lines.append("What is directly observed: `AUTH-308-001` (`09:00:00Z`), `PROC-308-001` (`09:12:00Z`), `PROC-308-002` (`09:12:02Z`, normalised from `+03:00` / `Z`), `DNS-308-001` (`09:12:04Z` from `12:12:04+03:00`), `CONN-308-003` (`09:12:06Z`), `FLOW-308-001` (`09:12:07Z`, ingested `09:24:30Z`), and `HB-308-001` (`09:12:10Z`) across `" + ", ".join(sources_present) + "`.")
    lines.append("What is inferred: `CONN-308-003` and `FLOW-308-001` likely represent the same TCP/443 flow based on matching 5-tuple and a 1.0s timestamp difference, and `DNS-308-001` aligns in time/IP with `198.51.100.140`.")
    lines.append("What remains unknown: Whether `ledger-sync-helper.exe` and `198.51.100.140` are authorised finance tooling or unauthorised/abusive activity (`NOT_DETERMINED` / pending senior review).")
    lines.append("")
    lines.append("## 9. Confidence and limitations")
    lines.append("")
    lines.append("Confidence in timeline ordering and exact 5-tuple/entity linkage is moderate for the synthetic fixture, but overall incident confidence is bounded because all data is synthetic training telemetry, `FLOW-308-001` lacks native `host.asset_id` and `process` attribution, ingestion delays exist, and binary/proxy context is absent.")
    lines.append("")
    lines.append("## 10. Recommended next steps")
    lines.append("")
    lines.append("- Continue investigation and pull process command-line/hash/signer telemetry, proxy or TLS SNI logs for `198.51.100.140:443`, and finance job/change records for `fin.ops2`.")
    lines.append("- Do not perform unauthorized host containment or account/network changes; follow SOC escalation procedures.")
    lines.append("")
    lines.append("## 11. Escalation / handoff")
    lines.append("")
    lines.append("Recommend **Escalate to a senior analyst (with continued triage)** for case `" + str(alert_info["case_id"]) + "` / alert `" + str(alert_info["alert_id"]) + "` because outbound TLS activity from a spawned helper lacks binary/destination verification and the network flow record arrived with delayed ingestion and no direct asset/process tag.")
    return "\n".join(lines) + "\n"


def main() -> None:
    parser = argparse.ArgumentParser(description="Day 32 Lab C SOC triage & handoff generator.")
    parser.add_argument("--input-dir", type=Path, default=Path("data/training/day32/lab_c"))
    parser.add_argument("--output-path", type=Path, default=Path("reports/day32/findings/lab_c_handoff.md"))
    parser.add_argument("--window-seconds", type=float, default=10.0)
    args = parser.parse_args()

    alert_raw = json.loads((args.input_dir / "alert_record.json").read_text(encoding="utf-8"))
    alert_info = validate_alert(alert_raw)

    jsonl_paths = sorted(p for p in args.input_dir.glob("*.jsonl"))
    loaded, load_bad = load_jsonl_files(jsonl_paths)
    valid_items, val_bad = validate_loaded_records(loaded)
    quarantined = load_bad + val_bad

    normalised = normalise_records(valid_items)
    correlations = correlate_records(normalised, time_window_seconds=args.window_seconds)
    timeline = reconstruct_timeline(normalised, correlations)
    gaps = detect_coverage_gaps(normalised)

    args.output_path.parent.mkdir(parents=True, exist_ok=True)
    md = render_handoff(alert_info, normalised, quarantined, timeline, correlations, gaps, args.window_seconds)
    args.output_path.write_text(md, encoding="utf-8")
    print("Alert valid:", alert_info["complete"], "| Valid events:", len(normalised), "| Quarantined:", len(quarantined), "| Correlations:", len(correlations))
    print("Wrote handoff:", args.output_path)


if __name__ == "__main__":
    main()
