import json
from pathlib import Path
from typing import Any


def load_jsonl_file(path: Path) -> tuple[list[dict[str, Any]], list[dict[str, Any]]]:
    loaded: list[dict[str, Any]] = []
    quarantined: list[dict[str, Any]] = []
    source_file = path.name
    with path.open("r", encoding="utf-8") as handle:
        for line_number, raw_line in enumerate(handle, start=1):
            stripped = raw_line.strip()
            if not stripped:
                continue
            try:
                obj = json.loads(stripped)
            except json.JSONDecodeError as exc:
                quarantined.append({
                    "source_file": source_file,
                    "line_number": line_number,
                    "reason": f"malformed_json:{exc.msg}",
                    "raw_line": raw_line.rstrip("\r\n"),
                })
                continue
            if not isinstance(obj, dict):
                quarantined.append({
                    "source_file": source_file,
                    "line_number": line_number,
                    "reason": "json_line_not_object",
                    "raw_line": raw_line.rstrip("\r\n"),
                })
                continue
            loaded.append({
                "source_file": source_file,
                "line_number": line_number,
                "raw_line": raw_line.rstrip("\r\n"),
                "raw_record": obj,
            })
    return loaded, quarantined


def load_jsonl_files(paths: list[Path]) -> tuple[list[dict[str, Any]], list[dict[str, Any]]]:
    all_loaded: list[dict[str, Any]] = []
    all_quarantined: list[dict[str, Any]] = []
    for p in paths:
        loaded, bad = load_jsonl_file(p)
        all_loaded.extend(loaded)
        all_quarantined.extend(bad)
    return all_loaded, all_quarantined
