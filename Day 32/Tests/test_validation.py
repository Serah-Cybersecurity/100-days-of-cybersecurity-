import tempfile
import unittest
from pathlib import Path
from tests.day32._helpers import pipeline_from_lines


class TestValidation(unittest.TestCase):
    def test_invalid_port_quarantined_and_malformed_json_continues(self):
        with tempfile.TemporaryDirectory() as tmp:
            good = {"schema_version":"1.0","source":"net_test","event_id":"NET-X-1","event_type":"network_flow","event_time":"2026-12-03T08:00:00Z","ingestion_time":"2026-12-03T08:00:02Z","host":{"asset_id":"ASSET-X","hostname":"HOST-X"},"user":None,"process":None,"network":{"source_ip":"198.51.100.10","source_port":54321,"destination_ip":"198.51.100.20","destination_port":443,"protocol":"tcp"},"provenance":{"record_origin":"synthetic"}}
            bad_port = {"schema_version":"1.0","source":"net_test","event_id":"NET-X-2","event_type":"network_flow","event_time":"2026-12-03T08:01:00Z","host":{"asset_id":"ASSET-X","hostname":"HOST-X"},"user":None,"process":None,"network":{"source_ip":"198.51.100.10","source_port":54322,"destination_ip":"198.51.100.20","destination_port":70000,"protocol":"tcp"},"provenance":{"record_origin":"synthetic"}}
            malformed = '{"event_id": "BAD-JSON", "source": "net_test"'
            norm, bad = pipeline_from_lines(Path(tmp), "mix.jsonl", [malformed, bad_port, good])
            self.assertEqual(len(norm), 1)
            self.assertEqual(norm[0]["event_id"], "NET-X-1")
            self.assertEqual(len(bad), 2)

    def test_missing_user_id_recorded_without_crashing(self):
        with tempfile.TemporaryDirectory() as tmp:
            rec = {"schema_version":"1.0","source":"ep_test","event_id":"EP-X-10","event_type":"process_start","event_time":"2026-12-03T09:00:00Z","host":{"asset_id":"ASSET-Y","hostname":"HOST-Y"},"user":{"id":None,"name":"unknown"},"process":{"entity_id":"PROC-Y-1","pid":8100,"name":"app.exe"},"network":None,"provenance":{"record_origin":"synthetic"}}
            norm, bad = pipeline_from_lines(Path(tmp), "ep.jsonl", [rec])
            self.assertEqual(len(bad), 0)
            self.assertIn("user.id", norm[0]["missing_correlations"])


if __name__ == "__main__":
    unittest.main()
