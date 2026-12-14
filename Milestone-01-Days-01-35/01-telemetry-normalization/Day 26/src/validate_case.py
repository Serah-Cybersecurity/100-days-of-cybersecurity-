import argparse
import json
import logging
import sys
from datetime import datetime
from pathlib import Path

REQUIRED_FIELDS = {
    "case_id",
    "title",
    "status",
    "priority",
    "created_at_utc",
    "updated_at_utc",
    "owner",
    "source",
    "summary",
    "affected_assets",
    "entities",
    "evidence",
    "observations",
    "hypotheses",
    "findings",
    "decisions",
    "next_actions",
    "escalation",
    "limitations",
}

ALLOWED_STATUSES = {"New", "Open", "In Progress", "Pending", "Closed"}
ALLOWED_PRIORITIES = {"P1", "P2", "P3", "P4"}

EXIT_OK = 0
EXIT_VALIDATION_ERROR = 1
EXIT_IO_OR_SYNTAX_ERROR = 2


class CaseSyntaxError(Exception):
    """Raised when the target file cannot be read or is invalid JSON syntax."""


class CaseValidationError(Exception):
    """Raised when JSON is syntactically valid but fails structural or semantic rules."""


def parse_utc_timestamp(value, field_name):
    """Parse an ISO 8601 string and require explicit timezone / UTC offset."""
    if not isinstance(value, str) or not value.strip():
        raise CaseValidationError(f"Field '{field_name}' must be a non-empty ISO 8601 string.")

    text = value.strip()
    if text.endswith("Z"):
        text = text[:-1] + "+00:00"

    try:
        dt = datetime.fromisoformat(text)
    except ValueError as exc:
        raise CaseValidationError(f"Field '{field_name}' is not a valid ISO 8601 timestamp: {value!r}") from exc

    if dt.tzinfo is None or dt.tzinfo.utcoffset(dt) is None:
        raise CaseValidationError(f"Field '{field_name}' must include timezone information: {value!r}")

    if dt.tzinfo.utcoffset(dt).total_seconds() != 0:
        raise CaseValidationError(f"Field '{field_name}' must be in UTC (Z or +00:00): {value!r}")

    return dt


def require_non_empty_str(value, field_name):
    if not isinstance(value, str) or not value.strip():
        raise CaseValidationError(f"Field '{field_name}' must be a non-empty string.")


def require_str_list(value, field_name):
    if not isinstance(value, list):
        raise CaseValidationError(f"Field '{field_name}' must be a list of strings.")
    for item in value:
        if not isinstance(item, str) or not item.strip():
            raise CaseValidationError(f"All items in '{field_name}' must be non-empty strings.")


def load_case(path):
    """Read UTF-8 JSON file from disk without modifying it; raise CaseSyntaxError on I/O/JSON errors."""
    target = Path(path)
    if not target.exists():
        raise CaseSyntaxError(f"Case file not found: {target}")
    if not target.is_file():
        raise CaseSyntaxError(f"Target path is not a file: {target}")

    try:
        raw_text = target.read_text(encoding="utf-8")
    except OSError as exc:
        raise CaseSyntaxError(f"Unable to read case file '{target}': {exc}") from exc

    try:
        return json.loads(raw_text)
    except json.JSONDecodeError as exc:
        raise CaseSyntaxError(
            f"Invalid JSON syntax in '{target}' at line {exc.lineno}, column {exc.colno}: {exc.msg}"
        ) from exc


def validate_case(data):
    """Validate structure and semantics of a parsed case dictionary."""
    if isinstance(data, bool) or not isinstance(data, dict):
        raise CaseValidationError("Top-level case record must be a JSON object (dict).")

    missing = sorted(REQUIRED_FIELDS - set(data.keys()))
    if missing:
        raise CaseValidationError(f"Missing required top-level fields: {missing}")

    for str_field in ("case_id", "title", "owner", "summary"):
        require_non_empty_str(data.get(str_field), str_field)

    status = data.get("status")
    if isinstance(status, bool) or status not in ALLOWED_STATUSES:
        raise CaseValidationError(
            f"Invalid status {status!r}. Allowed values: {sorted(ALLOWED_STATUSES)}"
        )

    priority = data.get("priority")
    if isinstance(priority, bool) or priority not in ALLOWED_PRIORITIES:
        raise CaseValidationError(
            f"Invalid priority {priority!r}. Allowed values: {sorted(ALLOWED_PRIORITIES)}"
        )

    parse_utc_timestamp(data.get("created_at_utc"), "created_at_utc")
    parse_utc_timestamp(data.get("updated_at_utc"), "updated_at_utc")

    source = data.get("source")
    if not isinstance(source, dict):
        raise CaseValidationError("Field 'source' must be an object (dict).")
    for src_field in ("system", "alert_id"):
        require_non_empty_str(source.get(src_field), f"source.{src_field}")
    parse_utc_timestamp(source.get("received_at_utc"), "source.received_at_utc")

    require_str_list(data.get("affected_assets"), "affected_assets")
    if len(data["affected_assets"]) == 0:
        raise CaseValidationError("Field 'affected_assets' must contain at least one asset.")

    entities = data.get("entities")
    if not isinstance(entities, dict):
        raise CaseValidationError("Field 'entities' must be an object (dict).")
    for ent_key in ("accounts", "logon_ids", "process_guids", "ip_addresses"):
        if ent_key not in entities:
            raise CaseValidationError(f"Missing required field 'entities.{ent_key}'.")
        require_str_list(entities[ent_key], f"entities.{ent_key}")

    evidence = data.get("evidence")
    if not isinstance(evidence, list):
        raise CaseValidationError("Field 'evidence' must be a list.")
    for idx, item in enumerate(evidence):
        if not isinstance(item, dict):
            raise CaseValidationError(f"Evidence item at index {idx} must be an object (dict).")
        for ev_str in ("evidence_id", "description", "path", "type", "limitations"):
            require_non_empty_str(item.get(ev_str), f"evidence[{idx}].{ev_str}")
        if not isinstance(item.get("is_original"), bool):
            raise CaseValidationError(f"Field 'evidence[{idx}].is_original' must be a boolean.")
        parse_utc_timestamp(item.get("collected_at_utc"), f"evidence[{idx}].collected_at_utc")

    for list_field in ("observations", "hypotheses", "findings", "decisions", "next_actions", "limitations"):
        require_str_list(data.get(list_field), list_field)

    escalation = data.get("escalation")
    if not isinstance(escalation, dict):
        raise CaseValidationError("Field 'escalation' must be an object (dict).")
    if not isinstance(escalation.get("required"), bool):
        raise CaseValidationError("Field 'escalation.required' must be a boolean.")
    require_non_empty_str(escalation.get("reason"), "escalation.reason")

    return True


def build_parser():
    parser = argparse.ArgumentParser(
        description="Validate a Day 26 JSON case file (syntax, structure, and semantic rules)."
    )
    parser.add_argument(
        "case_file",
        help="Path to the JSON case file to validate.",
    )
    return parser


def main(argv=None):
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s | %(levelname)s | %(message)s",
    )
    parser = build_parser()
    args = parser.parse_args(argv)

    try:
        data = load_case(args.case_file)
    except CaseSyntaxError as exc:
        logging.error("I/O or JSON syntax error: %s", exc)
        return EXIT_IO_OR_SYNTAX_ERROR

    try:
        validate_case(data)
    except CaseValidationError as exc:
        logging.error("Case validation failed: %s", exc)
        return EXIT_VALIDATION_ERROR

    case_id = data.get("case_id", "<unknown>")
    logging.info("Validation passed for case '%s' (%s).", case_id, args.case_file)
    return EXIT_OK


if __name__ == "__main__":
    sys.exit(main())
