import argparse
import csv
import json
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

REQUIRED_FIELDS = {
    "timestamp",
    "computer",
    "record_id",
    "event_id",
    "actor",
    "target",
    "group",
    "source_ip",
    "logon_id",
    "outcome",
    "context_note",
}

EVENT_REVIEW_REASONS = {
    4720: "Account creation requires provisioning authorization check",
    4722: "Account enablement requires lifecycle verification",
    4725: "Account disablement requires offboarding/change check",
    4726: "Account deletion requires high-assurance authorization check",
    4728: "Global group addition requires privileged/group change review",
    4729: "Global group removal requires change-window verification",
    4732: "Local group addition requires host privilege review",
    4733: "Local group removal requires host change verification",
    4740: "Account lockout warrants authentication failure/service-impact check",
    4767: "Account unlock requires operator authorization verification",
}

CSV_COLUMNS = [
    "timestamp_utc",
    "computer",
    "record_id",
    "duplicate_host_record_id",
    "event_id",
    "actor",
    "target",
    "group",
    "source_ip",
    "logon_id",
    "outcome",
    "review_required",
    "review_reason",
    "context_note",
]


def _is_strict_int(value: Any) -> bool:
    return isinstance(value, int) and not isinstance(value, bool)


def _is_non_empty_str(value: Any) -> bool:
    return isinstance(value, str) and bool(value.strip())


def _is_optional_str(value: Any) -> bool:
    return value is None or (isinstance(value, str) and bool(value.strip()))


def parse_utc_timestamp(raw_ts: Any) -> str:
    if not _is_non_empty_str(raw_ts):
        raise ValueError("timestamp must be a non-empty ISO-8601 string")
    cleaned = raw_ts.strip()
    if cleaned.endswith("Z"):
        cleaned = cleaned[:-1] + "+00:00"
    try:
        dt = datetime.fromisoformat(cleaned)
    except ValueError as exc:
        raise ValueError(f"invalid ISO-8601 timestamp: {raw_ts!r}") from exc
    if dt.tzinfo is None or dt.utcoffset() is None:
        raise ValueError("naive timestamp without timezone offset is rejected")
    return dt.astimezone(timezone.utc).isoformat().replace("+00:00", "Z")


def determine_review(event_id: int, context_note: str) -> tuple[bool, str]:
    reasons: list[str] = []
    if event_id in EVENT_REVIEW_REASONS:
        reasons.append(EVENT_REVIEW_REASONS[event_id])
    lowered = context_note.lower()
    if ("after-hours" in lowered or "unscheduled" in lowered) and "after-hours/unscheduled context noted for analyst review" not in reasons:
        reasons.append("After-hours/unscheduled context noted for analyst review")
    return bool(reasons), "; ".join(reasons)


def validate_record(record: Any) -> tuple[dict[str, Any] | None, list[str]]:
    if not isinstance(record, dict):
        return None, ["record must be a JSON object"]

    errors: list[str] = []
    missing = sorted(REQUIRED_FIELDS - set(record.keys()))
    if missing:
        errors.append(f"missing required fields: {missing}")
    extra = sorted(set(record.keys()) - REQUIRED_FIELDS)
    if extra:
        errors.append(f"unexpected fields present: {extra}")
    if errors:
        return None, errors

    ts_utc: str | None = None
    try:
        ts_utc = parse_utc_timestamp(record["timestamp"])
    except ValueError as exc:
        errors.append(str(exc))

    if not _is_non_empty_str(record["computer"]):
        errors.append("computer must be a non-empty string")
    if not _is_strict_int(record["record_id"]) or record["record_id"] <= 0:
        errors.append("record_id must be a positive integer (bool rejected)")
    if not _is_strict_int(record["event_id"]) or record["event_id"] <= 0:
        errors.append("event_id must be a positive integer (bool rejected)")
    if not _is_optional_str(record["actor"]):
        errors.append("actor must be null or a non-empty string")
    if not _is_non_empty_str(record["target"]):
        errors.append("target must be a non-empty string")
    if not _is_optional_str(record["group"]):
        errors.append("group must be null or a non-empty string")
    if not _is_optional_str(record["source_ip"]):
        errors.append("source_ip must be null or a non-empty string")
    if not _is_optional_str(record["logon_id"]):
        errors.append("logon_id must be null or a non-empty string")
    if record["outcome"] not in {"success", "failure", "informational"}:
        errors.append("outcome must be one of: success, failure, informational")
    if not _is_non_empty_str(record["context_note"]):
        errors.append("context_note must be a non-empty string")

    if errors or ts_utc is None:
        return None, errors

    note_clean = record["context_note"].strip()
    event_id = record["event_id"]
    review_required, review_reason = determine_review(event_id, note_clean)

    normalized = {
        "timestamp_utc": ts_utc,
        "computer": record["computer"].strip(),
        "record_id": record["record_id"],
        "duplicate_host_record_id": False,
        "event_id": event_id,
        "actor": record["actor"].strip() if isinstance(record["actor"], str) else None,
        "target": record["target"].strip(),
        "group": record["group"].strip() if isinstance(record["group"], str) else None,
        "source_ip": record["source_ip"].strip() if isinstance(record["source_ip"], str) else None,
        "logon_id": record["logon_id"].strip() if isinstance(record["logon_id"], str) else None,
        "outcome": record["outcome"],
        "review_required": review_required,
        "review_reason": review_reason,
        "context_note": note_clean,
    }
    return normalized, []


def annotate_duplicates(valid_records: list[dict[str, Any]]) -> list[dict[str, Any]]:
    pair_counts = Counter((r["computer"], r["record_id"]) for r in valid_records)
    duplicate_pairs: list[dict[str, Any]] = []
    for (host, rec_id), count in sorted(pair_counts.items()):
        if count > 1:
            duplicate_pairs.append({"computer": host, "record_id": rec_id, "occurrences": count})
    for row in valid_records:
        row["duplicate_host_record_id"] = pair_counts[(row["computer"], row["record_id"])] > 1
    return duplicate_pairs


def load_records(input_path: Path) -> tuple[list[dict[str, Any]], list[dict[str, Any]]]:
    valid_records: list[dict[str, Any]] = []
    invalid_records: list[dict[str, Any]] = []

    with input_path.open("r", encoding="utf-8") as handle:
        for line_number, raw_line in enumerate(handle, start=1):
            stripped = raw_line.strip()
            if not stripped:
                continue
            try:
                parsed = json.loads(stripped)
            except json.JSONDecodeError as exc:
                invalid_records.append({
                    "line_number": line_number,
                    "raw_line": stripped,
                    "errors": [f"JSON parse error: {exc.msg}"],
                })
                continue

            normalized, errors = validate_record(parsed)
            if errors or normalized is None:
                invalid_records.append({
                    "line_number": line_number,
                    "raw_line": stripped,
                    "errors": errors,
                })
            else:
                valid_records.append(normalized)

    annotate_duplicates(valid_records)
    valid_records.sort(key=lambda r: (r["timestamp_utc"], r["computer"], r["record_id"]))
    return valid_records, invalid_records


def build_summary(valid_records: list[dict[str, Any]], invalid_records: list[dict[str, Any]]) -> dict[str, Any]:
    duplicate_pairs = annotate_duplicates(valid_records)
    event_counts = Counter(str(r["event_id"]) for r in valid_records)
    host_counts = Counter(r["computer"] for r in valid_records)
    outcome_counts = Counter(r["outcome"] for r in valid_records)
    review_items = [
        {
            "timestamp_utc": r["timestamp_utc"],
            "computer": r["computer"],
            "record_id": r["record_id"],
            "duplicate_host_record_id": r["duplicate_host_record_id"],
            "event_id": r["event_id"],
            "actor": r["actor"],
            "target": r["target"],
            "group": r["group"],
            "review_reason": r["review_reason"],
        }
        for r in valid_records
        if r["review_required"]
    ]

    logon_hosts: dict[str, set[str]] = {}
    for r in valid_records:
        if r["logon_id"]:
            logon_hosts.setdefault(r["logon_id"], set()).add(r["computer"])
    cross_host_logon_ids = {
        lid: sorted(hosts)
        for lid, hosts in sorted(logon_hosts.items())
        if len(hosts) > 1
    }

    return {
        "schema_version": "1.0-independent",
        "synthetic_training_only": True,
        "total_valid_records": len(valid_records),
        "total_invalid_records": len(invalid_records),
        "analyst_review_count": len(review_items),
        "event_id_counts": dict(sorted(event_counts.items())),
        "computer_counts": dict(sorted(host_counts.items())),
        "outcome_counts": dict(sorted(outcome_counts.items())),
        "duplicate_host_record_ids": duplicate_pairs,
        "cross_host_logon_id_observations": cross_host_logon_ids,
        "review_queue": review_items,
        "scope_notes": [
            "Synthetic audit dataset only; does not represent live Windows Security XML or a confirmed incident.",
            "Analyst review flags indicate category or context triage priority and do not prove malicious activity.",
            "Duplicate (computer, record_id) values flag log-integrity/ingestion anomalies for review rather than silent drops.",
        ],
    }


def write_outputs(
    output_dir: Path,
    valid_records: list[dict[str, Any]],
    invalid_records: list[dict[str, Any]],
    summary: dict[str, Any],
) -> None:
    output_dir.mkdir(parents=True, exist_ok=True)
    with (output_dir / "identity_timeline.csv").open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=CSV_COLUMNS)
        writer.writeheader()
        for row in valid_records:
            writer.writerow({col: row[col] for col in CSV_COLUMNS})
    with (output_dir / "identity_summary.json").open("w", encoding="utf-8") as handle:
        json.dump(summary, handle, indent=2)
        handle.write("\n")
    with (output_dir / "invalid_records.jsonl").open("w", encoding="utf-8") as handle:
        for item in invalid_records:
            handle.write(json.dumps(item) + "\n")


def main() -> int:
    parser = argparse.ArgumentParser(description="Independent Day 30 identity audit analyzer.")
    parser.add_argument("--input", required=True, help="Path to input JSONL file")
    parser.add_argument("--output-dir", required=True, help="Directory for output artifacts")
    args = parser.parse_args()

    input_path = Path(args.input)
    output_dir = Path(args.output_dir)
    if not input_path.is_file():
        raise FileNotFoundError(f"Input JSONL file not found: {input_path}")

    valid_records, invalid_records = load_records(input_path)
    summary = build_summary(valid_records, invalid_records)
    write_outputs(output_dir, valid_records, invalid_records, summary)

    print(
        f"Processed {len(valid_records)} valid record(s), "
        f"{len(invalid_records)} invalid record(s), "
        f"{summary['analyst_review_count']} flagged for review, "
        f"{len(summary['duplicate_host_record_ids'])} duplicate host record_id pair(s)."
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
