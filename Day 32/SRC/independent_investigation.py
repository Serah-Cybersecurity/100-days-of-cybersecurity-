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
from src.day32.investigate import detect_coverage_gaps


def render_independent_report(
    summary: dict[str, Any],
    timeline: list[dict[str, Any]],
    correlations: list[dict[str, Any]],
) -> str:
    lines: list[str] = []
    lines.append("# Day 32 Lab B ? Independent Investigation Report (NS-WKS-104 / NS-WKS-109)")
    lines.append("")
    lines.append("## 1. Source Selection and Investigative Scope")
    lines.append("- **Dataset:** Synthetic Lab B fixture under `data/training/day32/independent/` (endpoint, DNS, network-flow, identity, and sensor-health records).")
    lines.append("- **Endpoints in Scope:** `NS-WKS-104` (`ASSET-104`, `192.0.2.104`) and `NS-WKS-109` (`ASSET-109`, `192.0.2.109`).")
    lines.append("- **Accounts in Scope:** `ops.eng1` (`USER-104`) and `qa.runner` (`USER-109`).")
    lines.append("- **Verdict Stance:** `NOT_DETERMINED` (defensible investigative triage only; does not determine maliciousness or compromise).")
    lines.append("")
    lines.append("## 2. Schema Validation, Quarantine, and Provenance")
    lines.append("- Valid normalised records: **" + str(summary.get("valid_record_count", 0)) + "**")
    lines.append("- Quarantined records: **" + str(summary.get("quarantined_record_count", 0)) + "** (captures malformed JSON and duplicate `event_id` within `endpoint_simulator`).")
    lines.append("- Original timestamps (`event_time_original`, `ingestion_time_original`) and source provenance (`source_file`, `line_number`) are preserved alongside UTC-normalised values.")
    lines.append("")
    lines.append("## 3. Time Handling and Chronological Timeline")
    lines.append("- Converts timezone-aware timestamps (including `+02:00` and `Z`) to UTC and sorts out-of-order inputs chronologically by `event_time_utc`.")
    lines.append("- Separates `event_time_utc` from `ingestion_time_utc` so delayed ingestion (`AUTH-104-001`, `PROC-104-011`, `FLOW-204-001`) is visible without distorting event order.")
    for row in timeline:
        cids = ", ".join(row["correlation_ids"]) if row["correlation_ids"] else "none"
        lines.append(
            "- `" + str(row["event_time_utc"]) + "` (ingested `" + str(row["ingestion_time_utc"]) + "`) | `"
            + str(row["event_id"]) + "` | `" + str(row["asset_id"]) + "` | `" + str(row["event_type"])
            + "` | correlations: `" + cids + "`"
        )
    lines.append("")
    lines.append("## 4. Entity Resolution and Ambiguities (PID Reuse & Shared IP)")
    lines.append("- **PID Reuse (`pid: 5400`):** Used by `build-runner.exe` (`PENT-104-PARENT` on `ASSET-104` at `08:05:00Z`) and later by `test-harness.exe` (`PENT-109-REUSED5400` on `ASSET-109` at `08:16:00Z`). Kept distinct via `process.entity_id`, `host.asset_id`, and timestamp.")
    lines.append("- **Shared Destination IP (`198.51.100.77:443`):** Appears in flows from both `192.0.2.104` (`FLOW-204-001`) and `192.0.2.109` (`FLOW-209-002`) and in two separate DNS answers (`repo.qa.example.test` and `metrics.qa.example.test`).")
    lines.append("- **Missing Flow Attribution:** Network flow records omit `host.asset_id` and `process`, so host attribution relies on IP/port/timing context rather than an explicit sensor host tag.")
    lines.append("")
    lines.append("## 5. Correlation Links and Eight-Question Defence")
    for c in correlations:
        lines.append(
            "- **" + str(c["correlation_id"]) + "** (`" + str(c["left_event_id"]) + "` -> `" + str(c["right_event_id"]) + "`): "
            + "`" + str(c["relationship"]) + "` (`" + str(c["match_type"]) + "`, confidence: `" + str(c["confidence"]) + "`)"
        )
    lines.append("")
    lines.append("## 6. Plausible Benign Explanation, Missing Evidence, and Next Steps")
    lines.append("- **Plausible Benign Explanation:** `ops.eng1` running `build-runner.exe` -> `artifact-uploader.exe` to `repo.qa.example.test` (`198.51.100.77:443`) and `qa.runner` running `test-harness.exe` to `198.51.100.77:443` can reflect routine build/QA/telemetry activity sharing a test/staging endpoint IP.")
    lines.append("- **Evidence Gaps:**")
    for g in summary.get("coverage_gaps", []):
        lines.append(f"  - {g}")
    lines.append("- **What Would Change the Conclusion:** Full command-line/code-signing/parent-chain audit logs, authoritative DNS/TLS server logs showing distinct virtual hosts or unexpected payloads, and verified host-to-IP DHCP/ARP mappings.")
    return "\n".join(lines) + "\n"


def run_independent_investigation(
    input_dir: Path,
    output_findings_dir: Path,
    time_window_seconds: float = 10.0,
) -> dict[str, Any]:
    input_paths = sorted(input_dir.glob("*.jsonl"))
    output_findings_dir.mkdir(parents=True, exist_ok=True)
    quarantine_path = output_findings_dir.parent / "raw" / "independent_quarantined.jsonl"
    quarantine_path.parent.mkdir(parents=True, exist_ok=True)

    loaded, load_bad = load_jsonl_files(input_paths)
    valid_items, val_bad = validate_loaded_records(loaded)
    quarantined = load_bad + val_bad

    normalised = normalise_records(valid_items)
    indexes = build_entity_indexes(normalised)
    correlations = correlate_records(normalised, time_window_seconds=time_window_seconds)
    timeline = reconstruct_timeline(normalised, correlations)
    gaps = detect_coverage_gaps(normalised)

    with quarantine_path.open("w", encoding="utf-8") as handle:
        for bad in quarantined:
            handle.write(json.dumps(bad) + "\n")

    corr_path = output_findings_dir / "independent_correlations.json"
    corr_path.write_text(json.dumps(correlations, indent=2), encoding="utf-8")

    csv_fields = [
        "sequence", "event_time_utc", "event_time_original", "ingestion_time_utc",
        "ingestion_time_original", "event_id", "source", "event_type",
        "asset_id", "hostname", "user_id", "process_entity_id", "pid",
        "dns_query", "destination_ip", "destination_port",
    ]
    csv_path = output_findings_dir / "independent_timeline.csv"
    with csv_path.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=csv_fields, extrasaction="ignore")
        writer.writeheader()
        for row in timeline:
            flat = dict(row)
            flat["correlation_ids"] = ";".join(row["correlation_ids"])
            writer.writerow(flat)

    summary = {
        "dataset_type": "synthetic_lab_b_independent",
        "valid_record_count": len(normalised),
        "quarantined_record_count": len(quarantined),
        "sources_present": sorted({r["source"] for r in normalised}),
        "correlation_count": len(correlations),
        "coverage_gaps": gaps,
        "entity_index_counts": {k: len(v) for k, v in indexes.items()},
        "maliciousness_verdict": "NOT_DETERMINED",
    }
    (output_findings_dir / "independent_summary.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")
    (output_findings_dir / "independent_report.md").write_text(
        render_independent_report(summary, timeline, correlations),
        encoding="utf-8",
    )
    return summary


def main() -> None:
    parser = argparse.ArgumentParser(description="Day 32 Lab B independent investigation runner.")
    parser.add_argument("--input-dir", type=Path, default=Path("data/training/day32/independent"))
    parser.add_argument("--findings-dir", type=Path, default=Path("reports/day32/findings"))
    parser.add_argument("--window-seconds", type=float, default=10.0)
    args = parser.parse_args()
    summary = run_independent_investigation(args.input_dir, args.findings_dir, time_window_seconds=args.window_seconds)
    print("Valid records:", summary["valid_record_count"])
    print("Quarantined records:", summary["quarantined_record_count"])
    print("Correlations:", summary["correlation_count"])
    print("Verdict:", summary["maliciousness_verdict"])


if __name__ == "__main__":
    main()
