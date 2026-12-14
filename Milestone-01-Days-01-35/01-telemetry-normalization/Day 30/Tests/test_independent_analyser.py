import copy
import json
import sys
import tempfile
import unittest
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[2]
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from src.day30.independent_analyser import (
    build_summary,
    determine_review,
    load_records,
    parse_utc_timestamp,
    validate_record,
    write_outputs,
)


def sample_record() -> dict:
    return {
        "timestamp": "2026-12-01T10:00:00+02:00",
        "computer": "NS-AUTH-02",
        "record_id": 5001,
        "event_id": 4720,
        "actor": "NORTHSTAR\\iam.ops",
        "target": "NORTHSTAR\\m.patel",
        "group": None,
        "source_ip": None,
        "logon_id": None,
        "outcome": "success",
        "context_note": "Provisioned account",
    }


class TestIndependentAnalyser(unittest.TestCase):
    def test_valid_record_and_utc_offset(self) -> None:
        norm, errs = validate_record(sample_record())
        self.assertEqual(errs, [])
        self.assertIsNotNone(norm)
        self.assertEqual(norm["timestamp_utc"], "2026-12-01T08:00:00Z")
        self.assertTrue(norm["review_required"])

    def test_rejects_naive_timestamp(self) -> None:
        rec = sample_record()
        rec["timestamp"] = "2026-12-01T08:00:00"
        norm, errs = validate_record(rec)
        self.assertIsNone(norm)
        self.assertTrue(any("naive timestamp" in e for e in errs))

    def test_rejects_missing_and_extra_fields(self) -> None:
        missing_rec = sample_record()
        del missing_rec["target"]
        _, m_errs = validate_record(missing_rec)
        self.assertTrue(any("missing required fields" in e for e in m_errs))

        extra_rec = sample_record()
        extra_rec["unexpected"] = "value"
        _, e_errs = validate_record(extra_rec)
        self.assertTrue(any("unexpected fields present" in e for e in e_errs))

    def test_rejects_bool_and_string_ints(self) -> None:
        for bad_val in [True, False, "4720", 0, -5]:
            rec = sample_record()
            rec["event_id"] = bad_val
            norm, errs = validate_record(rec)
            self.assertIsNone(norm)
            self.assertTrue(any("event_id" in e for e in errs))

    def test_quarantine_preserves_line_number_and_reasons(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            inp = Path(tmp) / "events.jsonl"
            bad = json.dumps({"timestamp": "2026-12-01T08:00:00", "computer": "NS-APP-04", "record_id": 1, "event_id": 4624, "actor": None, "target": "u1", "group": None, "source_ip": None, "logon_id": None, "outcome": "bad", "context_note": "note"})
            inp.write_text(json.dumps(sample_record()) + "\n" + bad + "\n", encoding="utf-8")
            valid, invalid = load_records(inp)
            self.assertEqual(len(valid), 1)
            self.assertEqual(len(invalid), 1)
            self.assertEqual(invalid[0]["line_number"], 2)
            self.assertEqual(len(invalid[0]["errors"]), 2)

    def test_duplicate_host_record_id_detection(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            inp = Path(tmp) / "dup.jsonl"
            r1 = sample_record()
            r2 = copy.deepcopy(r1)
            r2["event_id"] = 4624
            r2["context_note"] = "Second observation same host and record_id"
            inp.write_text(json.dumps(r1) + "\n" + json.dumps(r2) + "\n", encoding="utf-8")
            valid, invalid = load_records(inp)
            self.assertEqual(len(invalid), 0)
            summary = build_summary(valid, invalid)
            self.assertEqual(summary["duplicate_host_record_ids"], [{"computer": "NS-AUTH-02", "record_id": 5001, "occurrences": 2}])

    def test_chronological_sort_and_output_files(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            tdir = Path(tmp)
            inp = tdir / "sort.jsonl"
            later = sample_record()
            later["timestamp"] = "2026-12-01T11:00:00Z"
            later["record_id"] = 5002
            earlier = sample_record()
            earlier["timestamp"] = "2026-12-01T09:00:00Z"
            earlier["record_id"] = 5001
            inp.write_text(json.dumps(later) + "\n" + json.dumps(earlier) + "\n", encoding="utf-8")
            valid, invalid = load_records(inp)
            self.assertEqual([r["record_id"] for r in valid], [5001, 5002])
            out_dir = tdir / "out"
            write_outputs(out_dir, valid, invalid, build_summary(valid, invalid))
            self.assertTrue((out_dir / "identity_timeline.csv").is_file())
            self.assertTrue((out_dir / "identity_summary.json").is_file())
            self.assertTrue((out_dir / "invalid_records.jsonl").is_file())

    def test_independent_fixture_and_non_malicious_note(self) -> None:
        fx = REPO_ROOT / "data" / "training" / "day30" / "independent_identity_events.jsonl"
        valid, invalid = load_records(fx)
        self.assertGreaterEqual(len(valid) + len(invalid), 12)
        self.assertEqual(len(invalid), 1)
        summary = build_summary(valid, invalid)
        joined_notes = " ".join(summary["scope_notes"]).lower()
        self.assertIn("do not prove malicious activity", joined_notes)


if __name__ == "__main__":
    unittest.main()
