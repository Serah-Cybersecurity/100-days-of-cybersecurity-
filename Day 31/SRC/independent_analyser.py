import argparse
import csv
import json
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

CASE_ID = "NS-EDR-032"
ORG_NAME = "Northstar Services"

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

REVIEW_PROCESS_NAMES = {
    "powershell.exe", "cmd.exe", "wscript.exe", "cscript.exe",
    "mshta.exe", "curl.exe", "wget.exe", "bash", "sh", "python", "python3",
}

def parse_utc_timestamp(value: Any) -> tuple[bool, str | datetime]:
    if not isinstance(value, str) or not value.strip():
        return False, "invalid_or_missing_timestamp_string"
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

def evaluate_human_review(record: dict[str, Any]) -> list[str]:
    reasons: list[str] = []
    etype = record["event_type"]
    proc = (record.get("process_name") or "").lower()
    if etype == "network_connection":
        reasons.append(f"outbound_network_connection:{record.get('destination_ip')}:{record.get('destination_port')}")
    if etype == "file_observation":
        reasons.append("file_observation_without_integrity_or_av_verdict")
    if etype == "process_creation" and proc in REVIEW_PROCESS_NAMES:
        reasons.append(f"elevated_review_process_category:{proc}")
    if etype == "process_creation" and record.get("parent_process_guid"):
        reasons.append(f"child_process_lineage:{record.get('parent_process_guid')}")
    return reasons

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
    normalised["timestamp_utc"] = ts_result.strftime("%Y-%m-%dT%H:%M:%SZ")
    reasons = evaluate_human_review(normalised)
    normalised["needs_human_review"] = len(reasons) > 0
    normalised["human_review_reasons"] = "; ".join(reasons)
    normalised["_sort_dt"] = ts_result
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
    valid_records.sort(key=lambda r: (r["_sort_dt"], r["event_id"]))
    for rec in valid_records:
        rec.pop("_sort_dt", None)
    return valid_records, quarantined

def write_timeline(records: list[dict[str, Any]], csv_path: Path) -> None:
    fieldnames = [
        "timestamp_utc", "host_id", "os", "source_type", "event_type",
        "event_id", "process_guid", "parent_process_guid", "process_name",
        "user", "destination_ip", "destination_port",
        "needs_human_review", "human_review_reasons", "observation",
    ]
    with csv_path.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=fieldnames, extrasaction="ignore")
        writer.writeheader()
        for rec in records:
            writer.writerow({k: ("" if rec.get(k) is None else rec.get(k)) for k in fieldnames})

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
                "host_id": rec["host_id"],
                "event_id": rec["event_id"],
                "timestamp_utc": rec["timestamp_utc"],
                "process_guid": rec.get("process_guid"),
                "process_name": rec.get("process_name"),
                "parent_process_guid": parent_guid,
                "parent_process_name": parent_rec.get("process_name") if parent_rec else None,
            })
    return links

def build_endpoint_profiles(records: list[dict[str, Any]]) -> list[dict[str, Any]]:
    hosts = sorted({r["host_id"] for r in records})
    profiles: list[dict[str, Any]] = []
    for h in hosts:
        h_recs = [r for r in records if r["host_id"] == h]
        oses = sorted({r["os"] for r in h_recs})
        users = sorted({r["user"] for r in h_recs if r.get("user")})
        flagged = sum(1 for r in h_recs if r.get("needs_human_review"))
        profiles.append({
            "host_id": h,
            "os_observed": oses,
            "users_observed": users,
            "valid_event_count": len(h_recs),
            "human_review_event_count": flagged,
        })
    return profiles

def render_investigation_report(summary: dict[str, Any], valid_records: list[dict[str, Any]], quarantined: list[dict[str, Any]]) -> str:
    lines_out: list[str] = [
        f"# Investigation Report: {CASE_ID}",
        "",
        "## 1. Case Reference",
        f"- **Case ID:** {CASE_ID} (Simulated training exercise for {ORG_NAME})",
        f"- **Dataset Type:** {summary['dataset_type']} (Not production telemetry)",
        f"- **Maliciousness Verdict:** {summary['maliciousness_verdict']}",
        "",
        "## 2. Investigation Scope",
        "Validate, normalize to UTC, sort chronologically, quarantine invalid/duplicate entries, reconstruct process lineage, summarize network observations, and flag records needing human review across synthetic endpoint telemetry."
        "",
        "## 3. Dataset Provenance",
        f"- **Source Path:** {summary['source_input']}",
        f"- **Valid Records Processed:** {summary['valid_record_count']}",
        f"- **Quarantined Records:** {summary['invalid_record_count']}",
        "",
        "## 4. Endpoint Identifiers",
    ]
    for ep in summary["endpoint_profiles"]:
        lines_out.append(f"- **{ep['host_id']}** (OS: {','.join(ep['os_observed'])}; Users: {','.join(ep['users_observed']) or 'none'}; Events: {ep['valid_event_count']}; Flagged for review: {ep['human_review_event_count']}")
    lines_out.extend([
        "",
        "## 5. Collection and Event-Time Information",
        f"- **Earliest Event (UTC):** {summary['time_window_utc']['earliest']}",
        f"- **Latest Event (UTC):** {summary['time_window_utc']['latest']}",
        "- Non-UTC offsets (such as +03:00) are converted to UTC before chronological sorting."
        "",
        "## 6. Observations",
        f"- **Event Type Counts:** {json.dumps(summary['event_type_counts'], sort_keys=True)}",
        f"- **Records Flagged for Human Review:** {summary['human_review_count']}",
        "",
        "## 7. Process Relationships",
    ])
    for link in summary["process_relationships"]:
        lines_out.append(f"- `{link['timestamp_utc']}` [{link['host_id']}] `{link['process_name']}` (`{link['process_guid']}`) <- parent `{link['parent_process_name']}` (`{link['parent_process_guid']}`)")
    lines_out.extend([
        "",
        "## 8. Network Observations",
    ])
    for net in summary["network_observations"]:
        lines_out.append(f"- `{net['timestamp_utc']}` [{net['host_id']}] `{net['process_name']}` (user `{net['user']}`) -> `{net['destination_ip']}:{net['destination_port']}`")
    lines_out.extend([
        "",
        "## 9. Evidence Gaps",
        "- Command-line arguments, binary hashes, TLS/JA4 metadata, file hashes/contents, and external threat intelligence context are absent from this synthetic dataset."
        "- Quarantined lines had malformed JSON or duplicate event IDs and require ingestion/source inspection rather than timeline inclusion."
        "",
        "## 10. Hypotheses",
        "- Hypothesis A (Benign/Administrative): `powershell.exe` -> `curl.exe` on `NS-WKS-032` and `rsync` on `NS-SRV-032` represent authorized administrative or scheduled automation activity."
        "- Hypothesis B (Anomalous/Needs Verification): A user-session shell spawning `powershell.exe` and `curl.exe` with outbound traffic to `198.51.100.42:8443` and a file observation warrants corroboration with command lines and file/network logs."
        "",
        "## 11. Findings",
        f"- {len(quarantined)} record(s) were quarantined into `invalid_records.jsonl` without crashing the pipeline."
        "- Human review flags highlight outbound network connections, file observations without verdicts, and child/utility process creations; they do not prove compromise."
        "",
        "## 12. Conclusion",
        "Maliciousness is **NOT DETERMINED** from the available synthetic telemetry alone."
        "",
        "## 13. Recommended Next Steps",
        "- Collect full process command lines, parent/child user context, file paths/hashes, and proxy/DNS/firewall logs for `NS-WKS-032` and `NS-SRV-032`."
        "- Verify whether `jdoe` and `svc_backup` had scheduled maintenance or script execution windows around `2026-12-01T09:00:00Z`?`09:10:00Z`."
        "",
        "## 14. Escalation Decision",
        "- **Escalate for Analyst Review / Secondary Telemetry Collection** (do not declare a confirmed security incident solely from synthetic triage flags)."
        "",
        "## 15. Limitations",
    ])
    for lim in summary["limitations"]:
        lines_out.append(f"- {lim}")
    return "\n".join(lines_out) + "\n"

def analyse_telemetry(input_path: Path, output_dir: Path) -> dict[str, Any]:
    output_dir.mkdir(parents=True, exist_ok=True)
    records, invalid = load_and_validate_jsonl(input_path)
    write_timeline(records, output_dir / "independent_timeline.csv")
    with (output_dir / "invalid_records.jsonl").open("w", encoding="utf-8") as handle:
        for item in invalid:
            handle.write(json.dumps(item) + "\n")
    event_counts = Counter(record["event_type"] for record in records)
    network_observations = [
        {
            "host_id": r["host_id"],
            "event_id": r["event_id"],
            "timestamp_utc": r["timestamp_utc"],
            "process_guid": r.get("process_guid"),
            "process_name": r.get("process_name"),
            "user": r.get("user"),
            "destination_ip": r.get("destination_ip"),
            "destination_port": r.get("destination_port"),
        }
        for r in records if r["event_type"] == "network_connection"
    ]
    earliest_ts = records[0]["timestamp_utc"] if records else None
    latest_ts = records[-1]["timestamp_utc"] if records else None
    review_count = sum(1 for r in records if r.get("needs_human_review"))
    summary = {
        "case_id": CASE_ID,
        "dataset_type": "synthetic_training_data",
        "source_input": str(input_path),
        "valid_record_count": len(records),
        "invalid_record_count": len(invalid),
        "event_type_counts": dict(event_counts),
        "unique_hosts": sorted({record["host_id"] for record in records}),
        "endpoint_profiles": build_endpoint_profiles(records),
        "time_window_utc": {"earliest": earliest_ts, "latest": latest_ts},
        "network_observation_count": event_counts["network_connection"],
        "process_observation_count": event_counts["process_creation"],
        "human_review_count": review_count,
        "process_relationships": build_process_links(records),
        "network_observations": network_observations,
        "analyst_review_required": True,
        "maliciousness_verdict": "not_determined",
        "limitations": [
            "Synthetic training data only",
            "No real EDR platform or live host telemetry was used",
            "No external threat-intelligence verdict was supplied",
            "Human review flags indicate triage ambiguity rather than confirmed maliciousness",
            "The dataset may not represent complete endpoint activity",
        ],
    }
    with (output_dir / "independent_summary.json").open("w", encoding="utf-8") as handle:
        json.dump(summary, handle, indent=2)
    report_md = render_investigation_report(summary, records, invalid)
    (output_dir / "investigation_report.md").write_text(report_md, encoding="utf-8")
    return summary

def main() -> None:
    parser = argparse.ArgumentParser(
        description="Independent endpoint telemetry validator, timeline builder, and report generator."
    )
    parser.add_argument("--input", required=True, type=Path, help="Path to input JSONL file")
    parser.add_argument("--output-dir", required=True, type=Path, help="Directory for output artifacts")
    args = parser.parse_args()
    summary = analyse_telemetry(args.input, args.output_dir)
    print("Case:", summary["case_id"])
    print("Valid records:", summary["valid_record_count"])
    print("Invalid records:", summary["invalid_record_count"])
    print("Human review flagged:", summary["human_review_count"])
    print("Maliciousness verdict: NOT DETERMINED")

if __name__ == "__main__":
    main()
