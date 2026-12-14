import json
import tempfile
import unittest
from pathlib import Path
from src.day31.independent_analyser import analyse_telemetry

def make_record(**overrides):
    base = {
        "timestamp_utc": "2026-12-01T09:00:00Z",
        "host_id": "NS-WKS-032",
        "os": "Windows",
        "source_type": "EDR_SIMULATED",
        "event_type": "sensor_health",
        "event_id": "EVT-TEST-001",
        "process_guid": None,
        "parent_process_guid": None,
        "process_name": None,
        "user": None,
        "destination_ip": None,
        "destination_port": None,
        "observation": "Synthetic test record.",
    }
    base.update(overrides)
    return base

class TestIndependentAnalyser(unittest.TestCase):
    def test_01_valid_record_and_report_generated(self):
        with tempfile.TemporaryDirectory() as tmp:
            p = Path(tmp)
            inp = p / "in.jsonl"
            out = p / "out"
            inp.write_text(json.dumps(make_record()) + "\n", encoding="utf-8")
            summary = analyse_telemetry(inp, out)
            self.assertEqual(summary["valid_record_count"], 1)
            self.assertEqual(summary["maliciousness_verdict"], "not_determined")
            self.assertTrue((out / "investigation_report.md").exists())

    def test_02_malformed_json_quarantined(self):
        with tempfile.TemporaryDirectory() as tmp:
            p = Path(tmp)
            inp = p / "in.jsonl"
            out = p / "out"
            inp.write_text("{broken\n", encoding="utf-8")
            summary = analyse_telemetry(inp, out)
            self.assertEqual(summary["invalid_record_count"], 1)

    def test_03_naive_timestamp_rejected(self):
        with tempfile.TemporaryDirectory() as tmp:
            p = Path(tmp)
            inp = p / "in.jsonl"
            out = p / "out"
            inp.write_text(json.dumps(make_record(timestamp_utc="2026-12-01T09:00:00")) + "\n", encoding="utf-8")
            summary = analyse_telemetry(inp, out)
            self.assertEqual(summary["invalid_record_count"], 1)

    def test_04_malformed_timestamp_rejected(self):
        with tempfile.TemporaryDirectory() as tmp:
            p = Path(tmp)
            inp = p / "in.jsonl"
            out = p / "out"
            inp.write_text(json.dumps(make_record(timestamp_utc="bad-ts")) + "\n", encoding="utf-8")
            summary = analyse_telemetry(inp, out)
            self.assertEqual(summary["invalid_record_count"], 1)

    def test_05_utc_offset_normalised_and_sorted(self):
        with tempfile.TemporaryDirectory() as tmp:
            p = Path(tmp)
            inp = p / "in.jsonl"
            out = p / "out"
            r_later = make_record(event_id='EVT-2', timestamp_utc='2026-12-01T10:00:00Z')
            r_earlier_tz = make_record(event_id='EVT-1', timestamp_utc='2026-12-01T12:00:00+03:00')
            inp.write_text(json.dumps(r_later) + "\n" + json.dumps(r_earlier_tz) + "\n", encoding="utf-8")
            analyse_telemetry(inp, out)
            rows = (out / "independent_timeline.csv").read_text(encoding="utf-8").splitlines()
            self.assertIn("EVT-1", rows[1])
            self.assertIn("2026-12-01T09:00:00Z", rows[1])

    def test_06_missing_required_field_rejected(self):
        with tempfile.TemporaryDirectory() as tmp:
            p = Path(tmp)
            inp = p / "in.jsonl"
            out = p / "out"
            rec = make_record()
            del rec["os"]
            inp.write_text(json.dumps(rec) + "\n", encoding="utf-8")
            summary = analyse_telemetry(inp, out)
            self.assertEqual(summary["invalid_record_count"], 1)

    def test_07_unsupported_event_type_rejected(self):
        with tempfile.TemporaryDirectory() as tmp:
            p = Path(tmp)
            inp = p / "in.jsonl"
            out = p / "out"
            inp.write_text(json.dumps(make_record(event_type="dns_query")) + "\n", encoding="utf-8")
            summary = analyse_telemetry(inp, out)
            self.assertEqual(summary["invalid_record_count"], 1)

    def test_08_invalid_port_rejected(self):
        with tempfile.TemporaryDirectory() as tmp:
            p = Path(tmp)
            inp = p / "in.jsonl"
            out = p / "out"
            rec = make_record(event_type="network_connection", destination_ip="198.51.100.42", destination_port=70000)
            inp.write_text(json.dumps(rec) + "\n", encoding="utf-8")
            summary = analyse_telemetry(inp, out)
            self.assertEqual(summary["invalid_record_count"], 1)

    def test_09_duplicate_event_id_quarantined(self):
        with tempfile.TemporaryDirectory() as tmp:
            p = Path(tmp)
            inp = p / "in.jsonl"
            out = p / "out"
            r1 = make_record(event_id="DUP-1")
            r2 = make_record(event_id="DUP-1", timestamp_utc="2026-12-01T09:05:00Z")
            inp.write_text(json.dumps(r1) + "\n" + json.dumps(r2) + "\n", encoding="utf-8")
            summary = analyse_telemetry(inp, out)
            self.assertEqual(summary["valid_record_count"], 1)
            self.assertEqual(summary["invalid_record_count"], 1)

    def test_10_human_review_flag_on_network_event(self):
        with tempfile.TemporaryDirectory() as tmp:
            p = Path(tmp)
            inp = p / "in.jsonl"
            out = p / "out"
            rec = make_record(event_type="network_connection", process_name="curl.exe", user="jdoe", destination_ip="198.51.100.42", destination_port=8443)
            inp.write_text(json.dumps(rec) + "\n", encoding="utf-8")
            summary = analyse_telemetry(inp, out)
            self.assertEqual(summary["human_review_count"], 1)

    def test_11_process_lineage_recorded(self):
        with tempfile.TemporaryDirectory() as tmp:
            p = Path(tmp)
            inp = p / "in.jsonl"
            out = p / "out"
            p1 = make_record(event_id="P-1", event_type="process_creation", process_guid="G-1", process_name="explorer.exe", user="jdoe")
            p2 = make_record(event_id="P-2", timestamp_utc="2026-12-01T09:01:00Z", event_type="process_creation", process_guid="G-2", parent_process_guid="G-1", process_name="powershell.exe", user="jdoe")
            inp.write_text(json.dumps(p1) + "\n" + json.dumps(p2) + "\n", encoding="utf-8")
            summary = analyse_telemetry(inp, out)
            rels = summary["process_relationships"]
            self.assertEqual(rels[1]["parent_process_name"], "explorer.exe")

if __name__ == "__main__":
    unittest.main()
