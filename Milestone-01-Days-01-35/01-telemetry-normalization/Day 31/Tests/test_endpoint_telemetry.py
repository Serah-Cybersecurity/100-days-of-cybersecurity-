import json
import tempfile
import unittest
from pathlib import Path
from src.day31.analyse_endpoint_telemetry import analyse_telemetry

def make_valid_record(**overrides):
    base = {
        "timestamp_utc": "2026-11-30T09:00:00Z",
        "host_id": "NS-WKS-031",
        "os": "Windows",
        "source_type": "EDR_SIMULATED",
        "event_type": "process_creation",
        "event_id": "EVT-031-001",
        "process_guid": "PROC-001",
        "parent_process_guid": None,
        "process_name": "explorer.exe",
        "user": "analyst01",
        "destination_ip": None,
        "destination_port": None,
        "observation": "Synthetic observation.",
    }
    base.update(overrides)
    return base

class TestEndpointTelemetryAnalyser(unittest.TestCase):
    def test_01_valid_record_accepted(self):
        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            inp = tmp_path / "events.jsonl"
            out = tmp_path / "out"
            inp.write_text(json.dumps(make_valid_record()) + "\n", encoding="utf-8")
            summary = analyse_telemetry(inp, out)
            self.assertEqual(summary["valid_record_count"], 1)
            self.assertEqual(summary["invalid_record_count"], 0)
            self.assertEqual(summary["maliciousness_verdict"], "not_determined")

    def test_02_malformed_timestamp_rejected(self):
        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            inp = tmp_path / "events.jsonl"
            out = tmp_path / "out"
            rec = make_valid_record(timestamp_utc="not-a-timestamp")
            inp.write_text(json.dumps(rec) + "\n", encoding="utf-8")
            summary = analyse_telemetry(inp, out)
            self.assertEqual(summary["valid_record_count"], 0)
            self.assertEqual(summary["invalid_record_count"], 1)

    def test_03_timestamp_without_timezone_rejected(self):
        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            inp = tmp_path / "events.jsonl"
            out = tmp_path / "out"
            rec = make_valid_record(timestamp_utc="2026-11-30T09:00:00")
            inp.write_text(json.dumps(rec) + "\n", encoding="utf-8")
            summary = analyse_telemetry(inp, out)
            self.assertEqual(summary["valid_record_count"], 0)
            self.assertEqual(summary["invalid_record_count"], 1)

    def test_04_missing_required_field_rejected(self):
        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            inp = tmp_path / "events.jsonl"
            out = tmp_path / "out"
            rec = make_valid_record()
            del rec["host_id"]
            inp.write_text(json.dumps(rec) + "\n", encoding="utf-8")
            summary = analyse_telemetry(inp, out)
            self.assertEqual(summary["valid_record_count"], 0)
            self.assertEqual(summary["invalid_record_count"], 1)

    def test_05_unsupported_event_type_rejected(self):
        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            inp = tmp_path / "events.jsonl"
            out = tmp_path / "out"
            rec = make_valid_record(event_type="registry_write")
            inp.write_text(json.dumps(rec) + "\n", encoding="utf-8")
            summary = analyse_telemetry(inp, out)
            self.assertEqual(summary["valid_record_count"], 0)
            self.assertEqual(summary["invalid_record_count"], 1)

    def test_06_non_integer_destination_port_rejected(self):
        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            inp = tmp_path / "events.jsonl"
            out = tmp_path / "out"
            rec = make_valid_record(event_type="network_connection", destination_ip="203.0.113.20", destination_port="443")
            inp.write_text(json.dumps(rec) + "\n", encoding="utf-8")
            summary = analyse_telemetry(inp, out)
            self.assertEqual(summary["valid_record_count"], 0)
            self.assertEqual(summary["invalid_record_count"], 1)

    def test_07_out_of_range_destination_port_rejected(self):
        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            inp = tmp_path / "events.jsonl"
            out = tmp_path / "out"
            rec = make_valid_record(event_type="network_connection", destination_ip="203.0.113.20", destination_port=70000)
            inp.write_text(json.dumps(rec) + "\n", encoding="utf-8")
            summary = analyse_telemetry(inp, out)
            self.assertEqual(summary["valid_record_count"], 0)
            self.assertEqual(summary["invalid_record_count"], 1)

    def test_08_duplicate_event_ids_quarantined(self):
        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            inp = tmp_path / "events.jsonl"
            out = tmp_path / "out"
            r1 = make_valid_record(event_id="EVT-DUP-1")
            r2 = make_valid_record(event_id="EVT-DUP-1", timestamp_utc="2026-11-30T09:05:00Z")
            inp.write_text(json.dumps(r1) + "\n" + json.dumps(r2) + "\n", encoding="utf-8")
            summary = analyse_telemetry(inp, out)
            self.assertEqual(summary["valid_record_count"], 1)
            self.assertEqual(summary["invalid_record_count"], 1)

    def test_09_malformed_json_quarantined(self):
        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            inp = tmp_path / "events.jsonl"
            out = tmp_path / "out"
            inp.write_text("{bad json line\n", encoding="utf-8")
            summary = analyse_telemetry(inp, out)
            self.assertEqual(summary["valid_record_count"], 0)
            self.assertEqual(summary["invalid_record_count"], 1)

    def test_10_utc_normalisation_non_zero_offset(self):
        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            inp = tmp_path / "events.jsonl"
            out = tmp_path / "out"
            rec = make_valid_record(timestamp_utc="2026-11-30T12:00:00+03:00")
            inp.write_text(json.dumps(rec) + "\n", encoding="utf-8")
            summary = analyse_telemetry(inp, out)
            self.assertEqual(summary["valid_record_count"], 1)
            timeline_csv = (out / "endpoint_timeline.csv").read_text(encoding="utf-8")
            self.assertIn("2026-11-30T09:00:00Z", timeline_csv)

if __name__ == "__main__":
    unittest.main()
