import argparse
import csv
import json
from pathlib import Path
from typing import Any
from src.day32.load_events import load_jsonl_files
from src.day32.validate_events import validate_loaded_records
from src.day32.normalise_events import normalise_records, build_entity_indexes
from src.day32.correlate_events import correlate_records
from src.day32.build_timeline import reconstruct_timeline


def detect_coverage_gaps(records: list[dict[str, Any]]) -> list[str]:
    gaps: list[str] = []
    present_sources = {r.get("source") for r in records if r.get("source")}
    present_types = {r.get("event_type") for r in records if r.get("event_type")}
    expected_sources = {
        "endpoint_simulator": "endpoint telemetry",
        "dns_sensor_simulator": "DNS telemetry",
        "network_sensor_simulator": "network flow telemetry",
        "identity_simulator": "identity telemetry",
        "sensor_health_simulator": "sensor health telemetry",
    }
    for src, label in expected_sources.items():
        if src not in present_sources:
            gaps.append(f"Missing {label} source ({src})")
    if "sensor_heartbeat" not in present_types:
        gaps.append("No sensor_heartbeat observation present; continuous sensor liveness is unverified")
    for r in records:
        net = r.get("network") or {}
        host = r.get("host") or {}
        if r.get("event_type") == "network_flow" and isinstance(net, dict) and net.get("sensor_id"):
            sid = net["sensor_id"]
            has_hb = any(
                h.get("event_type") == "sensor_heartbeat" and (h.get("sensor") or {}).get("sensor_id") == sid
                for h in records
            )
            if not has_hb:
                gaps.append("Network flow " + str(r.get("event_id")) + " references sensor " + str(sid) + " with no matching heartbeat")
        if isinstance(host, dict) and not host.get("asset_id") and r.get("event_type") == "network_flow":
            gaps.append("Network flow " + str(r.get("event_id")) + " lacks host.asset_id; host attribution relies on IP/timing context")
    return gaps


def render_markdown_report(summary: dict[str, Any], timeline: list[dict[str, Any]], correlations: list[dict[str, Any]]) -> str:
    lines: list[str] = []
    lines.append("# Day 32 - Investigation Report (Northstar Services / NS-WKS-032)")
    lines.append("")
    lines.append("## 1. Investigation Question")
    lines.append("Which records across the available synthetic endpoint, DNS, network-flow, identity, and sensor-health observations for NS-WKS-032 (ASSET-032) and account analyst.training can be linked, how strong are those links, and what remains unknown?")
    lines.append("")
    lines.append("## 2. Scope")
    lines.append("- **Organisation:** Northstar Services (educational/synthetic training dataset)")
    lines.append("- **Endpoint / Asset:** NS-WKS-032 (`ASSET-032`)")
    lines.append("- **Account:** `analyst.training` (`USER-032`)")
    lines.append("- **Verdict Stance:** `NOT_DETERMINED` - this educational support tool does not determine compromise or maliciousness.")
    lines.append("")
    lines.append("## 3. Evidence Sources")
    for src in summary.get("sources_present", []):
        lines.append(f"- `{src}`")
    lines.append("")
    lines.append("## 4. Data-Quality Notes")
    lines.append("- Valid normalised records: **" + str(summary.get("valid_record_count", 0)) + "**")
    lines.append("- Quarantined records: **" + str(summary.get("quarantined_record_count", 0)) + "**")
    lines.append("- Original timestamps (`event_time_original`, `ingestion_time_original`) are preserved alongside UTC-normalised fields (`event_time_utc`, `ingestion_time_utc`).")
    lines.append("")
    lines.append("## 5. Timeline")
    for row in timeline:
        cids = ", ".join(row["correlation_ids"]) if row["correlation_ids"] else "none"
        lines.append("- `" + str(row["event_time_utc"]) + "` | `" + str(row["event_id"]) + "` | `" + str(row["source"]) + "` | `" + str(row["event_type"]) + "` | correlations: `" + cids + "`")
    lines.append("")
    lines.append("## 6. Correlation Links and Justifications")
    if not correlations:
        lines.append("- No correlation links generated.")
    for c in correlations:
        lines.append(
            "- **" + str(c["correlation_id"]) + "** (`" + str(c["left_event_id"]) + "` -> `" + str(c["right_event_id"]) + "`): "
            + "`" + str(c["relationship"]) + "` (`" + str(c["match_type"]) + "`, confidence: `" + str(c["confidence"])
            + "`, matching fields: `" + str(c["matching_fields"]) + "`)"
        )
    lines.append("")
    lines.append("## 7. Competing Explanations")
    lines.append("- Activity may reflect legitimate training/administrative software (`training-app.exe` and `helper-component.exe`) connecting over TLS (`443`) to a resolved service endpoint (`service.example.test` -> `203.0.113.40`).")
    lines.append("- Alternatively, an unverified process or script could have initiated unexpected outbound activity; synthetic telemetry alone cannot distinguish benign testing from unauthorised behaviour.")
    lines.append("")
    lines.append("## 8. Evidence Gaps")
    for g in summary.get("coverage_gaps", []):
        lines.append(f"- {g}")
    lines.append("")
    lines.append("## 9. Findings")
    lines.append("- A chronological sequence from logon (`09:55:00Z`) through `training-app.exe` (`10:00:00Z`), `helper-component.exe` (`10:00:02Z`), DNS resolution (`10:00:04Z`), endpoint connection (`10:00:06Z`), network flow (`10:00:07Z`), and sensor heartbeat (`10:00:10Z`) is observed in the synthetic fixture.")
    lines.append("- **Maliciousness verdict:** `NOT_DETERMINED`.")
    lines.append("")
    lines.append("## 10. Confidence and Limitations")
    lines.append("- All records are synthetic training fixtures; process entity IDs, asset IDs, and RFC 5737 / RFC 6890 test/example IPs are non-production training values.")
    lines.append("- DNS-to-flow correlation is approximate because shared IPs, DNS caching, or multiple clients can create false or coincidental matches.")
    lines.append("")
    lines.append("## 11. Recommended Next Steps")
    lines.append("- If investigating a live host rather than a training fixture, collect full command-line/image-hash/parent-chain telemetry, verify DNS client attribution and flow logs, and review analyst/session context before drawing conclusions.")
    return "\n".join(lines) + "\n"


def run_investigation(input_paths: list[Path], output_dir: Path, time_window_seconds: float = 10.0) -> dict[str, Any]:
    (output_dir / "raw").mkdir(parents=True, exist_ok=True)
    (output_dir / "processed").mkdir(parents=True, exist_ok=True)
    (output_dir / "findings").mkdir(parents=True, exist_ok=True)

    loaded, load_bad = load_jsonl_files(input_paths)
    valid_items, val_bad = validate_loaded_records(loaded)
    quarantined = load_bad + val_bad

    normalised = normalise_records(valid_items)
    indexes = build_entity_indexes(normalised)
    correlations = correlate_records(normalised, time_window_seconds=time_window_seconds)
    timeline = reconstruct_timeline(normalised, correlations)
    gaps = detect_coverage_gaps(normalised)

    clean_records = [
        {k: v for k, v in r.items() if not k.startswith("_")}
        for r in sorted(normalised, key=lambda x: (x["_event_time_dt"], x["event_id"]))
    ]

    with (output_dir / "processed" / "normalised_events.jsonl").open("w", encoding="utf-8") as handle:
        for rec in clean_records:
            handle.write(json.dumps(rec) + "\n")

    with (output_dir / "raw" / "quarantined_records.jsonl").open("w", encoding="utf-8") as handle:
        for bad in quarantined:
            handle.write(json.dumps(bad) + "\n")

    with (output_dir / "processed" / "correlations.json").open("w", encoding="utf-8") as handle:
        json.dump(correlations, handle, indent=2)

    with (output_dir / "processed" / "timeline.json").open("w", encoding="utf-8") as handle:
        json.dump(timeline, handle, indent=2)

    csv_fields = [
        "sequence", "event_time_utc", "event_time_original", "ingestion_time_utc",
        "ingestion_time_original", "event_id", "source", "event_type",
        "asset_id", "hostname", "user_id", "process_entity_id", "pid",
        "dns_query", "destination_ip", "destination_port",
    ]
    with (output_dir / "findings" / "timeline.csv").open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=csv_fields, extrasaction="ignore")
        writer.writeheader()
        for row in timeline:
            flat = dict(row)
            flat["correlation_ids"] = ";".join(row["correlation_ids"])
            writer.writerow(flat)

    summary = {
        "dataset_type": "synthetic_training_data",
        "valid_record_count": len(clean_records),
        "quarantined_record_count": len(quarantined),
        "sources_present": sorted({r["source"] for r in clean_records}),
        "correlation_count": len(correlations),
        "coverage_gaps": gaps,
        "entity_index_counts": {k: len(v) for k, v in indexes.items()},
        "maliciousness_verdict": "NOT_DETERMINED",
    }
    with (output_dir / "findings" / "investigation_summary.json").open("w", encoding="utf-8") as handle:
        json.dump(summary, handle, indent=2)

    report_md = render_markdown_report(summary, timeline, correlations)
    report_path = output_dir / "findings" / "investigation-report.md"
    report_path.write_text(report_md, encoding="utf-8")

    return summary


def main() -> None:
    parser = argparse.ArgumentParser(description="Day 32 endpoint and network investigation toolkit.")
    parser.add_argument("--inputs", nargs="+", required=True, type=Path, help="Paths to input JSONL files")
    parser.add_argument("--output-dir", required=True, type=Path, help="Output directory (e.g. reports/day32)")
    parser.add_argument("--window-seconds", type=float, default=10.0, help="Correlation time window in seconds")
    args = parser.parse_args()
    summary = run_investigation(args.inputs, args.output_dir, time_window_seconds=args.window_seconds)
    print("Valid records:", summary["valid_record_count"])
    print("Quarantined records:", summary["quarantined_record_count"])
    print("Correlations:", summary["correlation_count"])
    print("Maliciousness verdict:", summary["maliciousness_verdict"])


if __name__ == "__main__":
    main()
