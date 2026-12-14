import json
from pathlib import Path
from src.day32.load_events import load_jsonl_files
from src.day32.validate_events import validate_loaded_records
from src.day32.normalise_events import normalise_records


def write_jsonl(path: Path, items: list) -> None:
    out = [line if isinstance(line, str) else json.dumps(line) for line in items]
    path.write_text("\n".join(out) + "\n", encoding="utf-8")


def pipeline_from_lines(tmp_path: Path, filename: str, items: list):
    p = tmp_path / filename
    write_jsonl(p, items)
    loaded, load_bad = load_jsonl_files([p])
    valid, val_bad = validate_loaded_records(loaded)
    norm = normalise_records(valid)
    return norm, load_bad + val_bad
