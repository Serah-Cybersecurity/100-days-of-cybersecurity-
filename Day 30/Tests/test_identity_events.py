import copy
import json
import sys
import tempfile
import unittest
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[2]
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from src.day30.analyse_identity_events import build_summary, load_records, parse_utc_timestamp, validate_record, write_outputs

def valid_rec() -> dict:
    return {"timestamp":"2026-11-30T12:05:00+03:00","computer":"NS-DC-01","record_id":3003,"event_id":4728,"actor":"NORTHSTAR\\it.admin","target":"NORTHSTAR\\j.lee","group":"Finance-Approvers","source_ip":None,"logon_id":"0x7A1","outcome":"success","context_note":"Synthetic member added"}

class TestIdentityEvents(unittest.TestCase):
    def test_utc_offset_normalization(self) -> None:
        norm, errs = validate_record(valid_rec())
        self.assertEqual(errs, [])
        self.assertIsNotNone(norm)
        self.assertEqual(norm["timestamp_utc"], "2026-11-30T09:05:00Z")
        self.assertTrue(norm["review_required"])

    def test_rejects_naive_timestamp(self) -> None:
        r = valid_rec()
        r["timestamp"] = "2026-11-30T09:05:00"
        norm, errs = validate_record(r)
        self.assertIsNone(norm)
        self.assertTrue(any("naive timestamp" in e for e in errs))

    def test_rejects_missing_field(self) -> None:
        r = valid_rec()
        del r["outcome"]
        norm, errs = validate_record(r)
        self.assertIsNone(norm)
        self.assertTrue(any("missing required fields" in e for e in errs))

    def test_rejects_string_and_bool_integers(self) -> None:
        r1 = valid_rec()
        r1["event_id"] = "4728"
        _, e1 = validate_record(r1)
        self.assertTrue(any("event_id" in e for e in e1))

        r2 = valid_rec()
        r2["event_id"] = True
        _, e2 = validate_record(r2)
        self.assertTrue(any("event_id" in e for e in e2))

        r3 = valid_rec()
        r3["record_id"] = False
        _, e3 = validate_record(r3)
        self.assertTrue(any("record_id" in e for e in e3))

    def test_quarantine_and_sort_and_outputs(self) -> None:
        later = valid_rec()
        later["timestamp"] = "2026-11-30T09:10:00Z"
        later["computer"] = "NS-WKS-014"
        later["record_id"] = 3004
        later["event_id"] = 4624
        later["actor"] = None
        later["group"] = None
        later["source_ip"] = "192.0.2.25"

        earlier = copy.deepcopy(valid_rec())
        bad = valid_rec()
        bad["timestamp"] = "2026-11-30T09:30:00"
        bad["event_id"] = "4728"

        with tempfile.TemporaryDirectory() as tmp:
            tpath = Path(tmp)
            inp = tpath / "in.jsonl"
            inp.write_text("\n".join([json.dumps(later), json.dumps(bad), json.dumps(earlier)]) + "\n", encoding="utf-8")
            valid, invalid = load_records(inp)
            self.assertEqual(len(valid), 2)
            self.assertEqual(len(invalid), 1)
            self.assertEqual([x["record_id"] for x in valid], [3003, 3004])
            summary = build_summary(valid, invalid)
            self.assertEqual(summary["cross_host_logon_id_observations"], {"0x7A1": ["NS-DC-01", "NS-WKS-014"]})
            out = tpath / "out"
            write_outputs(out, valid, invalid, summary)
            self.assertTrue((out / "identity_timeline.csv").is_file())
            self.assertTrue((out / "identity_summary.json").is_file())
            self.assertTrue((out / "invalid_records.jsonl").is_file())

    def test_training_fixture_seven_records(self) -> None:
        fx = REPO_ROOT / "data" / "training" / "day30" / "identity_events.jsonl"
        valid, invalid = load_records(fx)
        self.assertEqual(len(valid), 7)
        self.assertEqual(len(invalid), 0)

if __name__ == "__main__":
    unittest.main()
